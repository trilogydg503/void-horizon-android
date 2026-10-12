"""Patch: compile the GeckoView spike against API 37.2.

GeckoView 158.0.20261007201254 AAR metadata requires compileSdk 37.2
(checkDebugAarMetadata failure). Only :spike-gecko changes; targetSdk stays 37.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\spike_gecko_compilesdk_37_2.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("spike-gecko") / "build.gradle.kts"
OLD = "    compileSdk = 37\n"
NEW = (
    "    // GeckoView 158 AAR metadata requires compileSdk 37.2.\n"
    "    compileSdk {\n"
    "        version = release(37) {\n"
    "            minorApiLevel = 2\n"
    "        }\n"
    "    }\n"
)


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    old_n, new_n = OLD.replace("\n", nl), NEW.replace("\n", nl)
    if text.count(new_n) == 1 and text.count(old_n) == 0:
        print(f"already applied: {TARGET}")
        return 0
    count = text.count(old_n)
    if count != 1:
        print(f"ABORT: anchor matched {count} times, expected 1")
        return 1
    text = text.replace(old_n, new_n, 1)
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        os.replace(tmp, TARGET)
    except OSError as exc:
        if os.path.exists(tmp):
            os.remove(tmp)
        print(f"WRITE FAILED: {TARGET}: {exc}")
        return 1
    print(f"patched {TARGET}: 1 hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
