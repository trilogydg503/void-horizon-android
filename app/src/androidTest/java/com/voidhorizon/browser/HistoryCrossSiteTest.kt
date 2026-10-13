package com.voidhorizon.browser

import android.os.SystemClock
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * BUG-024: every committed top-level page is recorded, also when a navigation moves
 * between sites (GeckoView may switch content processes; its onVisited report was
 * missing for some of these). Fixture: localhost:8711 and 127.0.0.1:8712 (two sites).
 */
@RunWith(AndroidJUnit4::class)
class HistoryCrossSiteTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val run = "x${SystemClock.uptimeMillis() % 1_000_000}"
    private val started = System.currentTimeMillis()

    @After
    fun cleanUp() {
        FixtureHistoryCleanup.removeTestVisits(started)
    }

    @Test
    fun bug024EveryCommittedPageIsRecordedAcrossSites() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val pages = (1..3).flatMap { i ->
            listOf(
                "http://localhost:8711/history/page.html?run=$run$i",
                "http://127.0.0.1:8712/ok/history-$run$i.html",
            )
        }
        val missing = mutableListOf<String>()
        for (page in pages) {
            compose.runOnIdle { app.tab().submit(page) }
            compose.waitUntil(timeoutMillis = 20_000) { app.tab().url == page && !app.tab().loading }
            val deadline = SystemClock.uptimeMillis() + 3_000
            while (compose.runOnIdle { app.history().find(page) } == null && SystemClock.uptimeMillis() < deadline) {
                SystemClock.sleep(100)
            }
            if (compose.runOnIdle { app.history().find(page) } == null) missing += page.substringBefore('?')
        }
        assertTrue("not recorded: $missing", missing.isEmpty())
    }
}
