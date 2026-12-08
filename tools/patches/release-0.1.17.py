"""Personal release 0.1.17 (versionCode 18): GeckoView 162.0 and Horizon Shield 0.7.2 (uBlock filters at uAssets
a8a93908669f) on top of 0.1.16 (owner: "wait until next Geckoveiw engine update", 2026-12-07; "There's a new engine
update out. so lets get it in and run the release gates", 2026-12-08)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 17
        versionName = "0.1.16"''', '''        versionCode = 18
        versionName = "0.1.17"'''),
    ]),
])
