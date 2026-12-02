"""Licencias de Marchan2 (preparación para la suscripción mensual).

ESTADO: PREPARADO, SIN ACTIVAR. Mientras PUBLIC_KEY_HEX esté vacío, el sistema
de licencias no está configurado y Marchan2 funciona sin restricciones.

Funcionamiento previsto:
- El fabricante genera una pareja de claves Ed25519 con herramientas/licencias.py
  (la clave privada NUNCA se guarda en el repositorio) y copia aquí la pública.
- Cada licencia es un texto «M2L1.<datos>.<firma>» con el cliente, NIF, plan,
  tipo (suscripcion o demo) y fechas de validez, firmado con la clave privada.
  El programa la verifica sin conexión con la clave pública: no se puede falsificar.
- Cuando se active el cobro por suscripción, ENFORCE pasará a True: sin licencia
  válida (o con la demo caducada) el TPV dejará de vender.
"""
import base64
import hashlib
import json
from datetime import date, datetime

PUBLIC_KEY_HEX = ''  # se rellena al crear las claves del fabricante
ENFORCE = False      # todavía no se bloquea nada

# ---------- Ed25519 (RFC 8032), implementación de referencia en Python ----------
_p = 2 ** 255 - 19
_L = 2 ** 252 + 27742317777372353535851937790883648493
_d = -121665 * pow(121666, _p - 2, _p) % _p
_I = pow(2, (_p - 1) // 4, _p)


def _H(m):
    return hashlib.sha512(m).digest()


def _xrecover(y):
    xx = (y * y - 1) * pow(_d * y * y + 1, _p - 2, _p)
    x = pow(xx, (_p + 3) // 8, _p)
    if (x * x - xx) % _p:
        x = x * _I % _p
    if x % 2:
        x = _p - x
    return x


_By = 4 * pow(5, _p - 2, _p) % _p
_Bx = _xrecover(_By)
_B = (_Bx, _By, 1, _Bx * _By % _p)


def _add(P, Q):
    x1, y1, z1, t1 = P
    x2, y2, z2, t2 = Q
    A = (y1 - x1) * (y2 - x2) % _p
    B = (y1 + x1) * (y2 + x2) % _p
    C = t1 * 2 * _d * t2 % _p
    D = z1 * 2 * z2 % _p
    E, F, G, H = B - A, D - C, D + C, B + A
    return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)


def _mul(P, e):
    Q = (0, 1, 1, 0)
    while e > 0:
        if e & 1:
            Q = _add(Q, P)
        P = _add(P, P)
        e >>= 1
    return Q


def _encode(P):
    x, y, z, _ = P
    zi = pow(z, _p - 2, _p)
    x, y = x * zi % _p, y * zi % _p
    return int.to_bytes(y | ((x & 1) << 255), 32, 'little')


def _decode(s):
    y = int.from_bytes(s, 'little')
    sign = y >> 255
    y &= (1 << 255) - 1
    if y >= _p:
        raise ValueError('Punto no válido.')
    x = _xrecover(y)
    if (x & 1) != sign:
        x = _p - x
    if (-x * x + y * y - 1 - _d * x * x * y * y) % _p:
        raise ValueError('Punto no válido.')
    return (x, y, 1, x * y % _p)


def _expand(seed):
    h = _H(seed)
    a = int.from_bytes(h[:32], 'little')
    a &= (1 << 254) - 8
    a |= 1 << 254
    return a, h[32:]


def public_key(seed):
    return _encode(_mul(_B, _expand(seed)[0]))


def sign(seed, message):
    a, prefix = _expand(seed)
    A = _encode(_mul(_B, a))
    r = int.from_bytes(_H(prefix + message), 'little') % _L
    R = _encode(_mul(_B, r))
    h = int.from_bytes(_H(R + A + message), 'little') % _L
    return R + int.to_bytes((r + h * a) % _L, 32, 'little')


def verify(public, message, signature):
    try:
        if len(signature) != 64 or len(public) != 32:
            return False
        A, R = _decode(public), _decode(signature[:32])
        s = int.from_bytes(signature[32:], 'little')
        if s >= _L:
            return False
        h = int.from_bytes(_H(signature[:32] + public + message), 'little') % _L
        return _encode(_mul(_B, s)) == _encode(_add(R, _mul(A, h)))
    except Exception:
        return False


# ---------- Licencias ----------
def _b64(data):
    return base64.urlsafe_b64encode(data).decode().rstrip('=')


def _unb64(text):
    return base64.urlsafe_b64decode(text + '=' * (-len(text) % 4))


def make_license(seed, payload):
    """Uso del fabricante (herramientas/licencias.py)."""
    data = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
    return 'M2L1.' + _b64(data) + '.' + _b64(sign(seed, data))


def parse(key, public_hex=None):
    public_hex = public_hex if public_hex is not None else PUBLIC_KEY_HEX
    if not public_hex:
        raise ValueError('El sistema de licencias aún no está configurado en esta versión de Marchan2.')
    parts = str(key or '').strip().split('.')
    if len(parts) != 3 or parts[0] != 'M2L1':
        raise ValueError('El código de licencia no tiene el formato correcto.')
    try:
        data, signature = _unb64(parts[1]), _unb64(parts[2])
    except Exception:
        raise ValueError('El código de licencia está incompleto.')
    if not verify(bytes.fromhex(public_hex), data, signature):
        raise ValueError('La licencia no es válida (firma incorrecta).')
    return json.loads(data)


def evaluate(payload, today=None):
    today = today or date.today()
    start = date.fromisoformat(payload.get('desde', '1970-01-01'))
    end = date.fromisoformat(payload['hasta'])
    if today < start:
        return {'valid': False, 'reason': 'La licencia empieza el ' + start.strftime('%d/%m/%Y') + '.'}
    if today > end:
        return {'valid': False, 'reason': 'La licencia caducó el ' + end.strftime('%d/%m/%Y') + '. Renueva la suscripción.'}
    return {'valid': True, 'days_left': (end - today).days}


def status(store):
    with store.db() as c:
        row = c.execute("SELECT value FROM settings WHERE key='license'").fetchone()
    saved = json.loads(row['value']) if row else {}
    base = {'configured': bool(PUBLIC_KEY_HEX), 'enforced': ENFORCE}
    if not PUBLIC_KEY_HEX:
        return dict(base, state='sin_sistema', message='Licencias en preparación: Marchan2 funciona sin restricciones.')
    if not saved.get('key'):
        return dict(base, state='sin_licencia', message='Sin licencia activada.')
    try:
        payload = parse(saved['key'])
    except ValueError as error:
        return dict(base, state='no_valida', message=str(error))
    result = evaluate(payload)
    return dict(base, state='activa' if result['valid'] else 'caducada', message=result.get('reason', ''),
                license={k: payload.get(k) for k in ('cliente', 'nif', 'plan', 'tipo', 'desde', 'hasta')},
                days_left=result.get('days_left'))


def activate(store, key):
    payload = parse(key)
    result = evaluate(payload)
    if not result['valid']:
        raise ValueError(result['reason'])
    with store.db() as c:
        c.execute("INSERT INTO settings(key,value) VALUES('license',?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                  (json.dumps({'key': key.strip(), 'activated': datetime.now().isoformat(timespec='seconds')}),))
    return status(store)


def can_sell(store):
    """Punto de control para cuando se active el cobro por suscripción."""
    if not ENFORCE or not PUBLIC_KEY_HEX:
        return True
    return status(store)['state'] == 'activa'
