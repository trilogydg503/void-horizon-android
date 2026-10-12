"""Patch: give the themed-icon (monochrome) layer a solid four-point sparkle.

The soft flare core/streaks read as a faint smudge once Android tints the
monochrome layer. An astroid-shaped sparkle at the horizon crest keeps the
dawn-flare identity as a crisp silhouette.

Usage (PowerShell, from the repo root):
    python tools\\patches\\icons_mono_sparkle.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "make_android_icons.py"
MARKER = "# themed icon: astroid sparkle"

HUNKS = [
    (
        "    mono_flare = core / 1.6 + 0.9 * (streak_h + streak_v)\n",
        "    " + MARKER + "\n"
        "    astroid = (np.abs(fx / 1.25) ** (2 / 3) + np.abs(fy) ** (2 / 3)) ** 1.5\n"
        "    mono_flare = np.clip((0.12 - astroid) / px + 0.5, 0, 1)\n",
    ),
]


def main():
    text = TARGET.read_text(encoding="utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    if MARKER in text:
        print("already applied; nothing to do")
        return 0
    for old, _ in HUNKS:
        count = text.count(old.replace("\n", newline))
        if count != 1:
            print(f"ABORT: anchor matched {count} times, expected 1: {old.strip()[:60]!r}")
            return 1
    for old, new in HUNKS:
        text = text.replace(old.replace("\n", newline), new.replace("\n", newline))
    fd, tmp = tempfile.mkstemp(dir=TARGET.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    os.replace(tmp, TARGET)
    print(f"patched {TARGET}: {len(HUNKS)} hunk(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
