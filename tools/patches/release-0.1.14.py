"""Personal release 0.1.14 (versionCode 15): Appearance theme, Horizon Shield 0.7.0 (uBlock filters,
pop-up rules), BUG-110 router pages and Paste and go on top of 0.1.13."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 14
        versionName = "0.1.13"''', '''        versionCode = 15
        versionName = "0.1.14"'''),
    ]),
])
