"""Pin GeckoView 162.0 (162.0.20261204170453; owner: "There's a new engine update out. so lets get it in and run the
release gates", 2026-12-08). Firefox 162 = MFSA 2026-136 (impact High: 61 high, 0 critical; one Android item,
CVE-2026-147105, Reader Mode in Firefox for Android, moderate). POM revision 9fa68de01c40 =
FIREFOX-ANDROID_162_0_BUILD2 / FIREFOX-ANDROID_162_0_RELEASE (git 28eab01a, Lando hg<->git). POM dependency set
identical to 161.0.1.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "161.0.20261130185826"', 'geckoview = "162.0.20261204170453"')])])
