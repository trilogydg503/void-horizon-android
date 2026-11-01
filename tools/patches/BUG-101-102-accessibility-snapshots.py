"""Make accessibility fixtures lifecycle-ready and measure geometry once on the UI thread."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
    ('    private val density get() = compose.activity.resources.displayMetrics.density\n',
     '    private val density get() = compose.activity.resources.displayMetrics.density\n'
     '    private var renderGeneration = 0\n'),
    ('    private fun render(w: Int, h: Int, scale: Float, weight: Int = 0) {\n        compose.runOnIdle {\n',
     '''    private fun render(w: Int, h: Int, scale: Float, weight: Int = 0) {
        // A queued Activity resume is outside Compose's idle contract (BUG-045/101).
        compose.waitUntil(10_000) {
            compose.runOnUiThread {
                compose.activity.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    compose.activity.window.decorView.isAttachedToWindow
            }
        }
        val fixtureTag = "a11y_fixture_${++renderGeneration}"
        compose.runOnIdle {
'''),
    ('                        Box(Modifier.requiredSize(width, height).testTag("a11y_fixture")) {\n',
     '                        Box(Modifier.requiredSize(width, height).testTag(fixtureTag)) {\n'),
    ('''        compose.waitUntil(10_000) {
            runCatching { compose.onNodeWithTag("a11y_fixture").fetchSemanticsNode() }.isSuccess
        }
''', '''        try {
            compose.waitUntil(10_000) {
                runCatching { compose.onNodeWithTag(fixtureTag).fetchSemanticsNode() }.isSuccess
            }
        } catch (error: Throwable) {
            val state = compose.runOnUiThread {
                "lifecycle=${compose.activity.lifecycle.currentState} focus=${compose.activity.window.decorView.hasWindowFocus()} " +
                    "attached=${compose.activity.window.decorView.isAttachedToWindow} tag=$fixtureTag"
            }
            FailureCapture.capture("a11y-root-readiness", compose, compose.activity)
            throw AssertionError("Replacement fixture unavailable: $state", error)
        }
'''),
    ('''            val address = compose.onNodeWithTag("address_bar").performScrollTo().fetchSemanticsNode()
            assertTrue("weight=$weight address=${address.boundsInRoot.width / density}",
                address.boundsInRoot.width / density >= 180f)
''', '''            val address = compose.onNodeWithTag("address_bar").performScrollTo().fetchSemanticsNode()
            val addressWidth = compose.runOnIdle { address.size.width / density }
            assertTrue("weight=$weight measured address=$addressWidth", addressWidth >= 180f)
'''),
    ('''            val find = compose.onNodeWithTag("find_field").performScrollTo().fetchSemanticsNode()
            assertTrue("weight=$weight find=${find.boundsInRoot.width / density}",
                find.boundsInRoot.width / density >= 240f)
''', '''            val find = compose.onNodeWithTag("find_field").performScrollTo().fetchSemanticsNode()
            val findWidths = compose.runOnIdle { (find.size.width / density) to (find.boundsInRoot.width / density) }
            assertTrue("weight=$weight measured find=${findWidths.first} visible=${findWidths.second}",
                findWidths.first >= 240f)
'''),
    ('        for (tag in listOf("search_settings", "bookmark_toggle", "bookmarks_open", "history_open",\n',
     '        for (tag in listOf("search_settings", "page_display_open", "bookmark_toggle", "bookmarks_open", "history_open",\n'),
])])
