r"""Generate the VOID HORIZON notification (status bar / media card) icon.

BUG-023. Derived from the EXISTING themed-icon layer
(app/src/main/res/mipmap-xxxhdpi/ic_launcher_monochrome.png, made by
make_android_icons.py); the launcher icons are not touched. Owner approved
this derivation on 2026-10-13.

Android draws notification small icons from the alpha channel only, so the
output is white with the source's alpha. The layer is limited to the 72 dp
region a launcher mask shows (the arc runs on into the 108 dp bleed), cropped
to its artwork, its strokes thickened so they stay legible at 24 dp, centred
in Material's 20 dp live area of a 24 dp canvas, and box-filtered down to
each density.

  app/src/main/res/drawable-<density>/ic_stat_void_horizon.png

Standard library only (no Pillow). Output is deterministic.

Usage (PowerShell, from the repo root):
    python tools\make_notification_icon.py
    python tools\make_notification_icon.py --preview     # ASCII preview, writes nothing
"""
import argparse
import os
import struct
import sys
import tempfile
import zlib
from pathlib import Path

SOURCE = Path("app/src/main/res/mipmap-xxxhdpi/ic_launcher_monochrome.png")
OUT_NAME = "ic_stat_void_horizon.png"
DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
CANVAS_DP = 24
LIVE_DP = 20
LAYER_DP = 108
VISIBLE_DP = 72  # adaptive-icon region a launcher mask shows
DILATE_PX = 5  # source px (xxxhdpi) added around each stroke
ALPHA_FLOOR = 8  # source alpha at or below this counts as empty for the crop
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def read_png_alpha(path):
    """Return (width, height, alpha rows) for an 8-bit, non-interlaced PNG."""
    data = path.read_bytes()
    if not data.startswith(PNG_SIG):
        sys.exit(f"{path}: not a PNG")
    pos, idat, ihdr = 8, [], None
    while pos < len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + length]
        if kind == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind == b"IEND":
            break
        pos += 12 + length
    width, height, depth, color, _, _, interlace = ihdr
    channels = {0: 1, 2: 3, 4: 2, 6: 4}.get(color)
    if depth != 8 or channels is None or interlace != 0:
        sys.exit(f"{path}: unsupported PNG (depth {depth}, color {color}, interlace {interlace})")
    raw = zlib.decompress(b"".join(idat))
    stride = width * channels
    rows, prev = [], bytearray(stride)
    for y in range(height):
        start = y * (stride + 1)
        ftype, line = raw[start], bytearray(raw[start + 1:start + 1 + stride])
        for i in range(stride):
            left = line[i - channels] if i >= channels else 0
            up = prev[i]
            if ftype == 1:
                line[i] = (line[i] + left) & 0xFF
            elif ftype == 2:
                line[i] = (line[i] + up) & 0xFF
            elif ftype == 3:
                line[i] = (line[i] + ((left + up) >> 1)) & 0xFF
            elif ftype == 4:
                ul = prev[i - channels] if i >= channels else 0
                p = left + up - ul
                pa, pb, pc = abs(p - left), abs(p - up), abs(p - ul)
                pred = left if pa <= pb and pa <= pc else (up if pb <= pc else ul)
                line[i] = (line[i] + pred) & 0xFF
            elif ftype != 0:
                sys.exit(f"{path}: bad filter {ftype} in row {y}")
        if channels in (2, 4):
            alpha = list(line[channels - 1::channels])
        else:  # no alpha channel: use luminance of the first channel
            alpha = list(line[0::channels])
        rows.append(alpha)
        prev = line
    return width, height, rows


def visible_only(width, height, rows):
    """Clear everything outside the centred VISIBLE_DP square of the 108 dp layer."""
    lo = round(width * (LAYER_DP - VISIBLE_DP) / 2 / LAYER_DP)
    hi = width - lo
    return [[a if lo <= x < hi and lo <= y < hi else 0 for x, a in enumerate(row)]
            for y, row in enumerate(rows)]


def dilate(rows, radius):
    """Separable square max filter: thickens strokes by `radius` px on each side."""
    if radius <= 0:
        return rows
    height, width = len(rows), len(rows[0])
    horiz = [[max(row[max(0, x - radius):x + radius + 1]) for x in range(width)] for row in rows]
    return [[max(horiz[yy][x] for yy in range(max(0, y - radius), min(height, y + radius + 1)))
             for x in range(width)] for y in range(height)]


def bounding_box(width, height, rows):
    xs = [x for y in range(height) for x in range(width) if rows[y][x] > ALPHA_FLOOR]
    ys = [y for y in range(height) if any(a > ALPHA_FLOOR for a in rows[y])]
    if not xs:
        sys.exit("source layer is empty")
    return min(xs), min(ys), max(xs) + 1, max(ys) + 1


def render(rows, box, size_px, live_px):
    """Box-filter the cropped artwork into a size_px square, centred, fitting live_px."""
    x0, y0, x1, y1 = box
    scale = live_px / max(x1 - x0, y1 - y0)  # output px per source px
    off_x = (size_px - (x1 - x0) * scale) / 2
    off_y = (size_px - (y1 - y0) * scale) / 2
    out = [[0.0] * size_px for _ in range(size_px)]
    for sy in range(y0, y1):
        oy0 = off_y + (sy - y0) * scale
        for sx in range(x0, x1):
            a = rows[sy][sx]
            if a == 0:
                continue
            ox0 = off_x + (sx - x0) * scale
            # Spread this source pixel's coverage over the output pixels it overlaps.
            for py in range(int(oy0), min(size_px, int(oy0 + scale) + 1)):
                cy = min(py + 1, oy0 + scale) - max(py, oy0)
                if cy <= 0:
                    continue
                for px in range(int(ox0), min(size_px, int(ox0 + scale) + 1)):
                    cx = min(px + 1, ox0 + scale) - max(px, ox0)
                    if cx > 0:
                        out[py][px] += a * cx * cy
    return [[min(255, round(v)) for v in row] for row in out]


def png_bytes(alpha_rows):
    size = len(alpha_rows)
    raw = b"".join(b"\x00" + bytes(c for a in row for c in (255, 255, 255, a)) for row in alpha_rows)

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body) & 0xFFFFFFFF)

    return (PNG_SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write_atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".png")
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
    os.replace(tmp, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--res", default="app/src/main/res", help="resource directory")
    parser.add_argument("--preview", action="store_true", help="print an ASCII preview, write nothing")
    args = parser.parse_args()

    width, height, rows = read_png_alpha(SOURCE)
    rows = visible_only(width, height, rows)
    box = bounding_box(width, height, rows)
    x0, y0, x1, y1 = box
    rows = dilate(rows, DILATE_PX)
    box = (max(0, x0 - DILATE_PX), max(0, y0 - DILATE_PX), min(width, x1 + DILATE_PX), min(height, y1 + DILATE_PX))
    print(f"source {SOURCE} {width}x{height}, artwork box {box}, dilate {DILATE_PX}px")

    if args.preview:
        for row in render(rows, box, 96, 80):
            print("".join(" .:-=+*#%@"[min(9, a * 10 // 256)] for a in row))
        return

    for name, factor in DENSITIES.items():
        size, live = round(CANVAS_DP * factor), round(LIVE_DP * factor)
        target = Path(args.res) / f"drawable-{name}" / OUT_NAME
        data = png_bytes(render(rows, box, size, live))
        if target.exists() and target.read_bytes() == data:
            print(f"unchanged {target} ({size} px)")
        else:
            write_atomic(target, data)
            print(f"wrote     {target} ({size} px)")


if __name__ == "__main__":
    main()
