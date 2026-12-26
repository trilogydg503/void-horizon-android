"""Personal release 0.1.20 (versionCode 21): BUG-123, BUG-124, BUG-125 and the app's own licence notice on top of
0.1.19 (owner: "yes, merge, push, and build 0.1.20", 2026-12-25)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionCode = 20
        versionName = "0.1.19"''', '''        versionCode = 21
        versionName = "0.1.20"'''),
    ]),
])
