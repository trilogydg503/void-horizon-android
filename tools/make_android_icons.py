r"""Generate VOID HORIZON Android launcher icons.

Uses the identical artwork as the desktop void-horizon.ico (obsidian tile,
emerald->cyan horizon arc, dawn flare, star field) and emits:

  app/src/main/res/mipmap-<density>/ic_launcher.png            legacy, rounded tile
  app/src/main/res/mipmap-<density>/ic_launcher_round.png      legacy, circle
  app/src/main/res/mipmap-<density>/ic_launcher_background.png adaptive, 108 dp
  app/src/main/res/mipmap-<density>/ic_launcher_foreground.png adaptive, 108 dp
  app/src/main/res/mipmap-<density>/ic_launcher_monochrome.png themed icon, 108 dp
  app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml
  app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml
  app/src/main/ic_launcher-playstore.png                       512 px, opaque

The adaptive foreground is solved against the background so that
background + foreground reproduces the desktop artwork exactly.

Usage (PowerShell, from the repo root):
    python tools\make_android_icons.py
    python tools\make_android_icons.py --main "app\src\main"
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image

DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}
LEGACY_DP = 48
ADAPTIVE_DP = 108
ADAPTIVE_VISIBLE_DP = 72  # the region that matches the desktop tile
STORE_PX = 512

EMERALD = np.array([0.06, 0.94, 0.62])
CYAN = np.array([0.13, 0.83, 0.93])
WHITE = np.array([1.0, 1.0, 1.0])
TILE_TOP = np.array([0.045, 0.062, 0.080])
TILE_BOT = np.array([0.016, 0.022, 0.030])
PLANET = np.array([0.008, 0.012, 0.016])

# Planet geometry in tile coordinates (desktop tile spans 0..1).
PCX, PCY, PR = 0.5, 1.40, 0.82
CREST_Y = PCY - PR

ADAPTIVE_XML = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@mipmap/ic_launcher_background" />\n'
    '    <foreground android:drawable="@mipmap/ic_launcher_foreground" />\n'
    '    <monochrome android:drawable="@mipmap/ic_launcher_monochrome" />\n'
    '</adaptive-icon>\n'
)


def rounded_rect_sd(nx, ny, margin, radius):
    half = 0.5 - margin
    qx = np.abs(nx - 0.5) - (half - radius)
    qy = np.abs(ny - 0.5) - (half - radius)
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    inside = np.minimum(np.maximum(qx, qy), 0)
    return outside + inside - radius


def render_scene(out_px, view=(0.0, 1.0), mask="rounded"):
    """Render at supersampled resolution.

    view: tile-coordinate range covered by the canvas on both axes.
    mask: "rounded" (desktop tile), "circle", or None (full bleed).
    Returns dict of float arrays at supersampled resolution.
    """
    span = view[1] - view[0]
    detail = out_px / span          # pixels across one desktop tile
    ss = max(2, min(8, 2600 // out_px))
    n = out_px * ss
    px = span / n                   # one supersampled pixel in tile units
    tp = 1.0 / detail               # one output pixel in tile units
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float64)
    nx = view[0] + (xx + 0.5) * px
    ny = view[0] + (yy + 0.5) * px

    small = detail <= 32
    margin = 0.02 if small else 0.045
    radius = 0.20

    # --- mask ---------------------------------------------------------------
    sd = rounded_rect_sd(nx, ny, margin, radius)
    if mask == "rounded":
        alpha = np.clip(0.5 - sd / px, 0, 1)
    elif mask == "circle":
        cd = np.hypot(nx - 0.5, ny - 0.5) - (0.5 - margin)
        alpha = np.clip(0.5 - cd / px, 0, 1)
    else:
        alpha = np.ones_like(nx)

    # --- sky ------------------------------------------------------------------
    t = ((ny - margin) / (1 - 2 * margin)).clip(0, 1)[..., None]
    rgb = TILE_TOP * (1 - t) + TILE_BOT * t
    if mask == "rounded" and detail >= 48:
        edge = np.clip(1 - np.abs(sd + 0.75 * tp) / (0.75 * tp), 0, 1)
        edge *= np.clip(1.2 - ny * 1.6, 0, 1)
        rgb += CYAN * (edge * 0.18)[..., None]

    if detail >= 64:
        rng = np.random.default_rng(1337)
        for _ in range(14):
            sx, sy = rng.uniform(0.14, 0.86), rng.uniform(0.12, 0.46)
            if abs(sx - 0.5) < 0.12 and sy > 0.36:
                continue
            r = np.hypot(nx - sx, ny - sy)
            s = rng.uniform(0.35, 0.8) * np.exp(-(r / (0.55 * tp)) ** 2)
            rgb += (WHITE * 0.6 + CYAN * 0.4) * s[..., None]
    sky = rgb.copy()

    # --- geometry -------------------------------------------------------------
    dx = nx - PCX
    dy = ny - PCY
    d = np.hypot(dx, dy)
    theta = np.arctan2(dx, -dy)
    hue = np.clip((nx - 0.1) / 0.8, 0, 1)[..., None]
    rim_color = EMERALD * (1 - hue) + CYAN * hue
    focus = np.exp(-(theta / 0.55) ** 2)

    # --- atmosphere -----------------------------------------------------------
    above = np.clip(d - PR, 0, None)
    glow_w = max(0.11, 2.5 * tp)
    atmos = np.exp(-above / glow_w) * (0.25 + 0.75 * focus) * 0.55
    atmos *= (d > PR - px)
    rgb += rim_color * atmos[..., None]

    # --- planet ---------------------------------------------------------------
    body2d = np.clip((PR - d) / px + 0.5, 0, 1)
    body = body2d[..., None]
    depth = np.clip((d - (PR - 0.35)) / 0.35, 0, 1)[..., None]
    planet_rgb = PLANET + rim_color * 0.10 * depth ** 3
    rgb = rgb * (1 - body) + planet_rgb * body

    # --- rim --------------------------------------------------------------------
    rim_w = max(0.030, 1.25 * tp)
    ring_dist = np.abs(d - PR)
    rim_glow = np.exp(-(ring_dist / max(0.045, 1.6 * tp)) ** 2) * (0.35 + 0.65 * focus) * 0.55
    rgb += rim_color * rim_glow[..., None]
    rim = np.clip((rim_w / 2 - ring_dist) / px + 0.5, 0, 1)
    rim_strength = 0.62 + 0.38 * focus
    rim_rgb = rim_color * (1 - 0.45 * focus[..., None]) + WHITE * (0.45 * focus[..., None])
    rim_a2d = rim * rim_strength
    rim_a = rim_a2d[..., None]
    rgb = rgb * (1 - rim_a) + rim_rgb * rim_a

    # --- flare ------------------------------------------------------------------
    fx = nx - PCX
    fy = ny - CREST_Y
    fr = np.hypot(fx, fy)
    core_r = max(0.032, 1.1 * tp)
    core = np.exp(-(fr / core_r) ** 2) * 1.6
    halo = np.exp(-(fr / max(0.11, 2.5 * tp)) ** 2) * 0.45
    thick = max(0.0055, 0.42 * tp)
    streak_h = np.exp(-(fy / thick) ** 2) * np.exp(-np.abs(fx) / 0.13) * 1.0
    streak_v = np.exp(-(fx / thick) ** 2) * np.exp(-np.abs(fy) / 0.075) * 0.8
    streak_v *= np.where(fy > 0, np.exp(-fy / 0.02), 1.0)
    if small:
        streak_v *= 0.6
    flare = core + halo + streak_h + streak_v
    rgb += (WHITE * 0.7 + CYAN * 0.3) * flare[..., None]

    # themed icon: crisp silhouette
    mono_w = max(0.045, 1.6 * tp)
    mono_rim = np.clip((mono_w / 2 - ring_dist) / px + 0.5, 0, 1)
    # themed icon: astroid sparkle
    astroid = (np.abs(fx / 1.25) ** (2 / 3) + np.abs(fy) ** (2 / 3)) ** 1.5
    mono_flare = np.clip((0.12 - astroid) / px + 0.5, 0, 1)
    mono = np.clip(np.maximum(mono_rim, mono_flare), 0, 1)

    return {
        "ss": ss,
        "rgb": np.clip(rgb, 0, 1),
        "sky": np.clip(sky, 0, 1),
        "body": body2d,
        "alpha": alpha,
        "mono": mono,
    }


def downsample(arr, ss):
    """Box-filter downsample by an integer factor (2D or HxWxC)."""
    h, w = arr.shape[:2]
    shape = (h // ss, ss, w // ss, ss) + arr.shape[2:]
    return arr.reshape(shape).mean(axis=(1, 3))


def to_image(rgb, alpha):
    rgba = np.dstack([rgb, alpha])
    return Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA")


def render_flat(out_px, mask):
    """Same pipeline as the desktop .ico: 8-bit image, LANCZOS downsample."""
    s = render_scene(out_px, mask=mask)
    img = to_image(s["rgb"], s["alpha"])
    return img.resize((out_px, out_px), Image.LANCZOS)


def render_adaptive(out_px):
    pad = (ADAPTIVE_DP - ADAPTIVE_VISIBLE_DP) / 2 / ADAPTIVE_VISIBLE_DP
    s = render_scene(out_px, view=(-pad, 1 + pad), mask=None)
    ss = s["ss"]
    full = downsample(s["rgb"], ss)
    sky = downsample(s["sky"], ss)
    body = downsample(s["body"], ss)
    mono = downsample(s["mono"], ss)

    # Solve foreground so that  fg_c * fg_a + sky * (1 - fg_a) == full.
    lift = (full - sky) / np.maximum(1 - sky, 1e-6)
    fg_a = np.clip(np.maximum(body, lift.max(axis=2)), 0, 1)
    safe = np.maximum(fg_a, 1e-6)[..., None]
    fg_c = np.clip((full - sky * (1 - fg_a[..., None])) / safe, 0, 1)
    fg_a = np.where(fg_a < 1 / 255, 0, fg_a)

    background = to_image(sky, np.ones(sky.shape[:2]))
    foreground = to_image(fg_c, fg_a)
    monochrome = to_image(np.ones_like(sky), mono)
    return background, foreground, monochrome


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    repo = Path(__file__).resolve().parent.parent
    parser.add_argument("--main", default=str(repo / "app" / "src" / "main"),
                        help="path to the app's src/main directory")
    args = parser.parse_args()
    main_dir = Path(args.main)
    res = main_dir / "res"
    written = []

    for name, scale in DENSITIES.items():
        folder = res / f"mipmap-{name}"
        folder.mkdir(parents=True, exist_ok=True)
        legacy_px = round(LEGACY_DP * scale)
        adaptive_px = round(ADAPTIVE_DP * scale)
        outputs = {
            "ic_launcher.png": render_flat(legacy_px, "rounded"),
            "ic_launcher_round.png": render_flat(legacy_px, "circle"),
        }
        bg, fg, mono = render_adaptive(adaptive_px)
        outputs["ic_launcher_background.png"] = bg
        outputs["ic_launcher_foreground.png"] = fg
        outputs["ic_launcher_monochrome.png"] = mono
        for filename, img in outputs.items():
            path = folder / filename
            img.save(path, optimize=True)
            written.append(path)

    anydpi = res / "mipmap-anydpi-v26"
    anydpi.mkdir(parents=True, exist_ok=True)
    for filename in ("ic_launcher.xml", "ic_launcher_round.xml"):
        path = anydpi / filename
        path.write_text(ADAPTIVE_XML, encoding="utf-8", newline="\n")
        written.append(path)

    store = render_flat(STORE_PX, None).convert("RGB")
    store_path = main_dir / "ic_launcher-playstore.png"
    store.save(store_path, optimize=True)
    written.append(store_path)

    for path in written:
        shown = path.relative_to(repo) if repo in path.parents else path
        print(f"wrote {shown}")
    print(f"{len(written)} files")


if __name__ == "__main__":
    main()
