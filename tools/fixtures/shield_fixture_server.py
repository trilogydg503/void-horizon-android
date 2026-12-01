r"""Multi-origin fixture servers for the Horizon Shield engine spike.

Two servers bound to loopback on the PC, reached from the phone through
targeted `adb reverse` mappings:

  first party   http://localhost:8711   pages under test
  third party   http://127.0.0.1:8712   /ads/* and /track/* = spike block targets
                                        /ok/*                = must stay allowed

`localhost` and `127.0.0.1` are different sites (hostname vs IP address), so
third-party/cross-site behaviour is genuinely exercised.

Every request either server receives is appended, one JSON object per line,
to logs/fixtures/requests.jsonl. That log is the evidence: a blocked cold-load
request must never appear in it, while allowed requests must.

Each page reads ?run=<id> and forwards it on every subresource it requests, so
one run's requests can be filtered from the log. Responses send
Cache-Control: no-store so a "cold load" really reaches the server.

Usage (PowerShell, repo root):
    python tools\fixtures\shield_fixture_server.py
    adb reverse tcp:8711 tcp:8711
    adb reverse tcp:8712 tcp:8712
    ...test...
    adb reverse --remove tcp:8711
    adb reverse --remove tcp:8712

Then open on the phone:  http://localhost:8711/?run=r1
"""
import argparse
import json
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from session_fixtures import restore_media_page
from private_fixtures import private_response
from cookie_fixtures import FRAME as COOKIE_FRAME, frame_response as cookie_frame, observed as cookie_observed, \
    top_response as cookie_top
from history_fixtures import history_response
from media_controls_fixtures import media_controls_response

FIRST_PORT = 8711
THIRD_PORT = 8712
FIRST = f"http://localhost:{FIRST_PORT}"
THIRD = f"http://127.0.0.1:{THIRD_PORT}"

LOG_LOCK = threading.Lock()

# A 1x1 transparent GIF.
PIXEL = bytes.fromhex(
    "47494638396101000100800000000000ffffff21f90401000000002c00000000"
    "010001000002024401003b"
)


def silent_wav(seconds=1, rate=8000):
    """A short silent PCM WAV, so media requests have a valid body."""
    frames = rate * seconds
    data_len = frames * 2
    header = b"RIFF" + (36 + data_len).to_bytes(4, "little") + b"WAVE"
    fmt = (b"fmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little")
           + (1).to_bytes(2, "little") + rate.to_bytes(4, "little")
           + (rate * 2).to_bytes(4, "little") + (2).to_bytes(2, "little")
           + (16).to_bytes(2, "little"))
    return header + fmt + b"data" + data_len.to_bytes(4, "little") + bytes(data_len)


WAV = silent_wav()


def tone_wav(seconds=6, rate=8000, freq=440, amplitude=600):
    """A quiet sine tone (about -35 dBFS), long enough for Gecko media control."""
    import math
    frames = rate * seconds
    samples = b"".join(
        int(amplitude * math.sin(2 * math.pi * freq * i / rate)).to_bytes(2, "little", signed=True)
        for i in range(frames))
    header = b"RIFF" + (36 + len(samples)).to_bytes(4, "little") + b"WAVE"
    fmt = (b"fmt " + (16).to_bytes(4, "little") + (1).to_bytes(2, "little")
           + (1).to_bytes(2, "little") + rate.to_bytes(4, "little")
           + (rate * 2).to_bytes(4, "little") + (2).to_bytes(2, "little")
           + (16).to_bytes(2, "little"))
    return header + fmt + b"data" + len(samples).to_bytes(4, "little") + samples


TONE = tone_wav()


def newtab_page(run):
    """Tabs: the top block opens the cold Shield page with window.open; the link below uses target=_blank."""
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>newtab {run}</title>"
        "<style>body{margin:0;background:#05080b;color:#e6edf1;font:16px sans-serif}"
        "#open{display:block;width:100%;height:220px;font-size:26px;background:#0b3d2e;color:#fff;border:0}"
        "a{display:block;padding:40px 16px;color:#21d4ed;font-size:22px}</style>"
        "</head><body>"
        f"<button id='open' onclick=\"window.open('{FIRST}/cold.html?run={run}w','_blank')\">window.open</button>"
        f"<a target='_blank' href='{FIRST}/cold.html?run={run}l'>target=_blank link</a>"
        "</body></html>"
    )


