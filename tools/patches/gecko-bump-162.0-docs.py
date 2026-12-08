"""ARCHITECTURE toolchain row and ENGINE-UPDATE-CHECK version for GeckoView 162.0 (the README gets its own dated
entry). ENGINE-UPDATE-CHECK still named 161.0 (the 161.0.1 bump missed it)."""
from patch_support import apply

apply([
    ("docs/ARCHITECTURE.md", [
        ('''| GeckoView | 161.0.20261130185826 | **161.0.1** since 2026-12-02: POM revision `7a5e357c…` = tag `FIREFOX_161_0_1_BUILD1` (hg-edge; a desktop Wayland backout), no separate advisory;''',
         '''| GeckoView | 162.0.20261204170453 | **162.0** since 2026-12-08: Firefox 162 (MFSA 2026-136, impact High: 61 high, 0 critical; one Android item, CVE-2026-147105 Reader Mode in Firefox for Android, moderate, a Fenix feature we do not use). POM revision `9fa68de0…` = git `28eab01a…` = tag `FIREFOX-ANDROID_162_0_BUILD2` / `FIREFOX-ANDROID_162_0_RELEASE` (hg json-rev); 26/26 prefs at that tag. POM dependency set identical to 161.0.1. `api.txt`: `PictureInPictureController.SessionPictureInPicture.setKeepActive` now returns `boolean`; added experimental credit-card security-code capture settings, `IPProtectionController.AuthProvider.onTokenRejected`, `SessionPdfFileSaver.save(boolean)`, `proguardUuid` — none used (no autocomplete storage delegate, so no card capture). AAR: same file list, manifest identical, +602,027 bytes (94,050,558); consumer `proguard.txt` adds `-keepnames` for Play-services FIDO Parcelables (a WebAuthn hang fix) and SnakeYAML. Offline notices: only the GeckoView entry changed. Before: **161.0.1** since 2026-12-02: POM revision `7a5e357c…` = tag `FIREFOX_161_0_1_BUILD1` (hg-edge; a desktop Wayland backout); Mozilla's index later lists MFSA 2026-139 for 161.0.1;'''),
    ]),
    ("docs/ENGINE-UPDATE-CHECK.md", [
        ('''- **Engine: GeckoView 161.0.20261118180411** (Firefox 161, debug since 2026-11-24), the version built into this app''',
         '''- **Engine: GeckoView 162.0.20261204170453** (Firefox 162, since 2026-12-08), the version built into this app'''),
    ]),
])
