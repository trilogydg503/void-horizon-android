"""Add the reviewed location permissions to FoundationLaunchTest's exact permission set."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/FoundationLaunchTest.kt", [(
        '        // three are merged from GeckoView. Camera/microphone are runtime permissions;\n'
        '        // only explicit per-page consent opens their Android prompts.\n',
        '        // three are merged from GeckoView. Camera/microphone/location are runtime permissions;\n'
        '        // only explicit per-page consent opens their Android prompts.\n',
    ), (
        '            "android.permission.RECORD_AUDIO",\n',
        '            "android.permission.RECORD_AUDIO",\n'
        '            "android.permission.ACCESS_COARSE_LOCATION",\n'
        '            "android.permission.ACCESS_FINE_LOCATION",\n',
    )]),
])
