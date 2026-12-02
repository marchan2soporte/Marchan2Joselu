import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

import hospitality
import licencia
from store import Store

SEED = bytes.fromhex('9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60')


class LicenciaTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.s = Store(Path(self.tmp.name) / 'db.sqlite')

    def test_rfc8032_vector(self):
        self.assertEqual(licencia.public_key(SEED).hex(), 'd75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a')
        sig = licencia.sign(SEED, b'')
        self.assertTrue(sig.hex().startswith('e5564300c360ac729086e2cc806e828a'))
        self.assertTrue(licencia.verify(licencia.public_key(SEED), b'', sig))
        self.assertFalse(licencia.verify(licencia.public_key(SEED), b'otro', sig))

    def test_not_configured_means_no_restrictions(self):
        status = licencia.status(self.s)
        self.assertEqual(status['state'], 'sin_sistema')
        self.assertTrue(licencia.can_sell(self.s))
        with self.assertRaises(ValueError):
            licencia.activate(self.s, 'M2L1.x.y')

    def test_signed_license_activation_expiry_and_tamper(self):
        public = licencia.public_key(SEED).hex()
        key = licencia.make_license(SEED, {'cliente': 'BAR PRUEBA', 'nif': 'B1', 'tipo': 'suscripcion', 'plan': 'mensual',
                                           'desde': '2026-01-01', 'hasta': '2099-12-31'})
        with mock.patch.object(licencia, 'PUBLIC_KEY_HEX', public):
            status = licencia.activate(self.s, key)
            self.assertEqual(status['state'], 'activa')
            self.assertEqual(status['license']['cliente'], 'BAR PRUEBA')
            prefix, data, sig = key.split('.')
            tampered = prefix + '.' + data[:-2] + ('A' if data[-2] != 'A' else 'B') + data[-1] + '.' + sig
            with self.assertRaises(ValueError):
                licencia.activate(self.s, tampered)
            old = licencia.make_license(SEED, {'cliente': 'X', 'hasta': '2020-01-31'})
            with self.assertRaisesRegex(ValueError, 'caducó'):
                licencia.activate(self.s, old)
        self.assertFalse(licencia.evaluate({'hasta': '2026-01-31'}, date(2026, 2, 1))['valid'])
        self.assertTrue(licencia.evaluate({'hasta': '2026-01-31'}, date(2026, 1, 31))['valid'])

    def test_clock_admin_and_required_actions(self):
        self.assertTrue({'open', 'add', 'send'} <= hospitality.CLOCK_REQUIRED)
        uid = self.s.mutate('user', {'name': 'PEPE', 'pin': '1357', 'role': 'staff'}, 1) and next(u['id'] for u in self.s.users() if u['name'] == 'PEPE')
        self.assertTrue(hospitality.mutate(self.s, 'clock_admin', {'user_id': uid, 'kind': 'in'}, 1, 'admin')['working'])
        with self.assertRaises(ValueError):
            hospitality.mutate(self.s, 'clock_admin', {'user_id': uid, 'kind': 'in'}, 1, 'admin')
        data = hospitality.extend_state(self.s, self.s.state(), 1)
        self.assertTrue(data['clocks'][uid]['working'])


if __name__ == '__main__':
    unittest.main()
