"""Patch BUG-001: instrumented tests crash on Android 17 (API 37).

Compose ui-test-junit4 1.12.1 resolves espresso-core 3.5.0 transitively, which
reflectively calls the hidden InputManager.getInstance() that API 37 removed:
    NoSuchMethodException: android.hardware.input.InputManager.getInstance []
espresso-core 3.7.0 (stable) uses getSystemService instead. Pin it for the
androidTest classpath.

All targets are preflighted before anything is written. Already-applied
targets are a no-op; mixed or unknown states abort with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\BUG-001-espresso-api37.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("gradle") / "libs.versions.toml",
        [
            (
                'androidxTestRunner = "1.7.0"\n',
                'androidxTestRunner = "1.7.0"\n'
                '# >= 3.7.0 required on API 37 (BUG-001); ui-test pulls 3.5.0 otherwise.\n'
                'espressoCore = "3.7.0"\n',
            ),
            (
                'androidx-test-runner = { group = "androidx.test", name = "runner", version.ref = "androidxTestRunner" }\n',
                'androidx-test-runner = { group = "androidx.test", name = "runner", version.ref = "androidxTestRunner" }\n'
                'androidx-test-espresso-core = { group = "androidx.test.espresso", name = "espresso-core", version.ref = "espressoCore" }\n',
            ),
        ],
    ),
    (
        Path("app") / "build.gradle.kts",
        [
            (
                "    androidTestImplementation(libs.androidx.test.runner)\n",
                "    androidTestImplementation(libs.androidx.test.runner)\n"
                "    androidTestImplementation(libs.androidx.test.espresso.core)\n",
            ),
        ],
    ),
]


def plan(path, hunks):
    """Return new text, or None when every hunk is already applied."""
    text = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    states = []
    for old, new in hunks:
        old_n, new_n = old.replace("\n", newline), new.replace("\n", newline)
        # Check the after-state first: each anchor is a prefix of its replacement.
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
