"""Personal daily-app rebuild: monotonically advance the installed 0.1.12/13 release (inline address
completion and BUG-109; GeckoView 161 unchanged)."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('        versionCode = 13\n        versionName = "0.1.12"\n',
     '        versionCode = 14\n        versionName = "0.1.13"\n'),
])])
