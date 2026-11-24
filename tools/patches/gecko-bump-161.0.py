"""Pin GeckoView 161.0 (MFSA 2026-131, impact High: 59 high, 0 critical). POM revision b00bde68 =
FIREFOX_161_0_BUILD1 (git 9c70d5d4, Lando hg<->git); POM dependency set and api.txt identical to 160.0.1.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "160.0.20261116130455"', 'geckoview = "161.0.20261118180411"')])])
