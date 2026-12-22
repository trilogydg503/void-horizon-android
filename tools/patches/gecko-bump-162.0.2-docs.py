"""ARCHITECTURE toolchain row and ENGINE-UPDATE-CHECK version for GeckoView 162.0.2 (the README gets its own dated
entry)."""
from patch_support import apply

apply([
    ("docs/ARCHITECTURE.md", [
        ('''| GeckoView | 162.0.20261214154921 | **162.0.1** since 2026-12-15:''',
         '''| GeckoView | 162.0.20261218144139 | **162.0.2** since 2026-12-21: stability release, no security advisory listed for it (SVG text tab crash, reversed right-to-left text, blank page after a link, WebRTC fingerprint case, `dom.fetch.streaming_upload` now off). Android audio backend changed: cubeb AAudio asks `AudioManager` for sample rate and buffer size instead of opening a dummy stream (Bug 2099037). POM revision `b9752a64…` = git `240969af…` = tag `FIREFOX_162_0_2_BUILD1` / `FIREFOX-ANDROID_162_0_2_BUILD1` (hg json-rev, Lando and GitHub agree); 26/26 prefs at that tag. POM dependency set and `api.txt` identical to 162.0.1. AAR: same file list, manifest and consumer `proguard.txt` identical, -58,198 bytes (94,011,155; `libxul.so` -84,288). `omni.ja`: same 4,103 entries; only build identity, `WebRequestUpload.sys.mjs` (streamed bodies are no longer read) and the OneCRL revocation dump changed; no Remote Settings collection added. Before: **162.0.1** since 2026-12-15:'''),
    ]),
    ("docs/ENGINE-UPDATE-CHECK.md", [
        ('''- **Engine: GeckoView 162.0.20261214154921** (Firefox 162.0.1, since 2026-12-15), the version built into this app''',
         '''- **Engine: GeckoView 162.0.20261218144139** (Firefox 162.0.2, since 2026-12-21), the version built into this app'''),
    ]),
])
