"""Personal daily-app rebuild: monotonically advance the installed 0.1.9/10 release (GeckoView 160)."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 10\n        versionName = "0.1.9"\n',
     '        versionCode = 11\n        versionName = "0.1.10"\n'),
])])
