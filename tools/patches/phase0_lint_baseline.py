"""Patch: clear Phase 0 lint findings in the scaffold.

- AGP 9.4.0 -> 9.4.1 (stable patch release reported by lint
  AndroidGradlePluginVersion).
- Mark android:enableOnBackInvokedCallback as API 33+ with tools:targetApi so
  lint UnusedAttribute stops flagging an attribute that is intentionally
  ignored on older Android versions.

All targets are preflighted before anything is written. A target that is
already patched is a no-op; a mixed or unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\phase0_lint_baseline.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("gradle") / "libs.versions.toml",
        [('agp = "9.4.0"\n', 'agp = "9.4.1"\n')],
    ),
    (
        Path("app") / "src" / "main" / "AndroidManifest.xml",
        [
            (
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n',
                '<manifest xmlns:android="http://schemas.android.com/apk/res/android"\n'
                '    xmlns:tools="http://schemas.android.com/tools">\n',
            ),
            (
                '        android:enableOnBackInvokedCallback="true"\n',
                '        android:enableOnBackInvokedCallback="true"\n'
                '        tools:targetApi="33"\n',
            ),
        ],
    ),
]


def plan(path, hunks):
    """Return (new_text or None if already applied, newline) or raise SystemExit."""
    raw = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    text = raw
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", newline), new.replace("\n", newline)
        # Check the after-state first: an anchor may be a prefix of its replacement.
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
        return None, newline
    if any(s == "applied" for s in states):
        raise SystemExit(f"ABORT: {path}: partially applied ({states}); refusing mixed state")
    for old, new in hunks:
        text = text.replace(old.replace("\n", newline), new.replace("\n", newline), 1)
    return text, newline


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
            new_text, _ = plan(path, hunks)
        except SystemExit as exc:
            print(exc)
            return 1
        staged.append((path, new_text, len(hunks)))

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
