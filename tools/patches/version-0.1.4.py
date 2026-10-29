"""Personal release 0.1.4 (versionCode 5): page dialogs and form pickers (BUG-078), the long-press
link/image menu (Slice 2) and no Android text actions in private tabs; installs over 0.1.3 with
the same key."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 4
        versionName = "0.1.3"
''', '''        versionCode = 5
        versionName = "0.1.4"
'''),
])])
