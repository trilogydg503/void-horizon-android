"""Personal release 0.1.5 (versionCode 6): Slices 3, 4, 7a, 7b (Strict) and BUG-082/083; installs over 0.1.4."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 5
        versionName = "0.1.4"
''', '''        versionCode = 6
        versionName = "0.1.5"
'''),
])])
