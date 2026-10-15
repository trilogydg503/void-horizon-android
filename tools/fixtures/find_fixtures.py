"""Find-in-page fixture: known matches of a rare word, in the page and in two frames.

Served by shield_fixture_server.py: first party http://localhost:8711/find.html?run=<id>,
cross-origin frame http://127.0.0.1:8712/ok/find-frame.html. No script, no reports;
find in page is local to the phone, so the server log only shows the page loads.

Counts for "zephyr":
  main document  case-insensitive 5 (zephyr x3, Zephyr x1, zephyrs x1); match case 4
  same-origin frame (srcdoc) 1, cross-origin frame 1 (both lowercase)
"""
import html

MAIN = 5
MAIN_MATCH_CASE = 4
FRAMES = 2


def page(run, third):
    q = f"run={html.escape(run)}"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>find ready</title>"
        "<style>body{background:#05080b;color:#e6edf1;font:18px/1.5 sans-serif;margin:16px}"
        "iframe{width:90%;height:90px;border:1px solid #0ff09e}.tall{height:1400px}</style>"
        "</head><body>"
        "<p>First zephyr near the top.</p>"
        "<p>A second line with Zephyr capitalised and zephyrs in plural.</p>"
        "<iframe title='same-origin frame' srcdoc='<p>frame zephyr same origin</p>'></iframe>"
        f"<iframe title='cross-origin frame' src='{third}/ok/find-frame.html?{q}'></iframe>"
        "<div class='tall'></div>"
        "<p>Third zephyr far below, past the fold.</p>"
        "<p>Last zephyr at the end.</p>"
        "</body></html>"
    ).encode()


def frame():
    return b"<!doctype html><title>find frame</title><p>cross-origin zephyr frame</p>"


def response(path, run, third):
    """First-party pages; returns (status, content type, body) or None."""
    if path == "/find.html":
        return 200, "text/html; charset=utf-8", page(run, third)
    return None


def third_party_response(path):
    if path == "/ok/find-frame.html":
        return 200, "text/html; charset=utf-8", frame()
    return None
