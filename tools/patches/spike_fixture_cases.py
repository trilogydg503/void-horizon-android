"""Patch: extra Shield fixture cases for the engine spike.

- /popup-auto.html: calls window.open() on load (no tap needed), so popup
  attachment can be tested from adb.
- Third-party /ok/frame.html now loads one blocked (/ads/frame-inner.gif) and
  one allowed (/ok/frame-inner.gif) image, so blocking inside an allowed
  cross-site iframe is exercised.

Preflights every hunk before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_fixture_cases.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "fixtures" / "shield_fixture_server.py"

HUNKS = [
    (
        '        "/popup-child.html": (\n',
        '        "/popup-auto.html": (\n'
        '            "Popup (automatic)",\n'
        '            "<p id=\'p\'>opening...</p><script>"\n'
        '            f"var w=window.open(\'{FIRST}/popup-child.html?{q}\',\'_blank\');"\n'
        '            "document.getElementById(\'p\').textContent = w ? \'window.open returned a window\' : \'window.open returned null\';"\n'
        '            "</script>",\n'
        '        ),\n'
        '        "/popup-child.html": (\n',
    ),
    (
        '        if p.endswith(".html") or p.endswith("/after-redirect"):\n',
        '        if p == "/ok/frame.html":\n'
        '            body = (f"<!doctype html><title>allowed frame</title><p>allowed frame</p>"\n'
        '                    f"<img alt=\'\' src=\'{THIRD}/ads/frame-inner.gif?{parts.query}\'>"\n'
        '                    f"<img alt=\'\' src=\'{THIRD}/ok/frame-inner.gif?{parts.query}\'>").encode()\n'
        '            return self.send(200, "text/html; charset=utf-8", body)\n'
        '        if p.endswith(".html") or p.endswith("/after-redirect"):\n',
    ),
    (
        '            f"<li><a href=\'/popup.html?{q}\'>popup: window.open + target=_blank</a></li>"\n',
        '            f"<li><a href=\'/popup.html?{q}\'>popup: window.open + target=_blank</a></li>"\n'
        '            f"<li><a href=\'/popup-auto.html?{q}\'>popup: automatic window.open</a></li>"\n',
    ),
]


def plan(text, newline):
    states = []
    for old, new in HUNKS:
        old_n, new_n = old.replace("\n", newline), new.replace("\n", newline)
        done = text.count(new_n)
        if done == 1:
            states.append("applied")
            continue
        if done > 1:
            raise SystemExit(f"ABORT: replacement found {done} times: {new.strip()[:60]!r}")
        count = text.count(old_n)
        if count != 1:
            raise SystemExit(f"ABORT: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    if all(s == "applied" for s in states):
        return None
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: partially applied ({states}); refusing mixed state")
    for old, new in HUNKS:
        text = text.replace(old.replace("\n", newline), new.replace("\n", newline), 1)
    return text


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    try:
        new_text = plan(text, newline)
    except SystemExit as exc:
        print(exc)
        return 1
    if new_text is None:
        print(f"already applied: {TARGET}")
        return 0
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(new_text)
        os.replace(tmp, TARGET)
    except OSError as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"WRITE FAILED: {TARGET}: {exc}")
        return 1
    print(f"patched {TARGET}: {len(HUNKS)} hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
