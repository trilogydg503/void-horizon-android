"""ARCHITECTURE toolchain row and ENGINE-UPDATE-CHECK version for GeckoView 162.0.1 (the README gets its own dated
entry)."""
from patch_support import apply

apply([
    ("docs/ARCHITECTURE.md", [
        ('''| GeckoView | 162.0.20261204170453 | **162.0** since 2026-12-08:''',
         '''| GeckoView | 162.0.20261214154921 | **162.0.1** since 2026-12-15: MFSA 2026-142 (impact High: CVE-2026-151049, invalid pointer in Layout: Generated Content, Lists, and Counters). POM revision `fdd738b6…` = git `ce6adfe3…` = tag `FIREFOX_162_0_1_BUILD1` / `FIREFOX-ANDROID_162_0_1_BUILD1` (hg json-rev and GitHub agree); 26/26 prefs at that tag. POM dependency set and `api.txt` identical to 162.0. AAR: same file list, manifest and consumer `proguard.txt` identical, +18,795 bytes (94,069,353; `libxul.so` +62,080). `omni.ja`: same 4,103 entries; default-pref changes only in WebRTC SDP parsing (`webrtc-sdp` with failover) and `media.peerconnection.allow_old_setParameters` (off, `*.google.com` allowlist); OneCRL revocation dump refreshed; no Remote Settings collection added. Before: **162.0** since 2026-12-08:'''),
    ]),
    ("docs/ENGINE-UPDATE-CHECK.md", [
        ('''- **Engine: GeckoView 162.0.20261204170453** (Firefox 162, since 2026-12-08), the version built into this app''',
         '''- **Engine: GeckoView 162.0.20261214154921** (Firefox 162.0.1, since 2026-12-15), the version built into this app'''),
    ]),
])
