"""Personal daily-app rebuild: monotonically advance the installed 0.1.6/7 release."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 7\n        versionName = "0.1.6"\n',
     '        versionCode = 8\n        versionName = "0.1.7"\n'),
])])
