"""BUG-057: wait for the app-owned, keyboard-free painted fixture before a native tap."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/FullscreenTest.kt", [
    ('''        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
''', '''        compose.runOnIdle {
            androidx.core.view.WindowCompat.getInsetsController(compose.activity.window,
                compose.activity.window.decorView).hide(androidx.core.view.WindowInsetsCompat.Type.ime())
        }
        compose.waitUntil(10_000) {
            compose.runOnIdle {
                val decor = compose.activity.window.decorView
                val insets = androidx.core.view.ViewCompat.getRootWindowInsets(decor)
                compose.activity.hasWindowFocus() && insets != null &&
                    insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.ime()).bottom == 0
            }
        }
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val yPixel = (60f * view.resources.displayMetrics.density).toInt()
                val ready = yPixel < bitmap.height &&
                    bitmap.getPixel(bitmap.width / 8, yPixel) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle()
                ready
            }
        }
        val location = IntArray(2)
        val point = compose.runOnIdle {
            check(compose.activity.hasWindowFocus()) { "Fixture Activity lost focus; no input sent" }
            view.getLocationOnScreen(location)
            val offset = 60f * view.resources.displayMetrics.density
            check(view.isShown && offset < view.height) { "Fixture target outside viewport; no input sent" }
            (location[0] + view.width / 2f) to (location[1] + offset)
        }
        val x = point.first
        val y = point.second
'''),
])])
