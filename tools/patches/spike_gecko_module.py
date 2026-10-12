"""Patch: register the :spike-gecko engine-spike module (owner-approved 2026-10-12).

- settings.gradle.kts: Mozilla Maven repository restricted to the
  org.mozilla.geckoview group, and include(":spike-gecko").
- gradle/libs.versions.toml: geckoview-arm64-v8a 158.0.20261007201254
  (MPL-2.0; arm64 only, matching the Pixel 9a test phone).

Preflights every target before writing; already-applied is a no-op; mixed or
unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_module.py
"""
import os
import sys
import tempfile
from pathlib import Path

PATCHES = [
    (
        Path("settings.gradle.kts"),
        [
            (
                "    repositories {\n"
                "        google()\n"
                "        mavenCentral()\n"
                "    }\n",
                "    repositories {\n"
                "        google()\n"
                "        mavenCentral()\n"
                "        // GeckoView engine spike only; nothing else may resolve from here.\n"
                "        maven(\"https://maven.mozilla.org/maven2/\") {\n"
                "            content { includeGroup(\"org.mozilla.geckoview\") }\n"
                "        }\n"
                "    }\n",
            ),
            (
                'include(":spike-webview")\n',
                'include(":spike-webview")\ninclude(":spike-gecko")\n',
            ),
        ],
    ),
    (
        Path("gradle") / "libs.versions.toml",
        [
            (
                'androidxWebkit = "1.17.1"\n',
                'androidxWebkit = "1.17.1"\n'
                'geckoview = "158.0.20261007201254"\n',
            ),
            (
                'androidx-webkit = { group = "androidx.webkit", name = "webkit", version.ref = "androidxWebkit" }\n',
                'androidx-webkit = { group = "androidx.webkit", name = "webkit", version.ref = "androidxWebkit" }\n'
                'geckoview-arm64 = { group = "org.mozilla.geckoview", name = "geckoview-arm64-v8a", version.ref = "geckoview" }\n',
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
