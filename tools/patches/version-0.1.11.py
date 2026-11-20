"""Personal daily-app rebuild: monotonically advance the installed 0.1.10/11 release (GeckoView 160.0.1)."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 11\n        versionName = "0.1.10"\n',
     '        versionCode = 12\n        versionName = "0.1.11"\n'),
])])
