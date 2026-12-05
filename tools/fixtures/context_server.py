"""Text selection and link/image long-press fixture (desktop-parity Slice 2).

One loopback port, two origins:
  first party   http://localhost:8724   pages under test
  second origin http://127.0.0.1:8724   cross-origin link target

    python tools\\fixtures\\context_server.py
    adb reverse tcp:8724 tcp:8724
    ... run PageContextMenuTest ...
    adb reverse --remove tcp:8724

Every request is appended to logs/fixtures/context.jsonl (time, origin host, path, run, case,
value, Sec-Fetch-Dest, and whether a Referer or the fixture cookie arrived). Pages report what
they observed in their title ("done <case> <value>") and through a GET /ok/report beacon.

The link page sets the cookie vhctx=1 on localhost:8724, so a landing request shows whether it
came from the same cookie jar (a normal tab) or not (a private tab). Long-press targets fill a
block of rgb(11, 61, 46) at the top of the page, like the other phone fixtures.
"""
import argparse
import base64
import functools
import html
import json
import struct
import threading
import time
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

PORT = 8724
FIRST = f"http://localhost:{PORT}"
SECOND = f"http://127.0.0.1:{PORT}"
STAGE = "rgb(11, 61, 46)"
WORDS = "alpha beta gamma delta epsilon zeta theta kappa lambda sigma omega "

_lock = threading.Lock()

# Slice 10a: a JPEG header is all Copy image's sniffing needs; SVG is never copyable.
JPEG = bytes([0xFF, 0xD8, 0xFF, 0xE0]) + b"\x00\x10JFIF\x00" + b"\x00" * 24 + bytes([0xFF, 0xD9])
SVG = b"<svg xmlns='http://www.w3.org/2000/svg' width='8' height='8'><rect width='8' height='8'/></svg>"


