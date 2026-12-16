"""Pin GeckoView 162.0.1 (162.0.20261214154921; owner: "New engine update out. lets get it in. run the gates",
2026-12-15). Firefox 162.0.1 = MFSA 2026-142 (impact High: CVE-2026-151049, invalid pointer in Layout: Generated
Content, Lists, and Counters; shared engine code). POM revision fdd738b6e672 = FIREFOX_162_0_1_BUILD1 /
FIREFOX-ANDROID_162_0_1_BUILD1 (git ce6adfe35a90, hg json-rev and GitHub tag agree). POM dependency set identical to
162.0; api.txt identical; AAR file list, manifest and proguard.txt identical.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "162.0.20261204170453"', 'geckoview = "162.0.20261214154921"')])])