def fullscreen_page(run):
    """BUG-017: tap to enter fullscreen; title reports coverage of the screen."""
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>fs {run}: idle</title>"
        "<style>body{margin:0;background:#05080b;color:#e6edf1;font:16px sans-serif}"
        "#stage{height:240px;display:flex;align-items:center;justify-content:center;"
        "background:#0b3d2e;font-size:28px}#stage:fullscreen{width:100vw;height:100vh}</style>"
        "</head><body><div id='stage'>Tap for fullscreen</div><script>"
        f"var RUN='{run}',s=document.getElementById('stage');"
        "function report(){var fs=document.fullscreenElement?'on':'off';"
        "var h=Math.round(100*window.innerHeight/screen.height),w=Math.round(100*window.innerWidth/screen.width);"
        "document.title='fs '+RUN+': '+fs+' h='+h+' w='+w;"
        f"new Image().src='{THIRD}/ok/fs-report?run='+RUN+'&case=fullscreen&state='+encodeURIComponent(document.title);}}"
        "s.onclick=function(){if(!document.fullscreenElement){s.requestFullscreen().catch(function(e){"
        "document.title='fs '+RUN+': fail '+e.name;});}};"
        "document.addEventListener('fullscreenchange',function(){setTimeout(report,800);});"
        "window.addEventListener('resize',function(){setTimeout(report,300);});"
        "report();</script></body></html>"
    )


def media_bg_page(run):
    """BUG-016: user-started looping audio that reports its own state; it never pauses itself."""
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>media {run}</title>"
        "<style>body{background:#05080b;color:#e6edf1;font:16px sans-serif;margin:0}"
        "#play{display:block;width:100%;height:220px;font-size:28px;background:#0b3d2e;color:#fff;border:0}</style>"
        "</head><body><button id='play'>Play tone</button><p id='s'>idle</p>"
        f"<audio id='a' loop preload='auto' src='{THIRD}/ok/tone.wav?run={run}'></audio>"
        "<script>"
        f"var RUN='{run}',n=0,a=document.getElementById('a');"
        "function rep(ev){n++;var q='run='+RUN+'&case=media-bg&ev='+ev+'&n='+n+'&t='+a.currentTime.toFixed(1)"
        "+'&paused='+a.paused+'&vis='+document.visibilityState;"
        f"new Image().src='{THIRD}/ok/media-report?'+q;document.getElementById('s').textContent=q;}}"
        "['play','playing','pause','waiting','suspend','stalled','ended','emptied'].forEach(function(e){"
        "a.addEventListener(e,function(){rep(e);});});"
        "document.addEventListener('visibilitychange',function(){rep('visibility');});"
        "window.addEventListener('pagehide',function(){rep('pagehide');});"
        "setInterval(function(){rep('tick');},2000);"
        "document.getElementById('play').onclick=function(){a.play().then(function(){rep('started');},"
        "function(e){rep('playfail-'+e.name);});};"
        "</script></body></html>"
    )


