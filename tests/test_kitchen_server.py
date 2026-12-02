import argparse
import tempfile
import unittest
from pathlib import Path

import cash_register
import kitchen
import server_config
from store import Store


class KitchenServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)
        self.s = Store(self.folder / 'db.sqlite')
        cash_register.mutate(self.s, 'cash_open', {'opening': '0', 'request_id': 'open-kitchen'}, 1)
        st = self.s.state()
        self.p = {p['name']: p for p in st['products']}
        self.tables = st['tables']

    def admin(self, action, **data):
        return kitchen.mutate(self.s, action, data, 1)

    def order(self, table, names):
        oid = self.s.mutate('open', {'table_id': self.tables[table]['id']}, 1)['order_id']
        for n in names:
            self.s.mutate('add', {'order_id': oid, 'format_id': self.p[n]['formats'][0]['id']}, 1)
        self.s.mutate('send', {'order_id': oid}, 1)
        return oid

    def test_prep_types_create_rename_and_protect(self):
        tid = self.admin('prep_type_save', name='fríos', color='#3366ff')['id']
        prod = self.s.mutate('product', {'name': 'GAZPACHO', 'category_id': 1, 'prep': 'FRÍOS', 'formats': [{'name': 'VASO', 'price': '4'}]}, 1)['product_id']
        with self.assertRaises(ValueError):
            self.s.mutate('product', {'name': 'X', 'category_id': 1, 'prep': 'NO EXISTE', 'formats': [{'name': 'U', 'price': '1'}]}, 1)
        mid = self.admin('monitor_save', name='Fríos', prep_types=['FRÍOS'])['id']
        self.admin('prep_type_save', id=tid, name='Fríos y ensaladas', color='#3366ff')
        with self.s.db() as c:
            self.assertEqual(c.execute('SELECT prep FROM products WHERE id=?', (prod,)).fetchone()[0], 'FRÍOS Y ENSALADAS')
            self.assertEqual(kitchen.monitor(c, mid)['prep_types'], ['FRÍOS Y ENSALADAS'])
        with self.assertRaises(ValueError):
            self.admin('prep_type_delete', id=tid)

    def test_board_ready_line_recall_and_settings(self):
        with self.s.db() as c:
            cocina = next(m for m in kitchen.monitors(c) if m['name'] == 'COCINA')
            barra = next(m for m in kitchen.monitors(c) if m['name'] == 'BARRA')
        oid = self.order(0, ['CARRILLADA', 'ENSALADILLA', 'COCA COLA'])
        board = kitchen.board(self.s, cocina['id'])
        self.assertEqual([len(o['lines']) for o in board['orders']], [2])
        self.assertEqual(len(kitchen.board(self.s, barra['id'])['orders'][0]['lines']), 1)
        line = board['orders'][0]['lines'][0]['id']
        self.assertEqual(kitchen.kds_action(self.s, 'line_ready', {'monitor_id': cocina['id'], 'line_id': line})['changed'], 1)
        self.assertEqual(kitchen.kds_action(self.s, 'ready', {'monitor_id': cocina['id'], 'order_id': oid})['changed'], 1)
        self.assertEqual(kitchen.board(self.s, cocina['id'])['orders'], [])
        self.assertEqual(len(kitchen.board(self.s, barra['id'])['orders']), 1)
        self.assertEqual(kitchen.kds_action(self.s, 'recall', {'monitor_id': cocina['id'], 'order_id': oid})['changed'], 2)
        kitchen.kds_action(self.s, 'settings', {'monitor_id': cocina['id'], 'layout': 'stack', 'volume': 35, 'sound': 'bell'})
        with self.s.db() as c:
            m = kitchen.monitor(c, cocina['id'])
        self.assertEqual((m['layout'], m['volume'], m['sound'], m['prep_types']), ('stack', 35, 'bell', ['COCINA']))
        with self.assertRaises(ValueError):
            kitchen.kds_action(self.s, 'settings', {'monitor_id': cocina['id'], 'layout': 'diagonal'})

    def test_sold_out_blocks_sales(self):
        kitchen.set_sold_out(self.s, self.p['CROQUETAS']['id'], True, 1)
        oid = self.s.mutate('open', {'direct': True}, 1)['order_id']
        with self.assertRaisesRegex(ValueError, 'AGOTADO'):
            self.s.mutate('add', {'order_id': oid, 'format_id': self.p['CROQUETAS']['formats'][0]['id']}, 1)
        kitchen.set_sold_out(self.s, self.p['CROQUETAS']['id'], False, 1)
        self.s.mutate('add', {'order_id': oid, 'format_id': self.p['CROQUETAS']['formats'][0]['id']}, 1)

    def test_close_shift_can_keep_open_accounts(self):
        oid = self.order(1, ['CARRILLADA'])
        r = cash_register.report(self.s)
        data = {'session_id': r['session_id'], 'expected_revision': r['revision'], 'counted_cash': f"{r['expected_cash'] / 100:.2f}", 'request_id': 'close-keep-1'}
        with self.assertRaises(ValueError):
            cash_register.mutate(self.s, 'cash_close', dict(data), 1)
        report = cash_register.mutate(self.s, 'cash_close', dict(data, keep_open=True), 1)['report']
        self.assertEqual([a['id'] for a in report['open_accounts']], [oid])
        self.assertEqual(report['open_accounts_due'], 1400)
        self.assertEqual(self.s.receipt(oid)['status'], 'open')
        self.assertIn('Cuentas que quedan abiertas', cash_register.text_report(report))

    def test_server_cfg_roles(self):
        args = argparse.Namespace(app='tpv', servidor=False, lan_host='0.0.0.0')
        self.assertEqual(server_config.network_port(self.folder, args, 8790), 8790)
        server_config.ensure(self.folder, 8800)
        self.assertIsNone(server_config.network_port(self.folder, args, 8790))
        self.assertEqual(server_config.network_port(self.folder, argparse.Namespace(app='tpv', servidor=True, lan_host='0.0.0.0'), None), 8800)
        self.assertEqual(server_config.summary(self.folder)['mode'], 'servidor')
        text = server_config.path(self.folder).read_text(encoding='utf-8').replace('servidor =\n', 'servidor = 192.168.1.10\n')
        server_config.path(self.folder).write_text(text, encoding='utf-8')
        self.assertEqual(server_config.client_url(self.folder), 'http://192.168.1.10:8790')
        self.assertEqual(server_config.summary(self.folder)['mode'], 'cliente')
        server_config.path(self.folder).write_bytes(bytes([0xEF, 0xBB, 0xBF]) + b'[servidor]\npuerto = 8811\nescuchar = 127.0.0.1\n')
        self.assertEqual((server_config.read(self.folder)['port'], server_config.read(self.folder)['listen']), (8811, '127.0.0.1'))

    def test_background_server_starts_once_and_stops(self):
        import json, os, re, time, urllib.request
        os.environ['MARCHAN2_SIN_ICONO'] = '1'  # sin icono en la bandeja durante las pruebas
        server_config.ensure(self.folder, 8893)
        cfg = server_config.path(self.folder)
        cfg.write_text(cfg.read_text(encoding='utf-8').replace('escuchar = 0.0.0.0', 'escuchar = 127.0.0.1'), encoding='utf-8')
        info = server_config.start_background(self.folder, wait=20)
        self.assertIsNotNone(info)
        try:
            self.assertEqual(server_config.start_background(self.folder)['pid'], info['pid'])
            self.assertEqual(info['lan_port'], 8893)
            self.assertEqual(urllib.request.urlopen('http://127.0.0.1:8893/cocina').status, 200)
        finally:
            html = urllib.request.urlopen(info['url'] + '/').read().decode()
            token = re.search(r'marchan-token" content="([^"]+)', html).group(1)
            request = urllib.request.Request(info['url'] + '/api/server_stop', data=b'{}', headers={'Content-Type': 'application/json', 'X-Marchan2-Token': token})
            urllib.request.urlopen(request).read()
            for _ in range(20):
                if not server_config.running(self.folder):
                    break
                time.sleep(0.25)
        self.assertIsNone(server_config.running(self.folder))

    def test_older_server_is_replaced(self):
        import os
        from unittest import mock
        os.environ['MARCHAN2_SIN_ICONO'] = '1'
        server_config.ensure(self.folder, 8894)
        cfg = server_config.path(self.folder)
        cfg.write_text(cfg.read_text(encoding='utf-8').replace('escuchar = 0.0.0.0', 'escuchar = 127.0.0.1'), encoding='utf-8')
        first = server_config.start_background(self.folder, wait=20)
        self.assertIsNotNone(first)
        self.assertEqual(first['version'], server_config.VERSION)
        second = None
        try:
            with mock.patch.object(server_config, 'VERSION', '0.01'):  # el programa nuevo ve un servidor de otra versión
                second = server_config.start_background(self.folder, wait=20)
            self.assertIsNotNone(second)
            self.assertNotEqual(second['pid'], first['pid'])
        finally:
            for info in (second, first):
                if info and server_config.running(self.folder):
                    server_config.stop_running(server_config.running(self.folder))
        self.assertIsNone(server_config.running(self.folder))

    def test_legacy_server_without_ping_is_detected_and_stopped(self):
        import json, threading
        from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

        class Old(BaseHTTPRequestHandler):  # imita un Marchan2 0.28: sin /api/server_ping
            def log_message(self, *a):
                pass

            def do_GET(self):
                body = b'<meta name="marchan-token" content="tok">' if self.path == '/' else b'{}'
                self.send_response(200 if self.path == '/' else 404)
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                ok = self.path == '/api/server_stop' and self.headers.get('X-Marchan2-Token') == 'tok'
                self.send_response(200 if ok else 403)
                self.end_headers()
                if ok:
                    threading.Thread(target=self.server.shutdown, daemon=True).start()

        old = ThreadingHTTPServer(('127.0.0.1', 0), Old)
        thread = threading.Thread(target=old.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(old.server_close)
        url = f'http://127.0.0.1:{old.server_address[1]}'
        server_config.session_file(self.folder).write_text(json.dumps({'url': url, 'app': 'tpv'}), encoding='utf-8')
        info = server_config.running(self.folder)
        self.assertEqual(info['version'], '')
        self.assertTrue(server_config.stop_running(info, wait=5) or not thread.is_alive())
        thread.join(3)
        self.assertFalse(thread.is_alive())

    def test_kitchen_messages(self):
        kitchen.initialize(self.s)
        with self.assertRaises(ValueError):
            kitchen.send_message(self.s, '  ', None, 1)
        with self.assertRaises(ValueError):
            kitchen.send_message(self.s, 'Hola', 'NO EXISTE', 1)
        everyone = kitchen.send_message(self.s, 'Mesa 4:  prisa', None, 1)['id']
        bar = kitchen.send_message(self.s, 'Hielo', 'barra', 1)['id']
        with self.s.db() as c:
            ids = {m['name']: m['id'] for m in kitchen.monitors(c)}
        cook = kitchen.board(self.s, ids['COCINA'])['messages']
        self.assertEqual([m['text'] for m in cook], ['Mesa 4: prisa'])
        self.assertEqual({m['id'] for m in kitchen.board(self.s, ids['BARRA'])['messages']}, {everyone, bar})
        self.assertEqual(kitchen.kds_action(self.s, 'message_done', {'monitor_id': ids['COCINA'], 'message_id': bar})['changed'], 0)
        self.assertEqual(kitchen.kds_action(self.s, 'message_done', {'monitor_id': ids['COCINA'], 'message_id': everyone})['changed'], 1)
        self.assertEqual([m['id'] for m in kitchen.board(self.s, ids['BARRA'])['messages']], [bar])

    def test_update_check_compare(self):
        import updates
        r = updates.compare('0.31', {'tag_name': 'joselu-v0.32-14', 'html_url': 'https://github.com/marchan2soporte/Marchan2Joselu/releases/tag/joselu-v0.32-14',
                                     'assets': [{'name': 'Marchan2_v0.32.zip', 'browser_download_url': 'https://github.com/marchan2soporte/Marchan2Joselu/releases/download/x/Marchan2_v0.32.zip'}]})
        self.assertTrue(r['newer'])
        self.assertEqual(r['latest'], '0.32')
        self.assertTrue(updates.safe_url(r['url']))
        self.assertFalse(updates.compare('0.31', {'tag_name': 'joselu-v0.31-13'})['newer'])
        self.assertFalse(updates.compare('0.31', {'tag_name': 'joselu-v0.9-1'})['newer'])
        self.assertFalse(updates.safe_url('https://evil.example/x'))


if __name__ == '__main__':
    unittest.main()