def png(width=32, height=32, rgb=(11, 61, 46)):
    """A solid-colour RGB PNG (the stage colour, so a test can find the image on screen)."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    row = b"\x00" + bytes(rgb) * width
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(row * height)) + chunk(b"IEND", b""))


@functools.lru_cache(maxsize=1)
def tone_wav(seconds=60, rate=8000, freq=440, amplitude=600):
    """A quiet 440 Hz mono 16-bit PCM tone, long enough that currentTime never wraps in a test."""
    import math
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
        f".stage{{display:block;box-sizing:border-box;width:100%;height:160px;margin:0;border:0;overflow:hidden;"
        f"background:{STAGE};color:#fff;font-size:24px;line-height:32px;padding:8px 16px;text-decoration:none}}"
        "p{margin:16px}</style></head><body>"
    )


def script(run, body):
    """Wraps page script with a report(case, value) helper."""
    return (
        "<script>var RUN=" + json.dumps(run) + ";"
        "function beacon(c,v,done){fetch('/ok/report?run='+encodeURIComponent(RUN)+'&case='"
        "+encodeURIComponent(c)+'&value='+encodeURIComponent(String(v)),{cache:'no-store'})"
        ".then(function(r){if(r.status===204&&done)done();}).catch(function(){});}"
        # The title changes only after the server answered (BUG-079): a test that waits for it
        # cannot close the tab before the evidence is logged.
        "function report(c,v){v=String(v);beacon(c,v,function(){document.title='done '+c+' '+v;});}"
        + body + "</script>"
    )


def page(run, title, markup, js=""):
    return (head(title) + markup + script(run, js) + "</body></html>").encode()


def landing(run, case, origin=""):
    return f"{origin}/landing.html?run={quote(run)}&case={quote(case)}"


def link_page(run, kind):
    """A long-press target for each kind of link or image the menu must handle."""
    text = "Fixture link text"
    href = landing(run, "open")
    inner = html.escape(text)
    if kind == "cross":
        href = landing(run, "cross", SECOND)
    elif kind == "js":
        href = "javascript:report('js','ran')"
    elif kind == "mailto":
        href = "mailto:fixture@example.invalid"
    elif kind == "long":
        inner = html.escape("Long link text " * 400 + "‮RTL-override‬\u0007end")
        href = landing(run, "long") + "&pad=" + "x" * 3000
    elif kind == "imagelink":
        inner = f"<img src='/img.png?run={quote(run)}&case=imagelink' alt='Fixture image link' style='width:100%;height:140px'>"
    if kind == "image":
        markup = f"<img class='stage' src='/img.png?run={quote(run)}&case=image' alt='Fixture image'>"
    elif kind == "dataimage":
        src = "data:image/png;base64," + base64.b64encode(png()).decode()
        markup = f"<img class='stage' src='{src}' alt='Page-made image'>"
    else:
        markup = f"<a class='stage' href='{html.escape(href, quote=True)}'>{inner}</a>"
    js = ("document.addEventListener('contextmenu',function(e){"
          + ("e.preventDefault();" if kind == "blocked" else "")
          + "beacon('contextmenu','" + ("blocked" if kind == "blocked" else "seen") + "');});")
    return page(run, "link ready", markup + f"<p>link fixture {html.escape(kind)}</p>", js)


def pages(path, run, query):
    """First-party pages; returns the HTML body or None."""
    if path == "/reopen.html":
        from reopen_fixtures import page as reopen_page
        return reopen_page(run)
    if path == "/link.html":
        return link_page(run, query.get("kind", ["same"])[0])
    if path == "/media.html":
        # Audio is King: a link on top, a play button under it. Once playing, the page reports
        # its playback position every second, so the menu and a background open can be checked.
        markup = (f"<a class='stage' href='{html.escape(landing(run, 'media'), quote=True)}'>Link over playing audio</a>"
                  "<button id='b' class='stage' style='background:#0b2e3d'>Play tone</button>"
                  "<audio id='a' src='/tone.wav' loop></audio>")
        js = ("var a=document.getElementById('a');document.getElementById('b').addEventListener('click',function(){"
              "a.play().then(function(){setInterval(function(){"
              "report('media','t='+a.currentTime.toFixed(1)+' paused='+a.paused);},1000);},"
              "function(e){report('media','refused '+e.name);});});")
        return page(run, "media ready", markup, js)
    if path == "/landing.html":
        return page(run, "landing ready", "<div class='stage'>landing</div>",
                    "report('landing',location.search.indexOf('case=')>=0?'loaded':'bare');")
    if path == "/text.html":
        markup = f"<p id='t' class='stage'>{WORDS * 6}</p><p>text fixture</p>"
        js = ("document.addEventListener('copy',function(){setTimeout(function(){"
              "report('copy',String(getSelection()).trim().split(/\\s+/).length+' words');},0);});")
        return page(run, "text ready", markup, js)
    if path == "/field.html":
        markup = "<textarea id='f' class='stage' aria-label='fixture field'>cut these words</textarea><p>field fixture</p>"
        js = ("var f=document.getElementById('f');"
              "f.addEventListener('cut',function(){setTimeout(function(){report('cut',f.value===''?'empty':f.value);},0);});"
              "f.addEventListener('paste',function(e){var t=e.clipboardData.getData('text/plain');"
              "setTimeout(function(){report('paste',t);},0);});")
        return page(run, "field ready", markup, js)
    if path == "/password.html":
        markup = ("<input id='p' type='password' class='stage' aria-label='fixture password' "
                  "value='fixture password words'><p>password fixture</p>")
        return page(run, "password ready", markup)
    if path == "/printmedia.html":
        # Print while audio plays: text to select on top, the play button under it.
        markup = (f"<p id='t' class='stage'>{WORDS * 3}</p>"
                  "<button id='b' class='stage' style='background:#0b2e3d'>Play tone</button>"
                  "<audio id='a' src='/tone.wav' loop></audio>")
        js = ("var a=document.getElementById('a');document.getElementById('b').addEventListener('click',function(){"
              "a.play().then(function(){setInterval(function(){"
              "report('media','t='+a.currentTime.toFixed(1)+' paused='+a.paused);},1000);},"
              "function(e){report('media','refused '+e.name);});});")
        return page(run, "printmedia ready", markup, js)
    if path == "/clipread.html":
        markup = "<button id='b' class='stage'>Read clipboard</button><p>clipboard read fixture</p>"
        js = ("document.getElementById('b').addEventListener('click',function(){"
              "navigator.clipboard.readText().then(function(t){report('clipread','got '+t);},"
              "function(e){report('clipread','denied '+e.name);});});")
        return page(run, "clipread ready", markup, js)
    return None


def second_origin_pages(path, run, query):
    if path == "/landing.html":
        return page(run, "landing ready", "<div class='stage'>cross landing</div>", "report('landing','cross');")
    return None


class Handler(BaseHTTPRequestHandler):
    log_path: Path = None

    def log_message(self, fmt, *args):
        pass

    def record(self, status):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        entry = {
            "t": time.time(),
            "time": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime()) + f".{int(time.time() * 1000) % 1000:03d}",
            "host": self.headers.get("Host", ""),
            "method": self.command,
            "path": parts.path,
            "run": query.get("run", [""])[0],
            "case": query.get("case", [""])[0],
            "value": query.get("value", [""])[0][:200],
            "dest": self.headers.get("Sec-Fetch-Dest", ""),
            "referer": bool(self.headers.get("Referer")),
            "cookie": "vhctx=1" in self.headers.get("Cookie", ""),
            "status": status,
        }
        with _lock, self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry) + "\n")

    def send(self, status, ctype, body, extra=None):
        self.record(status)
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
        if p.startswith("/pic/") or p == "/beacon.js":
            return self.picture(p, query)
        if p == "/img.png" and self.first_party():
            return self.send(200, "image/png", png())
        if p == "/tone.wav" and self.first_party():
            return self.send(200, "audio/wav", tone_wav())
        body = pages(p, run, query) if self.first_party() else second_origin_pages(p, run, query)
        if body is None:
            return self.send(404, "text/plain", b"not found")
        extra = {"Set-Cookie": "vhctx=1; Path=/; SameSite=Lax"} if p == "/link.html" else None
        return self.send(200, "text/html; charset=utf-8", body, extra)

    def picture(self, p, query):
        """Slice 10a image-fetch targets (both origins). The log shows cookie/Referer per arrival."""
        if p in ("/pic/ok.png", "/beacon.js"):
            return self.send(200, "image/png", png())
        if p == "/pic/photo":
            return self.send(200, "image/jpeg", JPEG)
        if p == "/pic/drawing.svg":
            return self.send(200, "image/svg+xml", SVG)
        if p == "/pic/big.png":
            return self.send(200, "image/png", png() + b"\x00" * (11 * 1024 * 1024))
        if p == "/pic/signin.png":
            return self.send(401, "text/plain", b"sign in first")
        if p == "/pic/loop":
            return self.send(302, "text/plain", b"", {"Location": self.path})
        if p == "/pic/redirect":
            to = query.get("to", [""])[0]
            if not (to.startswith("/") or to.startswith(FIRST + "/") or to.startswith(SECOND + "/")):
                return self.send(400, "text/plain", b"fixture targets only")
            return self.send(302, "text/plain", b"", {"Location": to})
        return self.send(404, "text/plain", b"not found")

    def do_HEAD(self):
        self.do_GET()


def main():
    repo = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "context.jsonl"))
    args = parser.parse_args()
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = type("ContextHandler", (Handler,), {"log_path": log_path})
    server = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    print(f"context fixtures {FIRST}  (second origin {SECOND})")
    print(f"request log      {log_path}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
