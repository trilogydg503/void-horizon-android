"""Personal release 0.1.18 (versionCode 19): GeckoView 162.0.1 (MFSA 2026-142, High) on top of 0.1.17 (owner: "New
engine update out. lets get it in. run the gates", 2026-12-15)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 18
        versionName = "0.1.17"''', '''        versionCode = 19
        versionName = "0.1.18"'''),
    ]),
])
