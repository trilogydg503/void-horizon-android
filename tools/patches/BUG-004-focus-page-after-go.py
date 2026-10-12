"""Patch BUG-004: outside touch mode, focus returns to the address bar after Go.

- BrowserTab.kt: a successful typed navigation bumps contentFocusRequest.
- BrowserScreen.kt: GeckoHost keeps a reference to its GeckoView and requests
  focus for it whenever contentFocusRequest changes (after composition, so the
  first navigation from the New Tab panel also works).

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\BUG-004-focus-page-after-go.py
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
                "    /** A URL the user submitted before Shield was attached. */\n",
                "    /** Incremented when keyboard focus should move to the page (BUG-004). */\n"
                "    var contentFocusRequest: Int by mutableStateOf(0)\n"
                "        private set\n"
                "\n"
                "    /** A URL the user submitted before Shield was attached. */\n",
            ),
            (
                "                url = r.url\n"
                "                load(r.url)\n",
                "                url = r.url\n"
                "                load(r.url)\n"
                "                contentFocusRequest++\n",
            ),
        ],
    ),
    (
        PKG / "ui" / "BrowserScreen.kt",
        [
            (
                "import androidx.compose.runtime.Composable\n",
                "import androidx.compose.runtime.Composable\n"
                "import androidx.compose.runtime.LaunchedEffect\n",
            ),
            (
                "@Composable\n"
                "private fun GeckoHost(tab: BrowserTab) {\n"
                "    AndroidView(\n"
                "        factory = { context -> GeckoView(context) },\n",
                "@Composable\n"
                "private fun GeckoHost(tab: BrowserTab) {\n"
                "    val viewRef = remember { arrayOfNulls<GeckoView>(1) }\n"
                "    // BUG-004: after Go, keyboard focus belongs to the page (also outside touch mode).\n"
                "    LaunchedEffect(tab.contentFocusRequest) {\n"
                "        if (tab.contentFocusRequest > 0) viewRef[0]?.requestFocus()\n"
                "    }\n"
                "    AndroidView(\n"
                "        factory = { context -> GeckoView(context).also { viewRef[0] = it } },\n",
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
