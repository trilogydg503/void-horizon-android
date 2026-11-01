"""Resolve the visible GeckoView before dispatching its pixel capture to the UI thread."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/PageDisplayTest.kt", [
    ('    private fun markerHeight(): Int {\n        var rows = 0\n',
     '    private fun markerHeight(): Int {\n        val view = gecko()\n        var rows = 0\n'),
    ('            val bitmap = compose.runOnIdle { gecko().capturePixels() }.poll(2_000)\n',
     '            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)\n'),
])])
