"""Filter-list update fixture origin for the in-app updater tests; reserve port 8714.

Debug builds list http://localhost:8714/lists/{scenario}/<file> as their test-only
update channel (engine-info.json `update.fixtureSources`; release builds have none).
Run alongside shield_fixture_server.py (8711/8712), whose third-party log
(logs/fixtures/requests.jsonl) is the prevention evidence for the marker images.
Map with targeted `adb reverse tcp:8714 tcp:8714`; remove with `--remove tcp:8714`.

Scenarios (`<kind>` or `<kind>-<12-digit version>`), applied to EasyList unless noted:
  ok-V          the bundled list with version V, plus marker rule ||127.0.0.1^*/update-marker-V/
                (EasyPrivacy: bundled list with version V)
  trusted-V     ok-V plus a trusted and an ordinary localhost scriptlet (the first must be stripped)
  truncated-V   both lists cut to their first 1,500 lines (fails the rule-count bound)
  nocanary-V    EasyList without its googlesyndication rules (fails the canaries)
  big           valid header, then over 8 MiB of comments
  badheader     an HTML page
  wrongtitle    header titled "Not EasyList"
  notutf8       valid header, then invalid UTF-8
  http500       HTTP 500
  redirect      302 to ok-209901019999 (the app refuses redirects)
  slow          headers and 64 KiB, then a 20 s stall

Pages: /marker.html?run=R&v=V&prev=P&ev=a|b&ep=a|b reports, in its title, whether the
update-marker-V / -P images loaded, plus an allowed control, a fixture ad and the two
scriptlet probes. The control request carries ev/ep so verify_filter_updates.py can
check the server log. Every /lists/ request is logged to logs/fixtures/list-requests.jsonl
(cookie and referer presence only, never values).
"""
import argparse
from datetime import datetime, timezone
import json
import re
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

PORT = 8714
THIRD = "http://127.0.0.1:8712"
REPO = Path(__file__).resolve().parent.parent.parent
LISTS = REPO / "tools" / "shield" / "lists"
LOG_LOCK = threading.Lock()
SCENARIO = re.compile(r"^(ok|trusted|truncated|nocanary|big|badheader|wrongtitle|notutf8|http500|redirect|slow)(?:-(\d{12}))?$")
# fanboy-annoyance.txt: Strict updates. ublock-filters.txt: uBO header, version from `! Last modified:`.
FILES = {"easylist.txt", "easyprivacy.txt", "fanboy-annoyance.txt", "ublock-filters.txt"}


