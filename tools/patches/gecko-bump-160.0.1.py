"""Pin GeckoView 160.0.1 (MFSA 2026-130, impact High: CVE-2026-130020 CanvasWebGL on Android,
CVE-2026-130021 media playback use-after-free). POM revision b1145b07 = FIREFOX_160_0_1_BUILD1;
dependency set unchanged, api.txt identical to 160.0.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "160.0.20261104181552"', 'geckoview = "160.0.20261116130455"')])])
