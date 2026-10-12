"""Extra loopback origin for Shield panel/isolation tests; reserve port 8713.

Run alongside shield_fixture_server.py (8711/8712). Map all three with targeted
adb reverse. Request prevention evidence remains logs/fixtures/requests.jsonl
from the original third-party server, never the in-app count alone.
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        args = parse_qs(urlsplit(self.path).query)
        run = "".join(c for c in args.get("run", ["none"])[0] if c.isalnum() or c in "-_")[:40]
        suffix = f"run={run}"
        html = f"""<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Shield panel fixture</title></head><body style="background:#05080b;color:white;font:18px sans-serif">
<h1>Shield panel fixture</h1><div class="ad-banner">Cosmetic control</div>
<script src="http://127.0.0.1:8712/ads/panel.js?{suffix}&case=panel-script"></script>
<img src="http://127.0.0.1:8712/ads/panel.gif?{suffix}&case=panel-image">
<img src="http://127.0.0.1:8712/ok/photo.gif?{suffix}&case=panel-allowed">
<script>
fetch('http://127.0.0.1:8712/track/panel?{suffix}&case=panel-fetch').catch(()=>{{}});
setTimeout(()=>{{const visible=getComputedStyle(document.querySelector('.ad-banner')).display!=='none';
fetch('http://127.0.0.1:8712/ok/panel-report?{suffix}&state='+(visible?'visible':'hidden'));}},1000);
if ({json.dumps(args.get('spa', ['0'])[0] == '1')}) {{
setTimeout(()=>history.pushState({{}},'', '/panel-next.html?{suffix}'),1500);
}}
</script></body></html>""".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8713), Handler)
    print("Shield panel origin on loopback port 8713", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
