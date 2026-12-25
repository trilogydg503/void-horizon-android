"""Page dialog and form-control fixture (Slice 1: GeckoView PromptDelegate).

One loopback port, two origins:
  first party   http://localhost:8723   pages under test
  second origin http://127.0.0.1:8723   cross-origin frame content

    python tools\\fixtures\\prompt_server.py
    adb reverse tcp:8723 tcp:8723
    ... run PagePromptsTest ...
    adb reverse --remove tcp:8723

Every request is appended to logs/fixtures/prompts.jsonl (time, origin host, method,
path, run, case, value). Pages report their own observed result twice: through
document.title ("done <case> <value>", read by the phone test) and through a
GET /ok/report beacon (the server-side evidence used by verify_page_prompts.py). The title
changes only after the server answered the beacon (BUG-079), so a test that waits for it
cannot close the tab before the evidence is logged.

Pages put their tap target in a full-width block of rgb(11, 61, 46) at the top, so a
test can wait for that colour before it sends a real touch (same pattern as the
fullscreen and capture fixtures). Nothing here is sent anywhere but this server.
The HTTP auth pair is a fixed fixture credential; the log records only whether it matched.
"""
import argparse
import base64
import html
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PORT = 8723
FIRST = f"http://localhost:{PORT}"
SECOND = f"http://127.0.0.1:{PORT}"
AUTH_USER = "vh"
AUTH_PASSWORD = "fixture-pass"
STAGE = "rgb(11, 61, 46)"

_lock = threading.Lock()
_post_count = {}


def tone_wav(seconds=4, rate=8000, freq=440, amplitude=600):
    """A quiet 440 Hz mono 16-bit PCM loop (same shape as the Shield fixture's tone)."""
    import math
    import struct
    frames = b"".join(struct.pack("<h", int(amplitude * math.sin(2 * math.pi * freq * n / rate)))
                      for n in range(seconds * rate))
    header = (b"RIFF" + struct.pack("<I", 36 + len(frames)) + b"WAVEfmt "
              + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
              + b"data" + struct.pack("<I", len(frames)))
    return header + frames


def head(title):
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>{html.escape(title)}</title>"
        "<style>html,body{margin:0;padding:0;background:#05080b;color:#e6edf1;font:18px/1.4 sans-serif}"
        f".stage{{display:block;box-sizing:border-box;width:100%;height:160px;margin:0;border:0;"
        f"background:{STAGE};color:#fff;font-size:24px;padding:16px;-moz-appearance:none;appearance:none}}"
        "p{margin:16px}</style></head><body>"
    )


def script(run, body):
    """Wraps page script with a report(case, value) helper."""
    r = json.dumps(run)
    return (
        "<script>var RUN=" + r + ";"
        "function report(c,v){v=String(v);fetch('/ok/report?run='+encodeURIComponent(RUN)"
        "+'&case='+encodeURIComponent(c)+'&value='+encodeURIComponent(v),{cache:'no-store'})"
        ".then(function(r){if(r.status===204)document.title='done '+c+' '+v;}).catch(function(){});}"
        + body + "</script>"
    )


def page(run, title, markup, js=""):
    return (head(title) + markup + script(run, js) + "</body></html>").encode()


def input_page(run, case, input_type, attrs=""):
    markup = (f"<input id='i' class='stage' type='{input_type}' {attrs} aria-label='{case} field'>"
              f"<p>{case} fixture</p>")
    js = ("var i=document.getElementById('i');"
          f"i.addEventListener('change',function(){{report('{case}',i.value===''?'empty':i.value);}});")
    return page(run, f"{case} ready", markup, js)


