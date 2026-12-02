"""Pin GeckoView 161.0.1 (161.0.20261130185826; owner: "There's a new engine update, lets get that in", 2026-12-02).
POM revision 7a5e357cc05e = FIREFOX_161_0_1_BUILD1 / FIREFOX-ANDROID_161_0_1_BUILD1 (a backout of a desktop
Wayland shm change). No separate security advisory for 161.0.1 (MFSA 2026-131 covers 161.0, already pinned).
POM dependency set identical to 161.0.
"""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "161.0.20261118180411"', 'geckoview = "161.0.20261130185826"')])])