def page(title, body, run):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
 body {{ background:#05080b; color:#e6edf1; font:16px/1.5 sans-serif; margin:16px; }}
 a {{ color:#21d4ed; }} code {{ color:#0ff09e; }}
 .ad-banner {{ background:#402020; padding:8px; }}
</style>
<script>window.RUN = {json.dumps(run)};</script>
<script src="{FIRST}/static/first-party.js?run={run}"></script>
</head><body>
<h1>{title}</h1>
<p>run <code>{run}</code></p>
{body}
</body></html>"""


def case_pages(run):
    q = f"run={run}"
    cases = {
        "/": (
            "Shield fixtures",
            "<ul>"
            f"<li><a href='/cold.html?{q}'>cold: script, image, fetch, XHR, iframes</a></li>"
            f"<li><a href='/popup.html?{q}'>popup: window.open + target=_blank</a></li>"
            f"<li><a href='/popup-auto.html?{q}'>popup: automatic window.open</a></li>"
            f"<li><a href='/redirect.html?{q}'>redirect: allowed URL 302 to blocked URL</a></li>"
            f"<li><a href='/media.html?{q}'>media: audio from blocked and allowed URLs</a></li>"
            f"<li><a href='/sw.html?{q}'>service worker: worker fetches a blocked URL</a></li>"
            "</ul>",
        ),
        "/cold.html": (
            "Cold load",
            f"<script src='{THIRD}/ads/blocked.js?{q}&case=cold-script'></script>"
            f"<script src='{THIRD}/ok/allowed.js?{q}&case=cold-script-ok'></script>"
            f"<img alt='' src='{THIRD}/ads/pixel.gif?{q}&case=cold-img'>"
            f"<img alt='' src='{THIRD}/ok/photo.gif?{q}&case=cold-img-ok'>"
            f"<iframe title='blocked frame' src='{THIRD}/ads/frame.html?{q}&case=cold-frame'></iframe>"
            f"<iframe title='allowed frame' src='{THIRD}/ok/frame.html?{q}&case=cold-frame-ok'></iframe>"
            "<div class='ad-banner' id='ad-banner'>cosmetic target: .ad-banner</div>"
            "<script>"
            f"fetch('{THIRD}/track/beacon?{q}&case=cold-fetch').catch(()=>{{}});"
            f"fetch('{THIRD}/ok/data.json?{q}&case=cold-fetch-ok').catch(()=>{{}});"
            "var x=new XMLHttpRequest();"
            f"x.open('GET','{THIRD}/track/xhr?{q}&case=cold-xhr');x.send();"
            "</script>",
        ),
        "/popup.html": (
            "Popup",
            f"<p><a target='_blank' href='{THIRD}/ads/landing.html?{q}&case=popup-link'>target=_blank to blocked URL</a></p>"
            f"<p><button onclick=\"window.open('{FIRST}/popup-child.html?{q}','_blank')\">window.open first-party child</button></p>",
        ),
        "/popup-auto.html": (
            "Popup (automatic)",
            "<p id='p'>opening...</p><script>"
            f"var w=window.open('{FIRST}/popup-child.html?{q}','_blank');"
            "document.getElementById('p').textContent = w ? 'window.open returned a window' : 'window.open returned null';"
            "</script>",
        ),
        "/popup-child.html": (
            "Popup child",
            f"<img alt='' src='{THIRD}/ads/pixel.gif?{q}&case=popup-child-img'>"
            f"<img alt='' src='{THIRD}/ok/photo.gif?{q}&case=popup-child-img-ok'>",
        ),
        "/redirect.html": (
            "Redirect",
            f"<img alt='' src='{THIRD}/ok/redirect?{q}&case=redirect-img'>"
            f"<p><a href='{THIRD}/ok/redirect-nav?{q}&case=redirect-nav'>navigate via allowed URL that redirects to a blocked URL</a></p>",
        ),
        "/redirect-nav-auto.html": (
            "Redirect (navigation)",
            "<p>navigating...</p><script>"
            f"location.href='{THIRD}/ok/redirect-nav?{q}&case=redirect-nav-auto';"
            "</script>",
        ),
        "/ws.html": (
            "WebSocket",
            "<p id='ws'>opening...</p><script>"
            "var out=document.getElementById('ws');out.textContent='';"
            "function open(u){try{var s=new WebSocket(u);"
            "s.onerror=function(){out.textContent+=' error:'+u.split('?')[0];};"
            "s.onopen=function(){out.textContent+=' open:'+u.split('?')[0];};}"
            "catch(e){out.textContent+=' throw:'+e;}}"
            f"open('ws://127.0.0.1:{THIRD_PORT}/ads/socket?{q}&case=ws');"
            f"open('ws://127.0.0.1:{THIRD_PORT}/ok/socket?{q}&case=ws-ok');"
            "</script>",
        ),
        "/engine.html": (
            "Engine: exception + cosmetic",
            f"<img alt='' src='{THIRD}/ads/exception-allowed.gif?{q}&case=engine-exception'>"
            f"<img alt='' src='{THIRD}/ads/pixel.gif?{q}&case=engine-blocked'>"
            "<div class='ad-banner' id='ad-banner'>cosmetic target: .ad-banner</div>"
            "<p id='state'>checking...</p><script>"
            "setTimeout(function(){"
            "var el=document.getElementById('ad-banner');"
            "var hidden=getComputedStyle(el).display==='none';"
            "document.getElementById('state').textContent=hidden?'banner hidden':'banner visible';"
            f"fetch('{THIRD}/ok/cosmetic-report?{q}&case=cosmetic&state='+(hidden?'hidden':'visible')).catch(function(){{}});"
            "},3000);"
            "</script>",
        ),
        "/media.html": (
            "Media",
            f"<p>blocked:</p><audio controls preload='auto' src='{THIRD}/ads/sound.wav?{q}&case=media'></audio>"
            f"<p>allowed:</p><audio controls preload='auto' src='{THIRD}/ok/sound.wav?{q}&case=media-ok'></audio>",
        ),
        "/sw.html": (
            "Service worker",
            "<p id='sw'>registering...</p><script>"
            "if ('serviceWorker' in navigator) {"
            f"navigator.serviceWorker.register('/sw.js?{q}').then(function(){{"
            "return navigator.serviceWorker.ready;}).then(function(r){"
            f"r.active.postMessage('{THIRD}/track/sw-beacon?{q}&case=sw-fetch');"
            "document.getElementById('sw').textContent='worker asked to fetch tracker';"
            "}).catch(function(e){document.getElementById('sw').textContent='sw error: '+e;});"
            "} else { document.getElementById('sw').textContent='no serviceWorker support'; }"
            "</script>",
        ),
    }
    return cases


def scriptlet_page(run, nonce):
    """BUG-005: YouTube-shaped inline player data, read in the same inline script.

    The page reports whether the ad fields survived. Only a scriptlet that ran
    before this script (document_start, page world) can make them 'absent'.
    """
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>scriptlet: pending</title>"
        f"<script nonce='{nonce}'>"
        "var ytInitialPlayerResponse = {\"videoDetails\":{\"videoId\":\"fixture\"},"
        "\"adPlacements\":[{\"ad\":1}],\"playerAds\":[{\"ad\":1}]};"
        "(function(){"
        "var r=window.ytInitialPlayerResponse||{};"
        "var setState=r.adPlacements?'present':'absent';"
        "var video=r.videoDetails?'kept':'lost';"
        "var p=JSON.parse('{\"playerResponse\":{\"adPlacements\":[1],\"videoDetails\":{\"videoId\":\"fixture\"}}}');"
        "var prune=p.playerResponse.adPlacements?'present':'absent';"
        "var pvideo=p.playerResponse.videoDetails?'kept':'lost';"
        "var state='set='+setState+' prune='+prune+' video='+video+'/'+pvideo;"
        f"document.title='scriptlet {run}: '+state;"
        f"new Image().src='{THIRD}/ok/scriptlet-report?run={run}&case=scriptlet&state='+encodeURIComponent(state);"
        "})();</script></head><body><p>Scriptlet fixture: see the page title.</p></body></html>"
    )


def scriptlet_csp(nonce):
    """YouTube's three enforced policies (2026-10-12), adapted to the fixture host."""
    return {"Content-Security-Policy": ", ".join([
        f"script-src 'unsafe-eval' 'self' 'unsafe-inline' {FIRST}",
        f"base-uri 'self';object-src 'none';script-src 'nonce-{nonce}' 'unsafe-inline' 'strict-dynamic' https: http: 'unsafe-eval'",
        "require-trusted-types-for 'script'",
    ])}


SW_JS = (
    "self.addEventListener('install', e => self.skipWaiting());\n"
    "self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));\n"
    "self.addEventListener('message', e => { fetch(e.data).catch(() => {}); });\n"
)


class FixtureHandler(BaseHTTPRequestHandler):
    server_version = "VoidHorizonFixture/1"
    log_path: Path = None  # set per server

    def log_message(self, fmt, *args):  # replace default stderr access log
        pass

    def record(self, status):
        entry = {
            "t": round(time.time(), 3),
            "server": "first" if self.server.server_port == FIRST_PORT else "third",
            "port": self.server.server_port,
            "method": self.command,
            "host": self.headers.get("Host", ""),
            "path": self.path,
            "status": status,
            "referer": self.headers.get("Referer", ""),
            "sec_fetch_dest": self.headers.get("Sec-Fetch-Dest", ""),
            "sec_fetch_site": self.headers.get("Sec-Fetch-Site", ""),
            "service_worker": self.headers.get("Service-Worker", ""),
        }
        if urlsplit(self.path).path == "/private/storage.html":
            # Capture only this fixture's synthetic key, never arbitrary Cookie headers.
            query = parse_qs(urlsplit(self.path).query)
            key = "vh-private-" + "".join(c for c in query.get("key", [""])[0] if c.isalnum())[:40]
            values = dict(part.strip().split("=", 1) for part in self.headers.get("Cookie", "").split(";") if "=" in part)
            value = values.get(key, "empty")
            entry["private_cookie"] = value if value in {"empty", "normal", "secret", "shared"} else "unexpected"
        if urlsplit(self.path).path == COOKIE_FRAME:
            # Only the run's synthetic cookie, as empty/1/unexpected; never other Cookie content.
            entry["tp_cookie"] = cookie_observed(self.headers.get("Cookie", ""), parse_qs(urlsplit(self.path).query))
        line = json.dumps(entry, sort_keys=True)
        with LOG_LOCK:
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        print(f"{entry['server']:5} {status} {self.command} {self.path}", flush=True)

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

    def send_slow(self, size, disposition):
        """Streams zeros slowly (~16 s) so a download can be cancelled midway."""
        self.record(200)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", disposition)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        chunk = bytes(64 * 1024)
        sent = 0
        try:
            while sent < size and self.command != "HEAD":
                self.wfile.write(chunk[: min(len(chunk), size - sent)])
                sent += len(chunk)
                time.sleep(0.15)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the browser cancelled

    def send_held(self, run):
        """Slice 10b: 16 MiB of a known pattern, paced (~19 s), then logs how the transfer ended.

        The end row (path /_transfer_end) says "complete" when every byte was written and
        "aborted" when the browser closed the response early (Cancel, picker limit).
        """
        size = 16 * 1024 * 1024
        self.record(200)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", 'attachment; filename="held.bin"')
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        chunk = bytes(range(256)) * 256
        sent = 0
        ended = "complete"
        try:
            while sent < size and self.command != "HEAD":
                self.wfile.write(chunk[: min(len(chunk), size - sent)])
                self.wfile.flush()
                sent += min(len(chunk), size - sent)
                time.sleep(0.075)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            ended = "aborted"
        entry = {"t": round(time.time(), 3), "port": self.server.server_port, "path": f"/_transfer_end?run={run}",
                 "transfer": ended, "sent": sent}
        with LOG_LOCK:
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, sort_keys=True) + "\n")

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        parts = urlsplit(self.path)
        query = parse_qs(parts.query)
        run = "".join(ch for ch in query.get("run", ["none"])[0] if ch.isalnum() or ch in "-_")[:40] or "none"
        p = parts.path
        third = self.server.server_port == THIRD_PORT

        from page_display_fixtures import response as display_response
        display = display_response(p)
        if display is not None:
            return self.send(*display)

        from appearance_fixtures import response as appearance_response
        appearance = appearance_response(p)
        if appearance is not None:
            return self.send(*appearance)

        from site_scriptlet_fixtures import response as site_scriptlet_response
        site_scriptlet = site_scriptlet_response(p)
        if site_scriptlet is not None:
            return self.send(*site_scriptlet)

        from popup_fixtures import response as popup_response
        popup = popup_response(self.path)
        if popup is not None:
            return self.send(*popup)

        from pdf_fixtures import response as pdf_response
        pdf = pdf_response(p, run)
        if pdf is not None:
            return self.send(*pdf)

        if not third:
            private = private_response(p, query, run, THIRD)
            if private is not None:
                return self.send(*private)
            top = cookie_top(p, query, run, THIRD)
            if top is not None:
                return self.send(*top)
            if p == "/download/report.txt":
                body = (f"VOID HORIZON download fixture run={run}\n" * 8000).encode()
                return self.send(200, "text/plain; charset=utf-8", body,
                                 {"Content-Disposition": 'attachment; filename="report.txt"'})
            if p == "/download/tool.apk":
                return self.send(200, "application/vnd.android.package-archive", b"PK\x03\x04 fixture, not an app\n",
                                 {"Content-Disposition": 'attachment; filename="tool.apk"'})
            if p == "/download/evil":
                return self.send(200, "application/octet-stream", b"hostile name fixture\n",
                                 {"Content-Disposition": 'attachment; filename="../../etc/passwd.txt"'})
            if p == "/download/slow.bin":
                return self.send_slow(6 * 1024 * 1024, 'attachment; filename="slow.bin"')
            if p == "/download/held.bin":
                return self.send_held(run)
            if p == "/youtube-chain.html":
                from youtube_chain_fixtures import response as chain_response
                return self.send(*chain_response(run, THIRD))
            from youtube_controls_fixtures import response as youtube_controls_response
            youtube_controls = youtube_controls_response(p, run, THIRD)
            if youtube_controls is not None:
                return self.send(*youtube_controls)
            controls = media_controls_response(p, query, run, THIRD)
            if controls is not None:
                return self.send(*controls)
            if p.startswith("/history/"):
                status, ctype, body, extra = history_response(p, run, FIRST)
                return self.send(status, ctype, body, extra)
            from find_fixtures import response as find_response
            found = find_response(p, run, THIRD)
            if found is not None:
                return self.send(*found)
            if p == "/newtab.html":
                return self.send(200, "text/html; charset=utf-8", newtab_page(run).encode())
            if p == "/fullscreen.html":
                return self.send(200, "text/html; charset=utf-8", fullscreen_page(run).encode())
            if p == "/restore-media.html":
                return self.send(200, "text/html; charset=utf-8", restore_media_page(run).encode())
            if p == "/media-bg.html":
                return self.send(200, "text/html; charset=utf-8", media_bg_page(run).encode())
            if p == "/scriptlet.html":
                nonce = secrets.token_urlsafe(16)
                return self.send(200, "text/html; charset=utf-8", scriptlet_page(run, nonce).encode(),
                                 scriptlet_csp(nonce))
            pages = case_pages(run)
            if p in pages:
                title, body = pages[p]
                return self.send(200, "text/html; charset=utf-8", page(title, body, run).encode())
            if p == "/sw.js":
                return self.send(200, "text/javascript", SW_JS.encode(),
                                 {"Service-Worker-Allowed": "/"})
            if p == "/static/first-party.js":
                return self.send(200, "text/javascript", b"window.FIRST_PARTY_OK = true;\n")
            if p == "/favicon.ico":
                return self.send(404, "text/plain", b"")
            return self.send(404, "text/plain", b"not found\n")

        # Third-party server.
        cookie = cookie_frame(p, query, run)
        if cookie is not None:
            return self.send(*cookie)
        if p.endswith("/redirect") or p.endswith("/redirect-nav"):
            target = f"{THIRD}/ads/after-redirect?{parts.query}"
            return self.send(302, "text/plain", b"", {"Location": target})
        if p.endswith(".js"):
            return self.send(200, "text/javascript", f"/* {p} */\n".encode())
        if p.endswith(".gif"):
            return self.send(200, "image/gif", PIXEL)
        if p.endswith("/tone.wav"):
            return self.send(200, "audio/wav", TONE)
        if p.endswith(".wav"):
            return self.send(200, "audio/wav", WAV)
        if p.endswith(".json"):
            return self.send(200, "application/json", b'{"ok":true}\n',
                             {"Access-Control-Allow-Origin": "*"})
        from find_fixtures import third_party_response as find_third_party
        found = find_third_party(p)
        if found is not None:
            return self.send(*found)
        if p == "/ok/frame.html":
            body = (f"<!doctype html><title>allowed frame</title><p>allowed frame</p>"
                    f"<img alt='' src='{THIRD}/ads/frame-inner.gif?{parts.query}'>"
                    f"<img alt='' src='{THIRD}/ok/frame-inner.gif?{parts.query}'>").encode()
            return self.send(200, "text/html; charset=utf-8", body)
        if p.endswith(".html") or p.endswith("/after-redirect"):
            body = f"<!doctype html><title>{p}</title><p>third party {p}</p>".encode()
            return self.send(200, "text/html; charset=utf-8", body)
        return self.send(200, "text/plain", b"ok\n", {"Access-Control-Allow-Origin": "*"})


def serve(port, log_path):
    handler = type(f"Handler{port}", (FixtureHandler,), {"log_path": log_path})
    httpd = ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    repo = Path(__file__).resolve().parent.parent.parent
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(repo / "logs" / "fixtures" / "requests.jsonl"))
    args = parser.parse_args()
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)

    servers = [serve(FIRST_PORT, log_path), serve(THIRD_PORT, log_path)]
    print(f"first party  {FIRST}")
    print(f"third party  {THIRD}")
    print(f"request log  {log_path}")
    print("Ctrl+C to stop")
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
    finally:
        for s in servers:
            s.shutdown()


if __name__ == "__main__":
    main()