def pages(path, run, query):
    """First-party pages; returns (status, content type, body, extra headers) or None."""
    q = f"run={html.escape(run)}"
    if path == "/alert.html":
        return page(run, "alert ready", "<div class='stage'>alert</div>",
                    "setTimeout(function(){alert('Fixture alert from the page');report('alert','returned');},300);")
    if path == "/confirm.html":
        return page(run, "confirm ready", "<div class='stage'>confirm</div>",
                    "setTimeout(function(){report('confirm',confirm('Fixture confirm?'));},300);")
    if path == "/prompt.html":
        return page(run, "prompt ready", "<div class='stage'>prompt</div>",
                    "setTimeout(function(){var v=prompt('Fixture prompt','default text');"
                    "report('prompt',v===null?'null':v);},300);")
    if path == "/flood.html":
        return page(run, "flood ready", "<div class='stage'>flood</div>",
                    "setTimeout(function(){var t=[];for(var n=1;n<=3;n++){var s=Date.now();"
                    "alert('Fixture alert '+n);t.push(Date.now()-s);}report('flood','returned '+t.length);},300);")
    if path == "/long.html":
        text = "Long fixture message. " * 400 + "‮RTL-override‬\u0007end"
        return page(run, "long ready", "<div class='stage'>long</div>",
                    "setTimeout(function(){alert(" + json.dumps(text) + ");report('long','returned');},300);")
    if path == "/select.html":
        markup = ("<select id='s' class='stage' aria-label='fixture choice'>"
                  "<option value='one'>One</option><option value='two'>Two</option>"
                  "<optgroup label='Group'><option value='three'>Three</option>"
                  "<option value='four' disabled>Four</option></optgroup></select><p>select fixture</p>")
        return page(run, "select ready", markup,
                    "var s=document.getElementById('s');"
                    "s.addEventListener('change',function(){report('select',s.value);});")
    if path == "/multi.html":
        markup = ("<select id='s' class='stage' multiple aria-label='fixture choices'>"
                  "<option value='red' selected>Red</option><option value='green'>Green</option>"
                  "<option value='blue'>Blue</option></select><p>multi fixture</p>")
        return page(run, "multi ready", markup,
                    "var s=document.getElementById('s');s.addEventListener('change',function(){"
                    "report('multi',Array.from(s.selectedOptions).map(function(o){return o.value;}).join('+')||'none');});")
    if path == "/date.html":
        return input_page(run, "date", "date", "value='2026-10-28' min='2026-01-01' max='2026-12-31'")
    if path == "/time.html":
        return input_page(run, "time", "time", "value='09:30'")
    if path == "/datetime.html":
        return input_page(run, "datetime", "datetime-local", "value='2026-10-28T09:30'")
    if path == "/month.html":
        return input_page(run, "month", "month", "value='2026-10'")
    if path == "/week.html":
        return input_page(run, "week", "week", "value='2026-W44'")
    if path == "/color.html":
        # The swatch paints in its value colour: start at the stage colour so a test can find it.
        return input_page(run, "color", "color", "value='#0b3d2e'")
    if path == "/file.html":
        multiple = " multiple" if query.get("multiple", [""])[0] == "1" else ""
        accept = html.escape(query.get("accept", [""])[0], quote=True)
        accept_attr = f" accept='{accept}'" if accept else ""
        markup = (f"<label class='stage' for='f'>Choose a file</label>"
                  f"<input id='f' type='file' style='display:none'{multiple}{accept_attr}><p>file fixture</p>")
        js = ("var f=document.getElementById('f');f.addEventListener('change',function(){"
              "var files=Array.from(f.files);if(!files.length){report('file','none');return;}"
              "Promise.all(files.map(function(x){return x.text().then(function(t){"
              "return x.name+'|'+x.size+'|'+t.trim();});})).then(function(r){report('file',r.join(';'));});});"
              "f.addEventListener('cancel',function(){report('file','cancel');});")
        return page(run, "file ready", markup, js)
    if path == "/unload.html":
        markup = "<button id='b' class='stage'>Arm leave warning</button><p>unload fixture</p>"
        js = ("document.getElementById('b').addEventListener('click',function(){"
              "window.onbeforeunload=function(e){e.preventDefault();e.returnValue='';return '';};"
              "report('unload','armed');});")
        return page(run, "unload ready", markup, js)
    if path == "/landing.html":
        return page(run, "landing ready", "<div class='stage'>landing</div>", "report('landing','loaded');")
    if path == "/post.html":
        markup = (f"<form method='post' action='/posted?{q}'><input type='hidden' name='field' value='x'>"
                  "<button class='stage' type='submit'>Send form</button></form><p>post fixture</p>")
        return page(run, "post ready", markup)
    if path == "/background.html":
        return page(run, "background ready", "<div class='stage'>background</div>",
                    "setTimeout(function(){report('background',confirm('Background confirm?'));},3000);")
    if path == "/media.html":
        # Audio is King: a tap starts a looping tone, then an alert; after OK the page reports
        # how far playback advanced while its dialog was open (the dialog must not pause it).
        markup = "<button id='b' class='stage'>Play tone</button><audio id='a' src='/tone.wav' loop></audio>"
        js = ("var a=document.getElementById('a');document.getElementById('b').addEventListener('click',function(){"
              "a.play().then(function(){setTimeout(function(){var t0=a.currentTime;"
              "alert('Dialog while audio plays');"
              "report('media',(a.paused?'paused':'playing')+' '+(a.currentTime-t0).toFixed(1));},1000);},"
              "function(e){report('media','refused '+e.name);});});")
        return page(run, "media ready", markup, js)
    if path == "/share.html":
        # BUG-123: the page's own share button. "late" asks 2 s after the tap, still inside the
        # engine's 5 s user-gesture window, so a test can leave the tab first.
        kind = query.get("kind", ["full"])[0]
        data = {"full": {"title": "Fixture title", "text": "Fixture words",
                         "url": "https://example.com/watch?v=abc&si=keep"},
                "link": {"url": "/landing.html?shared=1"},
                "credentials": {"url": "https://user:pw@example.com/"},
                "late": {"url": "/landing.html?shared=late"}}[kind]
        js = ("document.getElementById('b').addEventListener('click',function(){setTimeout(function(){"
              "if(!navigator.share){report('share','unsupported');return;}"
              f"navigator.share({json.dumps(data)}).then(function(){{report('share','ok');}},"
              "function(e){report('share',e.name);});}," + ("2000" if kind == "late" else "0") + ");});")
        return page(run, "share ready", "<button id='b' class='stage'>Share</button>", js)
    if path == "/frame.html":
        markup = (f"<div class='stage'>frame</div><iframe title='cross-origin frame' "
                  f"src='{SECOND}/frame-inner.html?{q}' style='width:90%;height:80px'></iframe>")
        js = ("window.addEventListener('message',function(e){"
              f"if(e.origin==={json.dumps(SECOND)})report('frame',String(e.data));}});")
        return page(run, "frame ready", markup, js)
    return None


