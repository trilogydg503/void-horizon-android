"""Personal release 0.1.16 (versionCode 17): Print for selected text (normal and private tabs) on top of 0.1.15
(owner: "Merge to main and rebuild the daily app", 2026-12-05). GeckoView 161.0.1 and Horizon Shield 0.7.1
unchanged."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 16
        versionName = "0.1.15"''', '''        versionCode = 17
        versionName = "0.1.16"'''),
    ]),
])
