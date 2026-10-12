"""Patch: make the themed-icon (monochrome) layer a crisp silhouette.

The first version summed glow, halo and atmosphere into the monochrome layer,
which Android's themed-icon tint renders as a grey haze. This keeps a solid,
slightly thicker horizon arc plus the flare core and streaks only.

Usage (PowerShell, from the repo root):
    python tools\\patches\\icons_crisp_monochrome.py
"""
import os
import sys
import tempfile
from pathlib import Path

TARGET = Path("tools") / "make_android_icons.py"
MARKER = "# themed icon: crisp silhouette"

HUNKS = [
    (
        "    mono = np.clip(rim_a2d + 0.55 * rim_glow + 0.9 * flare + 0.3 * atmos, 0, 1)\n",
        "    " + MARKER + "\n"
        "    mono_w = max(0.045, 1.6 * tp)\n"
        "    mono_rim = np.clip((mono_w / 2 - ring_dist) / px + 0.5, 0, 1)\n"
        "    mono_flare = core / 1.6 + 0.9 * (streak_h + streak_v)\n"
        "    mono = np.clip(np.maximum(mono_rim, mono_flare), 0, 1)\n",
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
