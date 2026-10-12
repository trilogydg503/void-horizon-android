"""Patch: main-frame redirect and WebSocket cases for the engine spike.

Fixture server (tools/fixtures/shield_fixture_server.py):
- /redirect-nav-auto.html: navigates the top frame to an allowed third-party
  URL that 302-redirects to a blocked one (no tap needed).
- /ws.html: opens WebSockets to a blocked (/ads/socket) and an allowed
  (/ok/socket) third-party URL. The fixture server does not speak WebSocket;
  the evidence is only whether the upgrade GET reaches it.

WebView spike (SpikeRules.kt): allow-list the two new cases.

Preflights every target; already-applied is a no-op; mixed or unknown state
aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_nav_ws_cases.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("tools") / "fixtures" / "shield_fixture_server.py",
        [
            (
                '        "/media.html": (\n',
                '        "/redirect-nav-auto.html": (\n'
                '            "Redirect (navigation)",\n'
                '            "<p>navigating...</p><script>"\n'
                '            f"location.href=\'{THIRD}/ok/redirect-nav?{q}&case=redirect-nav-auto\';"\n'
                '            "</script>",\n'
                '        ),\n'
                '        "/ws.html": (\n'
                '            "WebSocket",\n'
                '            "<p id=\'ws\'>opening...</p><script>"\n'
                '            "var out=document.getElementById(\'ws\');out.textContent=\'\';"\n'
                '            "function open(u){try{var s=new WebSocket(u);"\n'
                '            "s.onerror=function(){out.textContent+=\' error:\'+u.split(\'?\')[0];};"\n'
                '            "s.onopen=function(){out.textContent+=\' open:\'+u.split(\'?\')[0];};}"\n'
                '            "catch(e){out.textContent+=\' throw:\'+e;}}"\n'
                '            f"open(\'ws://127.0.0.1:{THIRD_PORT}/ads/socket?{q}&case=ws\');"\n'
                '            f"open(\'ws://127.0.0.1:{THIRD_PORT}/ok/socket?{q}&case=ws-ok\');"\n'
                '            "</script>",\n'
                '        ),\n'
                '        "/media.html": (\n',
            ),
        ],
    ),
    (
        Path("spike-webview") / "src" / "main" / "java" / "com" / "voidhorizon" / "spike" / "webview" / "SpikeRules.kt",
        [
            (
                '        "redirect" to "/redirect.html",\n',
                '        "redirect" to "/redirect.html",\n'
                '        "redirect-nav" to "/redirect-nav-auto.html",\n'
                '        "ws" to "/ws.html",\n',
            ),
        ],
    ),
]


def plan(path, hunks):
    text = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", newline), new.replace("\n", newline)
        done = text.count(new_n)
        if done == 1:
            states.append("applied")
            continue
        if done > 1:
            raise SystemExit(f"ABORT: {path}: replacement found {done} times: {new.strip()[:60]!r}")
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: {path}: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    if all(s == "applied" for s in states):
        return None
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
    for old, new in hunks:
        text = text.replace(old.replace("\n", newline), new.replace("\n", newline), 1)
    return text


def write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def main():
    staged = []
    for path, hunks in PATCHES:
        if not path.is_file():
            print(f"ABORT: missing {path}")
            return 1
        try:
            staged.append((path, plan(path, hunks), len(hunks)))
        except SystemExit as exc:
            print(exc)
            return 1
    changed = 0
    for path, new_text, n in staged:
        if new_text is None:
            print(f"already applied: {path}")
            continue
        try:
            write_atomic(path, new_text)
        except OSError as exc:
            print(f"WRITE FAILED: {path}: {exc}")
            return 1
        changed += 1
        print(f"patched {path}: {n} hunk(s)")
    print(f"{changed} file(s) changed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
