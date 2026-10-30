"""Personal release 0.1.6 (versionCode 7): per-list Shield controls (Slice 7c), local address-bar
suggestions and Bing (Slice 5), bookmark folders and HTML export (Slice 6a); installs over 0.1.5
with the same key."""
from patch_support import apply

apply([("app/build.gradle.kts", [
    ('''        versionCode = 6
        versionName = "0.1.5"
''', '''        versionCode = 7
        versionName = "0.1.6"
'''),
])])
