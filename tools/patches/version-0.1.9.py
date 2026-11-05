"""Personal daily-app rebuild: monotonically advance the installed 0.1.8/9 release."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 9\n        versionName = "0.1.8"\n',
     '        versionCode = 10\n        versionName = "0.1.9"\n'),
])])
