"""Buscar actualizaciones: consulta la última versión publicada en GitHub."""
import json
import re
import urllib.request

REPO = 'marchan2soporte/Marchan2Joselu'
API = f'https://api.github.com/repos/{REPO}/releases/latest'
PAGE = f'https://github.com/{REPO}/releases/latest'


def parse_version(text):
    """'joselu-v0.31-12' o 'v0.31' -> (0, 31). None si no hay versión."""
    match = re.search(r'v?(\d+)\.(\d+)(?:\.(\d+))?', text or '')
    if not match:
        return None
    return tuple(int(x) for x in match.groups() if x is not None)


def compare(current, release):
    """Resultado para la ventana del servidor a partir de los datos de la API."""
    tag = release.get('tag_name') or release.get('name') or ''
    latest = parse_version(tag)
    now = parse_version(current)
    asset = next((a.get('browser_download_url') for a in release.get('assets') or []
                  if str(a.get('name', '')).lower().endswith('.zip')), None)
    return {'current': current, 'latest': '.'.join(map(str, latest)) if latest else None, 'tag': tag,
            'newer': bool(latest and now and latest > now), 'url': release.get('html_url') or PAGE,
            'download': asset, 'published': release.get('published_at')}


def check(current, timeout=6):
    request = urllib.request.Request(API, headers={'User-Agent': 'Marchan2-Servidor', 'Accept': 'application/vnd.github+json'})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return compare(current, json.loads(response.read()))
    except Exception as error:
        return {'current': current, 'error': 'No se pudo consultar GitHub: ' + str(error)[:120], 'url': PAGE}


def safe_url(url):
    return isinstance(url, str) and url.startswith(f'https://github.com/{REPO}/')
