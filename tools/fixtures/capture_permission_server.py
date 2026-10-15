r"""Camera/microphone permission fixtures; loopback port 8715, no uploaded media.

Run: python tools\fixtures\capture_permission_server.py
Map/remove only tcp:8715 on the selected phone. Local browser reports are synthetic.
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PORT = 8715
# kind=location watches the position like a map page and reports only that a fix arrived, never coordinates.
LOCATION_JS = ("function capture(){let first=true;watch=navigator.geolocation.watchPosition("
               "()=>{if(first){first=false;report('location-granted');}},"
               "e=>report('location-denied-'+e.code));}")
ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "logs/fixtures/capture-permissions.jsonl"
LOCK = threading.Lock()


def page(run, kind, frame=False):
    options = {"camera": "{video:true}", "microphone": "{audio:true}", "both": "{video:true,audio:true}"}
    request = options.get(kind, options["both"])
    frame_html = (f"<iframe allow='camera; microphone' src='http://127.0.0.1:{PORT}/?run={run}frame&kind=both&auto=1'></iframe>" if frame else "")
    return ("<!doctype html><html><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>capture {run}: ready</title>"
            "<style>body{margin:0;background:#05080b;color:white;font:20px sans-serif}"
            "button{display:block;width:100%;height:180px;background:#0b3d2e;color:white;font-size:24px}"
            "iframe{width:90%;height:200px}</style></head><body>"
            f"<button id='go'>{'Request location' if kind == 'location' else 'Request capture'}</button><button id='stop'>Stop capture</button>"
            "<button id='location'>Request location and notification</button>" + frame_html + "<script>"
            f"const run={json.dumps(run)};let stream=null;let watch=null;"
            "async function report(event){await fetch('/report?run='+run+'&event='+encodeURIComponent(event));"
            "document.title='capture '+run+': '+event;}"
            + (LOCATION_JS if kind == "location" else
               "async function capture(){try{"
               f"stream=await navigator.mediaDevices.getUserMedia({request});"
               "report('granted');stream.getTracks().forEach(t=>t.onended=()=>report('ended'));"
               "}catch(e){report('denied-'+e.name);}}") +
            "go.onclick=capture;stop.onclick=()=>{stream?.getTracks().forEach(t=>t.stop());"
            "if(watch!==null)navigator.geolocation.clearWatch(watch);report('stopped');};"
            "document.getElementById('location').onclick=async()=>{"
            "const geo=new Promise(resolve=>navigator.geolocation.getCurrentPosition(()=>resolve('location-granted'),"
            "e=>resolve('location-denied-'+e.code)));"
            "const notification=Notification.requestPermission().then(v=>fetch('/report?run='+run+'&event=notification-'+v));"
            "const [event]=await Promise.all([geo,notification]);await report(event);};"
            "if(new URLSearchParams(location.search).get('auto')==='1')capture();"
            "</script></body></html>").encode()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path)
        args = parse_qs(path.query)
        run = args.get("run", ["none"])[0]
        run = "".join(c for c in run if c.isalnum() or c in "-_")[:60]
        if path.path == "/report":
            event = args.get("event", [""])[0][:100]
            LOG.parent.mkdir(parents=True, exist_ok=True)
            with LOCK, LOG.open("a", encoding="utf-8") as output:
                output.write(json.dumps({"time": time.time(), "run": run, "event": event}) + "\n")
            body = b"ok"
            kind = "text/plain"
        else:
            body = page(run, args.get("kind", ["both"])[0], args.get("frame", ["0"])[0] == "1")
            kind = "text/html; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"Capture permission fixture on loopback {PORT}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
