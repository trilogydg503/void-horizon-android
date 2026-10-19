"""Loopback fixtures for release-candidate Shield acceptance (no fixture rules in release).

  page origin   http://localhost:8721   /release.html?run=<id>
  third party   http://127.0.0.1:8722   controls

Release ships only the real EasyList/EasyPrivacy/uBO subset, so the "blocked" controls
use generic paths those lists block everywhere. Before any phone run, the expectations
are checked against the candidate APK's own engine.bin (release_shield_controls.mjs).
EasyList disables generic cosmetics on localhost/127.0.0.1 (@@...$generichide), so
cosmetic hiding is not testable here. Port 8719 stays unused (LoadErrorTest/HistoryTest).

Every request is appended to logs/release-fixtures/requests.jsonl; that server log is the
prevention evidence. Bound to 127.0.0.1 only.
"""
import argparse
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "logs/release-fixtures/requests.jsonl"
PAGE_PORT, THIRD_PORT = 8721, 8722
PAGE = f"http://localhost:{PAGE_PORT}"
THIRD = f"http://127.0.0.1:{THIRD_PORT}"
DOCUMENT = "/release.html"
DONE = "/ok/done"

# (name, origin, path, request type as webRequest names it, expectation)
CONTROLS = [
    ("allowed-script", THIRD, "/ok/app.js", "script", "allowed"),
    ("allowed-image", THIRD, "/ok/photo.gif", "image", "allowed"),
    ("allowed-fetch", THIRD, "/ok/data.json", "xmlhttprequest", "allowed"),
    ("allowed-frame", THIRD, "/ok/frame.html", "sub_frame", "allowed"),
    ("blocked-script", THIRD, "/beacon.js", "script", "blocked"),
    ("blocked-image", THIRD, "/fbevents.js", "image", "blocked"),
    ("blocked-fetch", THIRD, "/matomo.js", "xmlhttprequest", "blocked"),
    ("blocked-frame", THIRD, "/matomo.js", "sub_frame", "blocked"),
    ("blocked-websocket", THIRD.replace("http:", "ws:"), "/fbevents.js", "websocket", "blocked"),
    ("blocked-first-party-script", PAGE, "/beacon.js", "script", "blocked"),
]

PIXEL = bytes.fromhex("47494638396101000100800000000000ffffff21f90401000000002c00000000010001000002024401003b")
LOCK = threading.Lock()


def manifest():
    return {"schema": 1, "page": PAGE + DOCUMENT, "done": PAGE + DONE,
            "controls": [{"name": n, "url": o + p, "path": p, "port": PAGE_PORT if o == PAGE else THIRD_PORT,
                          "type": t, "expect": e} for n, o, p, t, e in CONTROLS]}


def page_html():
    """Each control is requested with ?run=<id>&c=<name> so the log attributes it."""
    rows = json.dumps([[n, o + p, t] for n, o, p, t, _ in CONTROLS])
    return f"""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Release fixture</title><body style="background:#071016;color:#e4edf2;font:18px sans-serif">
<h1>VOID HORIZON release fixture</h1><p id="state">loading</p><script>
const run = new URLSearchParams(location.search).get('run') || 'none';
const tag = (url, name) => url + (url.includes('?') ? '&' : '?') + 'run=' + encodeURIComponent(run) + '&c=' + name;
const work = [];
for (const [name, url, type] of {rows}) {{
  const u = tag(url, name);
  if (type === 'script') {{ const s = document.createElement('script'); s.src = u; document.body.append(s); }}
  else if (type === 'image') {{ const i = new Image(); i.src = u; }}
  else if (type === 'xmlhttprequest') {{ work.push(fetch(u).catch(() => null)); }}
  else if (type === 'sub_frame') {{ const f = document.createElement('iframe'); f.src = u; document.body.append(f); }}
  else if (type === 'websocket') {{ try {{ const w = new WebSocket(u); w.onerror = () => {{}}; }} catch (e) {{}} }}
}}
addEventListener('load', () => setTimeout(async () => {{
  await Promise.all(work);
  document.title = 'Release fixture ready';
  document.getElementById('state').textContent = 'done';
  fetch('{PAGE}{DONE}?run=' + encodeURIComponent(run)).catch(() => null);
}}, 1500));
</script>"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        row = {"t": time.time(), "port": self.server.server_port, "path": parts.path,
               "run": (query.get("run") or [None])[0], "control": (query.get("c") or [None])[0],
               "upgrade": (self.headers.get("Upgrade") or "").lower() or None}
        with LOCK:
            LOG.parent.mkdir(parents=True, exist_ok=True)
            with LOG.open("a", encoding="utf-8") as output:
                output.write(json.dumps(row) + "\n")
        if self.server.server_port == PAGE_PORT and parts.path == DOCUMENT:
            body, kind = page_html().encode(), "text/html; charset=utf-8"
        elif parts.path.endswith(".gif"):
            body, kind = PIXEL, "image/gif"
        elif parts.path.endswith(".js"):
            body, kind = b"/* release fixture */", "text/javascript"
        elif parts.path.endswith(".html"):
            body, kind = b"<!doctype html><title>frame</title>ok", "text/html"
        else:
            body, kind = b"{}", "application/json"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def serve():
    servers = [ThreadingHTTPServer(("127.0.0.1", port), Handler) for port in (PAGE_PORT, THIRD_PORT)]
    for server in servers[1:]:
        threading.Thread(target=server.serve_forever, daemon=True).start()
    print(f"Release fixtures: {PAGE} and {THIRD} (loopback only)", flush=True)
    servers[0].serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--print-manifest", action="store_true", help="Print the control manifest JSON and exit")
    args = parser.parse_args()
    if args.print_manifest:
        print(json.dumps(manifest(), indent=2))
    else:
        serve()
