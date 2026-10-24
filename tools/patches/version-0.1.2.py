"""Personal release 0.1.2 (versionCode 3): portrait Tools menu; installs over 0.1.1 with the same key."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 2
        versionName = "0.1.1"
''', '''        versionCode = 3
        versionName = "0.1.2"
'''),
])])
