"""Wait for the rendered fixture button before synthetic media/popup gestures (BUG-020)."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/TabsTest.kt", [
    ("        val x = location[0] + view.width / 2f", """        // Title/load callbacks do not establish that the compositor has painted the button.
        // Both gesture fixtures use the same solid emerald button near the page's top.
        compose.waitUntil(timeoutMillis = 10_000) {
            val capture = compose.runOnIdle { view.capturePixels() }
            val bitmap = capture.poll(2_000)
            if (bitmap == null) false else {
                val yPixel = (60f * view.resources.displayMetrics.density).toInt().coerceAtMost(bitmap.height - 1)
                val ready = bitmap.getPixel(bitmap.width / 8, yPixel) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle()
                ready
            }
        }
        compose.runOnIdle { view.getLocationOnScreen(location) }
        val x = location[0] + view.width / 2f"""),
])])
