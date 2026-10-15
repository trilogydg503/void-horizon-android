"""Use actual measured size for touch targets; check visibility separately and dismiss IME for geometry."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
    ('''        compose.waitForIdle()
    }

    @Test fun bug042Address''',
     '''        compose.waitForIdle()
        // Geometry fixtures start without the previous Activity's keyboard transition.
        compose.runOnIdle {
            androidx.core.view.WindowCompat.getInsetsController(compose.activity.window,
                compose.activity.window.decorView).hide(androidx.core.view.WindowInsetsCompat.Type.ime())
        }
        compose.waitUntil(5_000) {
            compose.runOnIdle {
                val insets = androidx.core.view.ViewCompat.getRootWindowInsets(compose.activity.window.decorView)
                insets != null && insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.ime()).bottom == 0
            }
        }
    }

    @Test fun bug042Address'''),
    ('''            assertTrue("$tag height must be >=48dp", node.boundsInRoot.height / density >= 47.5f)
            assertTrue("$tag width must be >=48dp", node.boundsInRoot.width / density >= 47.5f)''',
     '''            // boundsInRoot is clipped by the scroll viewport; size is the measured layout.
            assertTrue("$tag measured height=${node.size.height / density}dp, visible=${node.boundsInRoot.height / density}dp",
                node.size.height / density >= 47.5f)
            assertTrue("$tag measured width=${node.size.width / density}dp", node.size.width / density >= 47.5f)'''),
])])
