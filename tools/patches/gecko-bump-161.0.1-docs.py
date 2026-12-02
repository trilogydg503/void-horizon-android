"""ARCHITECTURE toolchain row for GeckoView 161.0.1 (the README gets its own dated entry)."""
from patch_support import apply

apply([
    ("docs/ARCHITECTURE.md", [
        ('''| GeckoView | 161.0.20261118180411 | Firefox 161 (MFSA 2026-131, impact High: 59 high, 0 critical). POM revision''',
         '''| GeckoView | 161.0.20261130185826 | **161.0.1** since 2026-12-02: POM revision `7a5e357c…` = tag `FIREFOX_161_0_1_BUILD1` (hg-edge; a desktop Wayland backout), no separate advisory; POM dependency set and AAR manifest identical, no native or asset file added or removed; 26/26 prefs at that tag. Before: Firefox 161 (MFSA 2026-131, impact High: 59 high, 0 critical). POM revision'''),
    ]),
])
