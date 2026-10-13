package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * Phase 1 tabs. Fixtures: shield_fixture_server.py (8711/8712) — cold.html,
 * newtab.html, media-bg.html. Server evidence: tools/fixtures/verify_tabs.py.
 * Every test leaves exactly one tab behind.
 */
@RunWith(AndroidJUnit4::class)
class TabsTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()

    @After
    fun keepOneTab() {
        compose.runOnIdle {
            app.media().stop()
            tabs.tabs.drop(1).toList().forEach { tabs.close(it) }
            tabs.select(tabs.tabs.first())
        }
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch near the top of the page: the fixtures' big buttons sit there (user gesture). */
    private fun tapTop() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        // Title/load callbacks do not establish that the compositor has painted the button.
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
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    /**
     * Loads [address] in [tab]. The typed URL shows at once and loading starts a moment later, so a
     * page that will be tapped must be awaited by its own [title] (the fixtures put the run in it);
     * otherwise the previous page's state can satisfy the wait.
     */
    private fun loadIn(tab: BrowserTab, address: String, run: String, title: String? = null) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { tab.submit(address) }
        compose.waitUntil(timeoutMillis = 20_000) {
            tab.url.contains("run=$run") && !tab.loading &&
                (if (title != null) tab.title == title else tab.protection.state?.url?.contains("run=$run") == true)
        }
    }

    @Test
    fun newTabStartsBlankAndSwitchingKeepsTheOtherPage() {
        val first = tabs.selected
        loadIn(first, "localhost:8711/cold.html?run=tabfirst", "tabfirst")

        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_new").performClick()
        compose.waitForIdle()
        assertEquals(2, tabs.tabs.size)
        val second = tabs.selected
        assertTrue(second !== first && !second.started)
        compose.onNodeWithTag("app_name").assertIsDisplayed() // New Tab panel: nothing loaded
        loadIn(second, "localhost:8711/cold.html?run=tabsecond", "tabsecond")

        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tab_row_0").performClick()
        compose.waitForIdle()
        assertSame(first, tabs.selected)
        assertTrue(first.url.contains("run=tabfirst"))
        assertFalse(first.loading) // switching back does not reload (server audit: one document request)

        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tab_close_1").performClick()
        compose.waitForIdle()
        assertEquals(1, tabs.tabs.size)
        assertFalse(second.open)
    }

    @Test
    fun pageOpenedWindowsBecomeTabsAndBackReturnsToTheOpener() {
        val opener = tabs.selected
        loadIn(opener, "localhost:8711/newtab.html?run=tabpop", "tabpop", title = "newtab tabpop")
        tapTop() // window.open from a user gesture
        compose.waitUntil(timeoutMillis = 15_000) { tabs.tabs.size == 2 && tabs.selected !== opener }
        val child = tabs.selected
        assertSame(opener, child.opener)
        compose.waitUntil(timeoutMillis = 20_000) { child.url.contains("run=tabpopw") && !child.loading }

        compose.runOnIdle { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.waitUntil(timeoutMillis = 10_000) { tabs.tabs.size == 1 }
        assertSame(opener, tabs.selected)
        assertFalse(child.open)
        assertTrue(opener.url.contains("run=tabpop"))
    }

    @Test
    fun switchingTabsKeepsMediaAndClosingItsTabStopsIt() {
        val player = tabs.selected
        loadIn(player, "localhost:8711/media-bg.html?run=tabmedia", "tabmedia", title = "media tabmedia")
        tapTop()
        compose.waitUntil(timeoutMillis = 20_000) { app.media().playing && MediaPlaybackService.running }

        compose.runOnIdle { tabs.newTab() }
        SystemClock.sleep(3_000)
        assertTrue("switching tabs must not stop media", app.media().playing)

        compose.runOnIdle { tabs.close(player) }
        compose.waitUntil(timeoutMillis = 10_000) { !app.media().active && !MediaPlaybackService.running }
        assertFalse(player.open)
    }

    @Test
    fun tabChurnClosesEverySession() {
        val keep = tabs.selected
        val closed = mutableListOf<BrowserTab>()
        repeat(20) { i ->
            val tab = compose.runOnIdle { tabs.newTab()!! }
            loadIn(tab, "localhost:8711/cold.html?run=tabchurn$i", "tabchurn$i")
            compose.runOnIdle { tabs.close(tab) }
            closed += tab
        }
        compose.runOnIdle {
            assertEquals(1, tabs.tabs.size)
            assertSame(keep, tabs.selected)
            assertTrue(closed.none { it.open || it.session.isOpen })
        }
    }
}
