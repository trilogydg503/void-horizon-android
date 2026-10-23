"""Personal release 0.1.1 (versionCode 2): engine update check; installs over 0.1.0 with the same key."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 1
        versionName = "0.1.0"
''', '''        versionCode = 2
        versionName = "0.1.1"
'''),
])])
