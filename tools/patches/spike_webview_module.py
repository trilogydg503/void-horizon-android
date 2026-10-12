"""Patch: register the :spike-webview engine-spike module.

- settings.gradle.kts: include(":spike-webview")
- gradle/libs.versions.toml: androidx.webkit 1.17.1 (stable 2026-09-23,
  minSdk 24) for runtime feature detection (MULTI_PROFILE etc.).

The spike is a bounded Phase 0 prototype with its own application ID; it is
never part of the VOID HORIZON app or a release.

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_webview_module.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("settings.gradle.kts"),
        [('include(":app")\n', 'include(":app")\ninclude(":spike-webview")\n')],
    ),
    (
        Path("gradle") / "libs.versions.toml",
        [
            (
                'androidxCore = "1.19.1"\n',
                'androidxCore = "1.19.1"\n'
                'androidxWebkit = "1.17.1"\n',
            ),
            (
                'androidx-core = { group = "androidx.core", name = "core", version.ref = "androidxCore" }\n',
                'androidx-core = { group = "androidx.core", name = "core", version.ref = "androidxCore" }\n'
                'androidx-webkit = { group = "androidx.webkit", name = "webkit", version.ref = "androidxWebkit" }\n',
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
