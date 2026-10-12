"""Patch: rename the fixture's *allowed* image from /ok/pixel.gif to /ok/photo.gif.

With real lists in Shield, EasyPrivacy's generic tracking-pixel rule
`/pixel.gif?` (easyprivacy.txt, version 202610121919) correctly blocks the
third-party /ok/pixel.gif?run=... — so the "allowed" control image looked like
a tracker. The control must be a neutral resource; blocked /ads/pixel.gif
stays as it is.

Preflights; already-applied is a no-op; unknown state aborts with no writes.

Usage (PowerShell, from the repo root):
    python tools\\patches\\fixture_allowed_image_name.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "fixtures" / "shield_fixture_server.py"
OLD = "/ok/pixel.gif?"
NEW = "/ok/photo.gif?"
EXPECTED = 2  # cold.html and popup-child.html


def main():
    if not TARGET.is_file():
        print(f"ABORT: missing {TARGET}")
        return 1
    text = TARGET.read_bytes().decode("utf-8")
    old_count, new_count = text.count(OLD), text.count(NEW)
    if old_count == 0 and new_count == EXPECTED:
        print(f"already applied: {TARGET}")
        return 0
    if old_count != EXPECTED or new_count != 0:
        print(f"ABORT: found {old_count}x {OLD!r} and {new_count}x {NEW!r}; expected {EXPECTED} and 0")
        return 1
    text = text.replace(OLD, NEW)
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
    print(f"patched {TARGET}: {EXPECTED} occurrence(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