def second_origin_pages(path, run):
    if path == "/frame-inner.html":
        body = ("<!doctype html><title>inner</title><p>frame</p><script>"
                "setTimeout(function(){alert('Alert from a cross-origin frame');"
                "parent.postMessage('returned','*');},300);</script>")
        return body.encode()
    return None


class Handler(BaseHTTPRequestHandler):
    log_path: Path = None

    def log_message(self, fmt, *args):
        pass

    def record(self, status, extra=None):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        entry = {
            "t": time.time(),
            "time":time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()) + f".{int(time.time() * 1000) % 1000:03d}",
            "host": self.headers.get("Host", ""),
            "method": self.command,
            "path": parts.path,
            "run": query.get("run", [""])[0],
            "case": query.get("case", [""])[0],
            "value": query.get("value", [""])[0],
            "status": status,
        }
        if extra:
            entry.update(extra)
        with _lock, self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    def send(self, status, ctype, body, extra=None, log_extra=None):
        self.record(status, log_extra)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def first_party(self):
        return self.headers.get("Host", "").startswith("localhost:")

    def do_GET(self):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        run = query.get("run", [""])[0]
        p = parts.path
        if p == "/ok/report":
            return self.send(204, "text/plain", b"")
        if p == "/favicon.ico":
            return self.send(404, "text/plain", b"")
        if p == "/tone.wav" and self.first_party():
            return self.send(200, "audio/wav", tone_wav())
        if p == "/auth.html" and self.first_party():
            header = self.headers.get("Authorization", "")
            ok = False
            if header.startswith("Basic "):
                try:
                    user, _, password = base64.b64decode(header[6:]).decode("utf-8").partition(":")
                    ok = user == AUTH_USER and password == AUTH_PASSWORD
                except (ValueError, UnicodeDecodeError):
                    ok = False
            auth = {"auth": "none" if not header else ("ok" if ok else "wrong")}
            if ok:
                return self.send(200, "text/html; charset=utf-8",
                                 page(run, "done auth ok", "<div class='stage'>signed in</div>"), log_extra=auth)
            return self.send(401, "text/html; charset=utf-8",
                             page(run, "done auth refused", "<div class='stage'>not signed in</div>"),
                             {"WWW-Authenticate": 'Basic realm="VH fixture"'}, log_extra=auth)
        body = pages(p, run, query) if self.first_party() else second_origin_pages(p, run)
        if body is None:
            return self.send(404, "text/plain", b"not found")
        return self.send(200, "text/html; charset=utf-8", body)

    def do_HEAD(self):
        self.do_GET()

    def do_POST(self):
        parts = urlsplit(self.path)
        run = parse_qs(parts.query).get("run", [""])[0]
        length = min(int(self.headers.get("Content-Length", "0") or 0), 4096)
        self.rfile.read(length)
        if parts.path == "/posted" and self.first_party():
            with _lock:
                _post_count[run] = _post_count.get(run, 0) + 1
                n = _post_count[run]
            return self.send(200, "text/html; charset=utf-8",
                             page(run, f"done post {n}", f"<div class='stage'>posted {n}</div>"),
                             log_extra={"post": n})
        return self.send(404, "text/plain", b"not found")


def main():
    repo = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "prompts.jsonl"))
    args = parser.parse_args()
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = type("PromptHandler", (Handler,), {"log_path": log_path})
    server = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    print(f"prompt fixtures  {FIRST}  (second origin {SECOND})")
    print(f"request log      {log_path}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
