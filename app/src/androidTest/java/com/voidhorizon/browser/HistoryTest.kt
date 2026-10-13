package com.voidhorizon.browser

import android.os.SystemClock
import androidx.compose.ui.test.ComposeTimeoutException
import androidx.compose.ui.test.assert
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextReplacement
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.profile.HistoryStore
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * History in the real app (owner's profile; fixture entries are removed afterwards).
 * Fixture: shield_fixture_server.py `/history/` pages (8711/8712).
 * Clearing all history is tested on a throwaway store in HistoryClearTest, never here.
 */
@RunWith(AndroidJUnit4::class)
class HistoryTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val run = "h${SystemClock.uptimeMillis() % 1_000_000}"
    private val started = System.currentTimeMillis()

    @After
    fun cleanUp() {
        compose.runOnIdle { app.downloads().decline() }
        FixtureHistoryCleanup.removeTestVisits(started)
    }

    private fun history(): HistoryStore = compose.runOnIdle { app.history() }
    private fun keyboardVisible(): Boolean = compose.runOnIdle {
        ViewCompat.getRootWindowInsets(compose.activity.window.decorView)?.isVisible(WindowInsetsCompat.Type.ime()) == true
    }
    private fun entry(path: String) = compose.runOnIdle { app.history().find("http://localhost:8711$path") }

    private fun open(path: String, title: String) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711$path") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title == title && !app.tab().loading }
    }

    @Test
    fun committedVisitsAreRecordedButNotRedirectHopsFramesErrorsOrDownloads() {
        open("/history/page.html?run=$run", "history $run")
        compose.waitUntil(timeoutMillis = 5_000) { entry("/history/page.html?run=$run")?.title == "history $run" }

        // Allowed 302: the landing page is the visit; the hop itself is not.
        open("/history/hop?run=$run", "history landed $run")
        compose.waitUntil(timeoutMillis = 5_000) { entry("/history/landed.html?run=$run")?.title == "history landed $run" }
        assertNull(entry("/history/hop?run=$run"))

        // A page's iframe is not a visit.
        open("/history/framed.html?run=$run", "history framed $run")
        compose.waitUntil(timeoutMillis = 5_000) { entry("/history/framed.html?run=$run") != null }
        SystemClock.sleep(1_000)
        assertNull(entry("/history/inner.html?run=$run"))

        // Hostile title: one line, no bidi override, bounded.
        compose.runOnIdle { app.tab().submit("localhost:8711/history/hostile.html?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) {
            entry("/history/hostile.html?run=$run")?.title?.startsWith("history hostile $run") == true
        }
        val hostile = entry("/history/hostile.html?run=$run")!!.title
        assertFalse(hostile.contains('‮') || hostile.contains('\n') || hostile.contains('\t'))
        assertTrue(hostile.length <= 300)

        // A refused connection (BUG-015 notice) is not a visit.
        compose.runOnIdle { app.tab().submit("http://localhost:8719/?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().notice is TabNotice.LoadFailed }
        assertTrue(history().entries.none { it.url.contains(":8719") })

        // A download is not a visit.
        compose.runOnIdle { app.tab().submit("localhost:8711/download/tool.apk?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) { app.downloads().pending != null }
        SystemClock.sleep(1_000)
        assertTrue(history().entries.none { it.url.contains("/download/") })

        // Written to disk: a second store reading the same profile file sees the entries.
        history().awaitWrites()
        val reread = HistoryStore(File(compose.activity.filesDir, "profile"))
        assertNotNull(reread.find("http://localhost:8711/history/landed.html?run=$run"))
        assertNull(reread.find("http://localhost:8711/history/hop?run=$run"))
    }

    @Test
    fun sameDocumentUrlChangeIsRecorded() {
        open("/history/spa.html?run=$run", "history spa $run")
        compose.waitUntil(timeoutMillis = 10_000) { app.tab().url.endsWith("/history/spa-next.html?run=$run") }
        compose.waitUntil(timeoutMillis = 5_000) { entry("/history/spa-next.html?run=$run")?.title == "history spa-next $run" }
        assertNotNull(entry("/history/spa.html?run=$run"))
    }

    @Test
    fun panelSearchesOpensAndDeletesOnlyTheChosenEntry() {
        listOf("a", "b", "c").forEach { open("/history/page.html?run=$run$it", "history $run$it") }
        compose.waitUntil(timeoutMillis = 5_000) { entry("/history/page.html?run=${run}c")?.title == "history ${run}c" }
        val tabsBefore = compose.runOnIdle { app.tabs().tabs.size }

        compose.onNodeWithTag("history_open").performClick()
        compose.onNodeWithTag("history_filter").performTextReplacement("history/page.html?run=$run")
        compose.waitForIdle()
        listOf(0, 1, 2).forEach { assertEquals(1, compose.onAllNodesWithTag("history_row_$it").fetchSemanticsNodes().size) }
        assertTrue(compose.onAllNodesWithTag("history_row_3").fetchSemanticsNodes().isEmpty())

        // Newest first: c, b, a. Delete b only.
        compose.onNodeWithTag("history_delete_1").performClick()
        compose.waitForIdle()
        assertNull(entry("/history/page.html?run=${run}b"))
        assertNotNull(entry("/history/page.html?run=${run}a"))
        assertNotNull(entry("/history/page.html?run=${run}c"))

        // Clear asks first; Cancel keeps everything.
        val count = history().entries.size
        compose.onNodeWithTag("history_clear").performClick()
        compose.onNodeWithTag("history_clear_cancel").performClick()
        compose.waitForIdle()
        assertEquals(count, history().entries.size)
        // BUG-027: after Clear the keyboard stays down, so nothing moves under the next tap.
        compose.waitUntil(timeoutMillis = 5_000) { !keyboardVisible() }
        SystemClock.sleep(600) // longer than the keyboard's slide-in
        assertFalse("keyboard came back after Clear", keyboardVisible())

        // Open "a" (now row 1) in the current tab. BUG-027: the row must be "a", and the tap
        // must reach the tab (submit shows the address at once); otherwise capture evidence.
        compose.onNodeWithTag("history_row_1").assert(hasText("history ${run}a", substring = true))
        compose.onNodeWithTag("history_row_1").performClick()
        try {
            compose.waitUntil(timeoutMillis = 5_000) { app.tab().url.contains("run=${run}a") }
        } catch (e: ComposeTimeoutException) {
            FailureCapture.capture("history-row-tap", compose, compose.activity)
            throw AssertionError("BUG-027: the history row tap did not open the entry", e)
        }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title == "history ${run}a" && !app.tab().loading }
        assertEquals(tabsBefore, compose.runOnIdle { app.tabs().tabs.size })

        // Open in a new tab, then close that tab again.
        compose.onNodeWithTag("history_open").performClick()
        compose.onNodeWithTag("history_filter").performTextReplacement("history/page.html?run=${run}c")
        compose.waitForIdle()
        compose.onNodeWithTag("history_new_0").performClick()
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title == "history ${run}c" && !app.tab().loading }
        assertEquals(tabsBefore + 1, compose.runOnIdle { app.tabs().tabs.size })
        compose.runOnIdle { app.tabs().close(app.tab()) }
    }
}
