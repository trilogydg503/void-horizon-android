"""Patch BUG-003: address bar stays focused and empty after submitting.

- BrowserTab.kt: a user-typed submission shows its URL at once. Page-initiated
  loads (popups, links) still wait for the engine's committed location, so a
  page cannot make the bar show an address that never commits (spoofing).
- BrowserScreen.kt: clear focus with force = true after Go.

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\BUG-003-address-bar-after-submit.py
"""
import os
import sys
import tempfile
from pathlib import Path

PKG = Path("app") / "src" / "main" / "java" / "com" / "voidhorizon" / "browser"

PATCHES = [
    (
        PKG / "browser" / "BrowserTab.kt",
        [
            (
                "            is AddressResult.Navigate -> load(r.url)\n",
                "            is AddressResult.Navigate -> {\n"
                "                // BUG-003: show the user's own typed target while it loads. Only for typed\n"
                "                // input — page-initiated loads wait for the committed location (no spoofing).\n"
                "                url = r.url\n"
                "                load(r.url)\n"
                "            }\n",
            ),
        ],
    ),
    (
        PKG / "ui" / "BrowserScreen.kt",
        [
            (
                "                keyboard?.hide()\n"
                "                focus.clearFocus()\n",
                "                keyboard?.hide()\n"
                "                focus.clearFocus(force = true)\n",
            ),
        ],
    ),
]


def plan(path, hunks, text, nl):
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        if text.count(new_n) == 1 and (old_n in new_n or text.count(old_n) == 0):
            states.append("applied")
            continue
        if text.count(old_n) != 1:
            raise SystemExit(f"ABORT: {path}: anchor matched {text.count(old_n)} times, expected 1: {old.strip()[:60]!r}")
        states.append("pending")
    return states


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
        text = path.read_bytes().decode("utf-8")
        nl = "\r\n" if "\r\n" in text else "\n"
        try:
            states = plan(path, hunks, text, nl)
        except SystemExit as exc:
            print(exc)
            return 1
        if all(s == "applied" for s in states):
            staged.append((path, None, len(hunks)))
            continue
        if any(s == "applied" for s in states):
            print(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
            return 1
        for old, new in hunks:
            text = text.replace(old.replace("\n", nl), new.replace("\n", nl), 1)
        staged.append((path, text, len(hunks)))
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
