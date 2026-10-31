"""Slice 9 third-party cookie probes; only this fixture's synthetic cookie enters the log.

The first-party page (localhost) embeds a frame from the third-party server (127.0.0.1, a
different site). The frame response can set or clear a synthetic `vh3p-<name>` cookie, and
the fixture log records whether the browser sent it with the frame request.
"""
import json

FRAME = '/ok/cookie3p.html'
TOP = '/cookies/top.html'


def _clean(query, key, limit):
    return ''.join(c for c in query.get(key, [''])[0] if c.isalnum())[:limit]


def cookie_name(query):
    return 'vh3p-' + _clean(query, 'name', 24)


def observed(cookie_header, query):
    """Fixture value of this run's synthetic cookie; any other Cookie content is never logged."""
    values = dict(part.strip().split('=', 1) for part in cookie_header.split(';') if '=' in part)
    value = values.get(cookie_name(query))
    if value is None:
        return 'empty'
    return value if value == '1' else 'unexpected'


def top_response(path, query, run, third):
    if path != TOP:
        return None
    name, value = _clean(query, 'name', 24), _clean(query, 'set', 8)
    src = f'{third}{FRAME}?run={run}&name={name}' + (f'&set={value}' if value else '')
    body = (
        "<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>cookie top pending</title><p>third-party cookie fixture</p>"
        f"<iframe id='frame' src={json.dumps(src)} width='300' height='120'></iframe><script>"
        f"document.getElementById('frame').onload=()=>{{document.title='cookie top '+{json.dumps(run)}}};"
        "</script>"
    )
    return 200, 'text/html; charset=utf-8', body.encode(), None


def frame_response(path, query, run):
    if path != FRAME:
        return None
    value = _clean(query, 'set', 8)
    extra = {}
    if value == 'clear':
        extra['Set-Cookie'] = f'{cookie_name(query)}=; Path=/ok/; Max-Age=0'
    elif value == '1':
        # No SameSite attribute: Gecko's default for embedded requests, so only the cookie policy decides.
        extra['Set-Cookie'] = f'{cookie_name(query)}=1; Path=/ok/; Max-Age=600'
    body = f'<!doctype html><title>cookie frame {run}</title><p>cookie frame {run}</p>'.encode()
    return 200, 'text/html; charset=utf-8', body, extra
