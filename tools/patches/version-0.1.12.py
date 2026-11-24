"""Personal daily-app rebuild: monotonically advance the installed 0.1.11/12 release (GeckoView 161)."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 12\n        versionName = "0.1.11"\n',
     '        versionCode = 13\n        versionName = "0.1.12"\n'),
])])
