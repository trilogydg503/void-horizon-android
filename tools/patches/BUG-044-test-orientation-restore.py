"""Restore the actual starting app orientation before returning its original orientation policy."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
    ('        val previous = compose.activity.requestedOrientation',
     '        val previous = compose.activity.requestedOrientation\n        val originalConfiguration = compose.activity.resources.configuration.orientation'),
    ('''            compose.runOnIdle { compose.activity.requestedOrientation = previous }
            compose.waitUntil(10_000) { compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_PORTRAIT }''',
     '''            // Restoring a policy (e.g. NOSENSOR/UNSPECIFIED) need not restore the starting rotation.
            compose.runOnIdle {
                compose.activity.requestedOrientation = if (originalConfiguration == Configuration.ORIENTATION_LANDSCAPE)
                    ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
            }
            compose.waitUntil(10_000) { compose.activity.resources.configuration.orientation == originalConfiguration }
            compose.runOnIdle { compose.activity.requestedOrientation = previous }'''),
])])
