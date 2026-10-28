"""Personal release 0.1.3 (versionCode 4): GeckoView 159 security update, BUG-073 Shield re-enable; installs over 0.1.2 with the same key."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 3
        versionName = "0.1.2"
''', '''        versionCode = 4
        versionName = "0.1.3"
'''),
])])
