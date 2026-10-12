"""Patch BUG-002: address bar shows and pre-fills about:blank.

- BrowserTab.kt: the fresh session's about:blank is shown as an empty address.
- BrowserScreen.kt: the address field uses TextFieldValue and selects all
  text on focus, so typing replaces the current address (and a stray Enter
  can't resubmit a non-web address).
- strings.xml: remove the unused action_go string (lint UnusedResources).

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\BUG-002-address-bar-about-blank.py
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
                "            if (session === this@BrowserTab.session && url != null) this@BrowserTab.url = url\n",
                "            if (session === this@BrowserTab.session && url != null) {\n"
                "                // BUG-002: a fresh session reports about:blank; show it as no address.\n"
                "                this@BrowserTab.url = if (url == \"about:blank\") \"\" else url\n"
                "            }\n",
            ),
        ],
    ),
    (
        PKG / "ui" / "BrowserScreen.kt",
        [
            (
                "import androidx.compose.ui.text.font.FontWeight\n",
                "import androidx.compose.ui.text.TextRange\n"
                "import androidx.compose.ui.text.font.FontWeight\n",
            ),
            (
                "import androidx.compose.ui.text.input.KeyboardType\n",
                "import androidx.compose.ui.text.input.KeyboardType\n"
                "import androidx.compose.ui.text.input.TextFieldValue\n",
            ),
            (
                "    var text by remember { mutableStateOf(\"\") }\n",
                "    var text by remember { mutableStateOf(TextFieldValue(\"\")) }\n",
            ),
            (
                "            value = if (editing) text else tab.url,\n",
                "            value = if (editing) text else TextFieldValue(tab.url),\n",
            ),
            (
                "                tab.submit(text)\n",
                "                tab.submit(text.text)\n",
            ),
            (
                "                    if (state.isFocused && !editing) {\n"
                "                        text = tab.url\n",
                "                    if (state.isFocused && !editing) {\n"
                "                        // BUG-002: select all so typing replaces the current address.\n"
                "                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))\n",
            ),
        ],
    ),
    (
        Path("app") / "src" / "main" / "res" / "values" / "strings.xml",
        [
            (
                "    <string name=\"action_go\">Go</string>\n",
                "",
            ),
        ],
    ),
]


def plan(path, hunks, text, nl):
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", nl), new.replace("\n", nl)
        # Applied when the replacement is present once; an anchor that is part of
        # its own replacement (e.g. an inserted import) legitimately remains.
        if new_n and text.count(new_n) == 1 and (old_n in new_n or text.count(old_n) == 0):
            states.append("applied")
            continue
        if not new_n and text.count(old_n) == 0:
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
