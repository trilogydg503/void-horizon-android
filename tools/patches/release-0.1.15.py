"""Personal release 0.1.15 (versionCode 16): GeckoView 161.0.1, Horizon Shield 0.7.1 (Ghostery 2.20.3, uAssets
00e7663ed6f1), BUG-114/115/116 on top of 0.1.14 (owner: "update the daily to the latest bump", 2026-12-02)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 15
        versionName = "0.1.14"''', '''        versionCode = 16
        versionName = "0.1.15"'''),
    ]),
])
