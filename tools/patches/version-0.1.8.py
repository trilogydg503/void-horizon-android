"""Personal daily-app rebuild: monotonically advance the installed 0.1.7/8 release."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 8\n        versionName = "0.1.7"\n',
     '        versionCode = 9\n        versionName = "0.1.8"\n'),
])])
