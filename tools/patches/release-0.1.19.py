"""Personal release 0.1.19 (versionCode 20): GeckoView 162.0.2 on top of 0.1.18 (owner: "there's an engine update
out. lets get updated and run the gates", 2026-12-21)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 19
        versionName = "0.1.18"''', '''        versionCode = 20
        versionName = "0.1.19"'''),
    ]),
])
