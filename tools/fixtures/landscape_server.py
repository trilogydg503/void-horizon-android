"""Loopback-only scroll fixture on 8720; requests stay in ignored local logs.

BUG-061: 8719 is reserved as never-listened (LoadErrorTest, HistoryTest refused connections).
"""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
PAGE = b'''<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Landscape ready</title><style>
body{margin:0;background:#071016;color:#e4edf2;font:20px sans-serif}
header{height:90px;background:#0b3d2e;color:white;font:24px sans-serif}
section{height:500px;padding:24px;border-bottom:8px solid #00d9a0;box-sizing:border-box}
</style><header>Landscape reading and scrolling fixture</header>
<main id="content"></main><script>
for(let i=0;i<15;i++)content.innerHTML+='<section>Landscape scrolling section '+i+'</section>';
let reported=false;
addEventListener('scroll',()=>{if(scrollY>80){document.title='Landscape scrolled';
if(!reported){reported=true;fetch('/scrolled');}}});
</script>'''


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        log = ROOT / "logs/landscape/requests.jsonl"
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as output:
            output.write(json.dumps({"time": time.time(), "path": path}) + "\n")
        if path == "/landscape.html":
            content, kind = PAGE, "text/html"
        else:
            content, kind = b"ok", "text/plain"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    print("Landscape fixture: loopback port 8720", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8720), Handler).serve_forever()
