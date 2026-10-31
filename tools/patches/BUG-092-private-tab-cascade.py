"""BUG-092 (part 1): a test that fails before closing its private tab must not leave it
selected for every later class in the run (one shared test process)."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/DownloadManagerTest.kt", [
        ('''    private val syntheticIds = mutableSetOf<String>()
''', '''    private val syntheticIds = mutableSetOf<String>()
    // BUG-092: closed in after() even when the test fails before closing them itself.
    private val privateTabs = mutableListOf<com.voidhorizon.browser.browser.BrowserTab>()
'''),
        ('''        compose.onNodeWithTag("downloads_close").let { runCatching { it.performClick() } }
        compose.runOnIdle {
''', '''        compose.onNodeWithTag("downloads_close").let { runCatching { it.performClick() } }
        compose.runOnIdle {
            privateTabs.forEach { app.tabs().close(it) }
'''),
        ('''        compose.runOnIdle { if (privateMode) app.tabs().newTab(privateMode = true) }
''', '''        compose.runOnIdle { if (privateMode) app.tabs().newTab(privateMode = true)?.let { privateTabs += it } }
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FramePageStopProbeTest.kt", [
        ('''                val private = main { app.tabs().newTab(privateMode = true)!! }
                load(private, "bug035p$nonce${i}a", "private-first")
                val normal = main { app.tabs().close(private); app.tabs().newTab()!! }
''', '''                val private = main { app.tabs().newTab(privateMode = true)!! }
                val normal = try {
                    load(private, "bug035p$nonce${i}a", "private-first")
                    main { app.tabs().close(private); app.tabs().newTab()!! }
                } finally { main { app.tabs().close(private) } } // BUG-092: never left open on failure
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
        ('''import android.net.Uri
''', '''import android.net.Uri
import android.util.Log
'''),
        ('''    override fun testRunFinished(result: Result?) {
''', '''    // BUG-092: all classes share one process. A private tab a failed test left open would stay
    // selected for every later class, so each test ends with none.
    override fun testFinished(description: Description?) {
        closeLeftoverPrivateTabs(description?.displayName)
    }

    override fun testRunFinished(result: Result?) {
'''),
        ('''        fun removeTestVisits(since: Long) {
''', '''        /** Uses only an existing tab manager: never starts the engine for a no-Activity test. */
        fun closeLeftoverPrivateTabs(test: String?) {
            val instrumentation = InstrumentationRegistry.getInstrumentation()
            val app = instrumentation.targetContext.applicationContext as VoidHorizonApp
            instrumentation.runOnMainSync {
                val manager = app.tabsOrNull() ?: return@runOnMainSync
                val left = manager.tabs.filter { it.isPrivate }
                left.forEach { manager.close(it) }
                if (left.isNotEmpty()) Log.w("VHTest", "$test left ${left.size} private tab(s) open; closed")
            }
        }

        fun removeTestVisits(since: Long) {
'''),
    ]),
])
