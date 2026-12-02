"""Herramienta del fabricante para las licencias de Marchan2 (NO se distribuye a clientes).

1) Crear las claves (una sola vez; guarda la privada en un lugar seguro y con copia):
   python herramientas/licencias.py crear-claves --salida D:\\ClavesMarchan2
   Copia la clave pública que se muestra en licencia.py → PUBLIC_KEY_HEX.

2) Firmar una licencia mensual para un cliente:
   python herramientas/licencias.py firmar --privada D:\\ClavesMarchan2\\privada.key ^
       --cliente "BAR PACO SL" --nif B12345678 --hasta 2027-01-31

3) Licencia de demostración (por ejemplo 15 días):
   python herramientas/licencias.py firmar --privada ... --cliente "Demo Bar" --tipo demo --dias 15

El cliente la pega en Marchan2 Servidor → Licencia → Activar.
"""
import argparse
import secrets
import sys
import uuid
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import licencia  # noqa: E402


def crear_claves(salida):
    folder = Path(salida)
    folder.mkdir(parents=True, exist_ok=True)
    private = folder / 'privada.key'
    if private.exists():
        sys.exit(f'Ya existe {private}. No se sobrescribe: perderías todas las licencias emitidas.')
    seed = secrets.token_bytes(32)
    private.write_text(seed.hex(), encoding='ascii')
    public = licencia.public_key(seed).hex()
    (folder / 'publica.txt').write_text(public, encoding='ascii')
    print('Clave privada guardada en', private, '→ haz copia de seguridad y no la compartas.')
    print('Clave pública (cópiala en licencia.py → PUBLIC_KEY_HEX):')
    print(public)


def firmar(args):
    seed = bytes.fromhex(Path(args.privada).read_text(encoding='ascii').strip())
    start = date.fromisoformat(args.desde) if args.desde else date.today()
    end = date.fromisoformat(args.hasta) if args.hasta else start + timedelta(days=args.dias)
    payload = {'id': uuid.uuid4().hex[:12], 'cliente': args.cliente, 'nif': args.nif, 'plan': args.plan,
               'tipo': args.tipo, 'desde': start.isoformat(), 'hasta': end.isoformat()}
    key = licencia.make_license(seed, payload)
    licencia.parse(key, licencia.public_key(seed).hex())
    print(key)


parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = parser.add_subparsers(dest='orden', required=True)
c = sub.add_parser('crear-claves')
c.add_argument('--salida', required=True)
f = sub.add_parser('firmar')
f.add_argument('--privada', required=True)
f.add_argument('--cliente', required=True)
f.add_argument('--nif', default='')
f.add_argument('--plan', default='mensual')
f.add_argument('--tipo', choices=['suscripcion', 'demo'], default='suscripcion')
f.add_argument('--desde')
f.add_argument('--hasta')
f.add_argument('--dias', type=int, default=31)
args = parser.parse_args()
crear_claves(args.salida) if args.orden == 'crear-claves' else firmar(args)