def with_version(text, version):
    if text.startswith("! Title: "):
        try:
            when = datetime.strptime(version, "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
        except ValueError:
            return text
        stamp = when.strftime("%a, %d %b %Y %H:%M:%S +0000")
        return re.sub(r"^! Last modified: .*$", f"! Last modified: {stamp}", text, count=1, flags=re.M)
    return re.sub(r"^! Version: \d{12}$", f"! Version: {version}", text, count=1, flags=re.M)


def list_body(kind, version, file):
    text = (LISTS / file).read_text(encoding="utf-8")
    easylist = file == "easylist.txt"
    if kind in ("ok", "trusted", "truncated", "nocanary"):
        text = with_version(text, version or "209901010000")
    if kind == "truncated":
        return "\n".join(text.split("\n")[:1500]).encode()
    if not easylist:
        return text.encode()
    if kind in ("ok", "trusted"):
        text += f"\n! VOID HORIZON fixture marker\n||127.0.0.1^*/update-marker-{version}/\n"
        if kind == "trusted":
            text += ("localhost##+js(trusted-set-local-storage-item, vhTrusted, injected)\n"
                     "localhost##+js(set-constant, vhUpdateScriptlet, true)\n")
        return text.encode()
    if kind == "nocanary":
        return "\n".join(l for l in text.split("\n") if "googlesyndication" not in l).encode()
    header = "[Adblock Plus 2.0]\n! Version: 209901010000\n! Title: EasyList\n! Expires: 4 days (update frequency)\n"
    if kind == "big":
        pad = ("! " + "x" * 1022 + "\n").encode()
        return header.encode() + pad * (9 * 1024)
    if kind == "badheader":
        return b"<!doctype html><title>Not a list</title><p>captive portal</p>\n"
    if kind == "wrongtitle":
        return header.replace("Title: EasyList", "Title: Not EasyList").encode() + b"||ads.example^\n"
    if kind == "notutf8":
        return header.encode() + b"||ads.example^\n\xff\xfe\xfd\n"
    return text.encode()


def marker_page(q):
    def clean(name, pattern=r"[A-Za-z0-9_-]{1,40}", default=""):
        value = q.get(name, [default])[0]
        return value if re.fullmatch(pattern, value) else default
    run, v, prev = clean("run", default="none"), clean("v", r"\d{12}"), clean("prev", r"\d{12}")
    ev, ep = clean("ev", r"[ab]", "a"), clean("ep", r"[ab]", "a")
    es = clean("es", r"[ab]")  # Strict marker expectation (StrictModeTest); absent: not probed
    tail = f"run={run}&v={v}&prev={prev}&ev={ev}&ep={ep}" + (f"&es={es}" if es else "")
    strict_probe = (f"probe('strict', '{THIRD}/strict/1-popupally-pro-code.js/photo.gif?{tail}&case=fu-strict');"
                    if es else "")
    return f"""<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1">
<title>markers {run}: pending</title></head><body style="background:#05080b;color:white;font:18px sans-serif">
<h1>List update markers</h1><p id="s">pending</p>
<script>
const RUN = {json.dumps(run)};
const state = {{}};
function done() {{
  if (Object.keys(state).length < {5 if es else 4}) return;
  const trusted = localStorage.getItem('vhTrusted') === null ? 'unset' : 'set';
  localStorage.removeItem('vhTrusted'); // each load reports only what ran on that load
  const plain = window.vhUpdateScriptlet === true ? 'set' : 'unset';
  const text = `v=${{state.v}} prev=${{state.prev}} ok=${{state.ok}} ad=${{state.ad}} trusted=${{trusted}} plain=${{plain}}` + (state.strict ? ` strict=${{state.strict}}` : '');
  document.getElementById('s').textContent = text;
  document.title = `markers ${{RUN}}: ${{text}}`;
}}
function probe(key, url) {{
  const img = new Image();
  img.onload = () => {{ state[key] = 'loaded'; done(); }};
  img.onerror = () => {{ state[key] = 'blocked'; done(); }};
  img.src = url;
}}
probe('v', '{THIRD}/update-marker-{v or "none"}/photo.gif?{tail}&case=fu-v');
probe('prev', '{THIRD}/update-marker-{prev or "none"}/photo.gif?{tail}&case=fu-prev');
probe('ok', '{THIRD}/ok/photo.gif?{tail}&case=fu-ok');
probe('ad', '{THIRD}/ads/pixel.gif?{tail}&case=fu-ad');
{strict_probe}
</script></body></html>""".encode()


class Handler(BaseHTTPRequestHandler):
    server_version = "VoidHorizonListFixture/1"
    log_path: Path = None

    def log_message(self, *_):
        pass

    def record(self, status, size, scenario="", file=""):
        entry = {
            "t": round(time.time(), 3), "port": PORT, "method": self.command, "path": urlsplit(self.path).path,
            "scenario": scenario, "file": file, "status": status, "bytes": size,
            "user_agent": self.headers.get("User-Agent", "")[:200],
            "cookie_present": "Cookie" in self.headers, "referer_present": "Referer" in self.headers,
            "accept_encoding": self.headers.get("Accept-Encoding", "")[:80],
        }
        with LOG_LOCK, self.log_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(entry, sort_keys=True) + "\n")
        print(f"lists {status} {self.path} {size}", flush=True)

    def reply(self, status, ctype, body, scenario="", file="", extra=None):
        self.record(status, len(body), scenario, file)
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parts = urlsplit(self.path)
        if parts.path == "/selection.html":
            from list_selection_fixture import page
            return self.reply(200, "text/html; charset=utf-8", page(parts.query))
        if parts.path == "/marker.html":
            return self.reply(200, "text/html; charset=utf-8", marker_page(parse_qs(parts.query)))
        m = re.fullmatch(r"/lists/([a-z0-9-]{1,48})/([a-z-]{1,40}\.txt)", parts.path)
        if not m or m.group(2) not in FILES or not SCENARIO.match(m.group(1)):
            return self.reply(404, "text/plain", b"not found\n")
        scenario, file = m.group(1), m.group(2)
        kind, version = SCENARIO.match(scenario).groups()
        if kind == "http500":
            return self.reply(500, "text/plain", b"server error\n", scenario, file)
        if kind == "redirect":
            return self.reply(302, "text/plain", b"", scenario, file,
                              {"Location": f"http://localhost:{PORT}/lists/ok-209901019999/{file}"})
        body = list_body(kind, version, file)
        if kind == "slow":
            self.record(200, len(body), scenario, file)
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body[:65536])
                self.wfile.flush()
                time.sleep(20)
                self.wfile.write(body[65536:])
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass  # the app gave up, as it should
            return
        return self.reply(200, "text/plain; charset=utf-8", body, scenario, file)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--log", default=str(REPO / "logs" / "fixtures" / "list-requests.jsonl"))
    args = parser.parse_args()
    log_path = Path(args.log)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = type("ListHandler", (Handler,), {"log_path": log_path})
    server = ThreadingHTTPServer(("127.0.0.1", PORT), handler)
    print(f"List update fixture origin on loopback port {PORT}; log {log_path}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
