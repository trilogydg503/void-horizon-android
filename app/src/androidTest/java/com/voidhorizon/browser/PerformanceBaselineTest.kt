package com.voidhorizon.browser

import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.util.Log
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import org.junit.After
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * Phase 3 measured performance (in-app part; startup and idle CPU: tools/perf/Measure-Performance.ps1).
 * Fixture: shield_fixture_server.py (8711) cold.html and media-bg.html. Only tabs this test opens are
 * closed. Memory is the summed PSS of this app's own processes (main + Gecko children), read with
 * `dumpsys meminfo <pid>`; numbers are logged under [TAG] and written to the test report.
 */
@RunWith(AndroidJUnit4::class)
class PerformanceBaselineTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() {
        compose.runOnIdle {
            app.media().stop()
            owned.toList().forEach { tabs.close(it) }
        }
    }

    private fun shell(command: String): String =
        ParcelFileDescriptor.AutoCloseInputStream(instrumentation.uiAutomation.executeShellCommand(command))
            .use { it.readBytes().toString(Charsets.UTF_8) }

    /** PSS (KB) per own process, keyed by its name suffix ("main", ":tab0", ":gpu", ...). */
    private fun processes(): Map<String, Long> {
        val pkg = instrumentation.targetContext.packageName
        val own = shell("ps -A -o PID,NAME").lineSequence().mapNotNull { line ->
            val parts = line.trim().split(Regex("\\s+"))
            parts.takeIf { it.size >= 2 && (it[1] == pkg || it[1].startsWith("$pkg:")) }
                ?.let { (it[0].toIntOrNull() ?: return@mapNotNull null) to it[1].removePrefix(pkg).ifEmpty { "main" } }
        }.toList()
        val totals = own.mapNotNull { (pid, name) ->
            Regex("""TOTAL PSS:\s+(\d+)""").find(shell("dumpsys meminfo $pid"))?.groupValues?.get(1)?.toLong()?.let { "$name#$pid" to it }
        }.toMap()
        check(totals.isNotEmpty()) { "no meminfo for $pkg" }
        return totals
    }

    /** Summed PSS (KB) and count of this app's processes: exactly "pkg" and "pkg:child". */
    private fun memory(): Pair<Int, Long> = processes().let { it.size to it.values.sum() }

    /**
     * BUG-080: the lowest of six samples 1.5 s apart. A leak stays in all of them; a transient spike
     * (a replacement content process still starting up reads high for a few seconds) does not.
     */
    private fun steadyMemory(): Pair<Int, Long> =
        (1..6).map { sample -> memory().also { if (sample < 6) SystemClock.sleep(1_500) } }.minBy { it.second }

    private fun breakdown(): String = processes().entries.joinToString(",") { "${it.key.substringBefore('#')}=${it.value}" }

    private fun report(key: String, value: String) {
        Log.i(TAG, "$key=$value")
        instrumentation.sendStatus(0, android.os.Bundle().apply { putString("stream", "$TAG $key=$value\n") })
    }

    private fun load(tab: BrowserTab, address: String, run: String, title: String? = null) {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { tab.submit(address) }
        compose.waitUntil(20_000) {
            tab.url.contains("run=$run") && !tab.loading &&
                (if (title != null) tab.title == title else tab.protection.state?.url?.contains("run=$run") == true)
        }
    }

    /** Lets Gecko finish closing sessions and release memory it frees lazily, without forcing anything. */
    private fun settle() {
        compose.waitForIdle()
        SystemClock.sleep(SETTLE_MS)
    }

    @Test fun tabChurnMemoryLevelsOffAcrossRounds() {
        val keep = tabs.selected
        val start = memory()
        report("churn_start", "processes=${start.first} pssKb=${start.second} [${breakdown()}]")
        val afterRound = mutableListOf<Long>()
        repeat(ROUNDS) { round ->
            val opened = (0 until PER_ROUND).map { i ->
                compose.runOnIdle { tabs.newTab()!! }.also { load(it, "localhost:8711/cold.html?run=perf${round}x$i", "perf${round}x$i") }
            }
            val peak = processes()
            compose.runOnIdle { opened.forEach { tabs.close(it); tabs.select(keep) } }
            compose.runOnIdle { assertTrue(opened.none { it.open || it.session.isOpen }) }
            settle()
            val after = steadyMemory()
            afterRound += after.second
            report("churn_round$round", "open${PER_ROUND}Processes=${peak.size} open${PER_ROUND}PssKb=${peak.values.sum()} " +
                "afterCloseProcesses=${after.first} afterClosePssKb=${after.second}")
            if (round == 0 || round == ROUNDS - 1) {
                report("churn_round${round}_peak", peak.entries.joinToString(",") { "${it.key.substringBefore('#')}=${it.value}" })
                report("churn_round${round}_after", breakdown())
            }
        }
        compose.runOnIdle { assertSame(keep, tabs.selected) }
        // Round 0 warms caches and the content process; later rounds must level off. A coarse guard:
        // a leaked loaded GeckoSession per tab would add well over this across the remaining rounds.
        val growthKb = afterRound.last() - afterRound.first()
        report("churn_growth", "kb=$growthKb over ${ROUNDS - 1} rounds of $PER_ROUND tabs")
        assertTrue("PSS grew $growthKb KB after warm-up", growthKb < MAX_GROWTH_KB)
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's emerald button, once the compositor has painted it. */
    private fun tapTop() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        compose.waitUntil(timeoutMillis = 10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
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
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    private fun assertStillPlaying(step: String, session: Any) {
        compose.waitForIdle()
        SystemClock.sleep(500)
        compose.runOnIdle {
            assertTrue("media stopped after $step", app.media().playing && MediaPlaybackService.running)
            assertSame("engine session replaced after $step", session, tabs.selected.session)
        }
    }

    @Test fun mediaKeepsPlayingWhileEveryChromeToolIsUsed() {
        val player = compose.runOnIdle { tabs.newTab()!!.also { owned += it } }
        load(player, "localhost:8711/media-bg.html?run=perfmedia", "perfmedia", title = "media perfmedia")
        tapTop()
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        val session = compose.runOnIdle { player.session }

        compose.onNodeWithTag("address_bar").performClick() // keyboard opens; Find takes focus next
        assertStillPlaying("address bar focus", session)

        compose.openTool("find_open")
        compose.onNodeWithTag("find_field").performTextInput("media")
        compose.onNodeWithTag("find_close").performClick()
        assertStillPlaying("find in page", session)

        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_panel_close").performClick()
        assertStillPlaying("Shield panel", session)

        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_close").performClick()
        assertStillPlaying("Downloads panel", session)

        compose.onNodeWithTag("tabs_open").performClick()
        val index = compose.runOnIdle { tabs.tabs.indexOf(player) }
        compose.onNodeWithTag("tab_row_$index").performClick()
        assertStillPlaying("tab switcher reselect", session)

        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running }
    }

    companion object {
        private const val TAG = "VHPerf"
        private const val ROUNDS = 4
        private const val PER_ROUND = 5
        private const val SETTLE_MS = 5_000L
        private const val MAX_GROWTH_KB = 48L * 1024
    }
}
