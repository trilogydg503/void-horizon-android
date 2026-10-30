package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.shield.CheckOutcome
import com.voidhorizon.browser.shield.CheckResult
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.util.concurrent.atomic.AtomicReference

/**
 * Slice 7b: Horizon Shield Strict (Fanboy's Annoyance List). The marker page on the list
 * fixture origin (8714) probes `/strict/1-popupally-pro-code.js/` on 8712, a path only
 * Fanboy's list blocks (checked against the shipped engines in update.test.mjs); the server
 * log is the evidence (verify_filter_updates.py, `es=a|b`). Every test restores Balanced, the
 * owner's saved level and the fixture channel.
 */
@RunWith(AndroidJUnit4::class)
class StrictModeTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val updates get() = app.engine().updates
    private val protection get() = app.engine().protection
    private var ownerStrict = false
    private var keepStrict = false
    private val stage: String? = InstrumentationRegistry.getArguments().getString("vhStrictRestartStage")

    @Before
    fun ready() {
        compose.waitUntil(30_000) {
            app.engine().shield is ShieldStatus.Active && protection.connected && updates.lists != null
        }
        if (stage == "verify") return // the restart test checks the level this process started with
        ownerStrict = protection.savedStrict
        assertTrue("fixture channel reset", hook("reset"))
        if (updates.lists!!.strict) assertTrue("start in Balanced", level(false))
    }

    @After
    fun cleanup() {
        compose.runOnIdle { if (app.media().active) app.media().stop() }
        if (keepStrict) return
        if (updates.lists?.strict == true) assertTrue("back to Balanced", level(false))
        protection.saveStrict(ownerStrict)
        assertTrue("fixture channel reset", hook("reset"))
    }

    private fun hook(action: String): Boolean {
        val result = AtomicReference<Boolean?>(null)
        compose.runOnIdle { updates.testHook(action) { result.set(it) } }
        compose.waitUntil(60_000) { result.get() != null }
        return result.get()!!
    }

    private fun level(strict: Boolean): Boolean {
        assertTrue("level change started", compose.runOnIdle { updates.setStrict(strict) })
        compose.waitUntil(60_000) { !updates.switchingLevel }
        return updates.levelResult!!.ok && updates.lists!!.strict == strict
    }

    private fun update(scenario: String): CheckResult {
        assertNotNull("check started for $scenario", compose.runOnIdle { updates.checkFixture(scenario) })
        compose.waitUntil(240_000) { !updates.checking }
        return updates.lastResult!!
    }

    private fun usePrevious(): Boolean {
        assertTrue("revert started", compose.runOnIdle { updates.usePrevious() })
        compose.waitUntil(60_000) { !updates.reverting }
        return updates.revertResult!!.ok
    }

    /** Waits for Shield's state of the selected tab's page; on timeout, reports why (full-run diagnosis). */
    private fun waitForPageState() {
        val tab = app.tab()
        if (runCatching { compose.waitUntil(10_000) { tab.protection.state?.url == tab.url } }.isSuccess) return
        val controller = protection
        fun field(name: String) = com.voidhorizon.browser.shield.ShieldController::class.java.getDeclaredField(name)
            .apply { isAccessible = true }.get(controller) as Map<*, *>
        val states = field("states")
        val bindings = field("bindings")
        val sessions = field("sessions")
        FailureCapture.capture("strict-page-state", compose, compose.activity)
        throw AssertionError("no Shield page state: url=${tab.url} private=${tab.isPrivate} loading=${tab.loading} " +
            "state=${tab.protection.state} connected=${controller.connected} states=${states.size} " +
            "stateIds=${states.keys} bound=${bindings.values} sessionBound=${bindings.containsKey(tab.session)} " +
            "sessionKnown=${sessions.containsKey(tab.session)} samePage=${sessions[tab.session] === tab.protection} " +
            "tabs=${app.tabs().tabs.size}")
    }

    private fun version(title: String) =updates.lists!!.lists.first { it.title == title }.version

    /** Loads the marker page; returns "v=… prev=… ok=… ad=… … strict=…" as the page observed it. */
    private fun markers(run: String, es: Char, v: String = "", ev: Char = 'a'): String {
        compose.runOnIdle { app.tab().submit("http://localhost:8714/marker.html?run=$run&v=$v&ev=$ev&es=$es") }
        compose.waitUntil(30_000) {
            app.tab().title.startsWith("markers $run: ") && !app.tab().title.endsWith(": pending")
        }
        return app.tab().title.removePrefix("markers $run: ")
    }

    @Test
    fun strictFromThePanelBlocksTheAnnoyanceMarkerAndIsSaved() {
        assertTrue(markers("st1balanced", 'a').endsWith("strict=loaded"))
        // The panel shows the site line only once Shield reported this page.
        waitForPageState()
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_level_strict").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.switchingLevel }
        compose.waitUntil(10_000) { runCatching { compose.onNodeWithTag("shield_site_mode").fetchSemanticsNode() }.isSuccess }
        compose.onNodeWithTag("shield_site_mode").assertTextContains("Fanboy", substring = true)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        assertTrue(updates.levelResult!!.ok)
        assertTrue(updates.lists!!.strict)
        assertTrue("saved for the next start", protection.savedStrict)
        assertTrue((app.engine().shield as ShieldStatus.Active).lists.any { it.startsWith("Fanboy's Annoyance List · ") })
        compose.onNodeWithTag("shield_status", useUnmergedTree = true).assertTextContains("Strict", substring = true)
        val strict = markers("st1strict", 'b')
        assertTrue(strict, strict.endsWith("strict=blocked") && strict.contains("ad=blocked") && strict.contains("ok=loaded"))
        // The startup chooser for the Strict level picks the same engine again.
        assertTrue(hook("reload"))
        assertTrue(updates.lists!!.strict)
        assertTrue(markers("st1reload", 'b').endsWith("strict=blocked"))
        assertTrue(level(false))
        assertFalse(protection.savedStrict)
        assertTrue(markers("st1back", 'a').endsWith("strict=loaded"))
    }

    @Test
    fun strictUpdatesFetchFanboyAndKeepTheirOwnStoredLists() {
        assertTrue(level(true))
        val v = "209901010013"
        assertEquals(CheckOutcome.UPDATED, update("ok-$v").outcome)
        assertTrue(updates.lists!!.strict)
        assertEquals(v, version("EasyList"))
        assertEquals(v, version("Fanboy's Annoyance List"))
        assertTrue(markers("st2strict", 'b', v, 'b').startsWith("v=blocked"))
        // Balanced keeps its own (bundled) lists; the Strict download is not used there.
        assertTrue(level(false))
        assertEquals("bundled", updates.lists!!.source)
        assertTrue(updates.lists!!.lists.none { it.title == "Fanboy's Annoyance List" })
        val balanced = markers("st2balanced", 'a', v, 'a')
        assertTrue(balanced, balanced.startsWith("v=loaded") && balanced.endsWith("strict=loaded"))
        // Back in Strict its stored update returns; Use previous lists stays within Strict.
        assertTrue(level(true))
        assertEquals(v, version("EasyList"))
        assertTrue(usePrevious())
        assertTrue(updates.lists!!.strict)
        assertEquals("bundled", updates.lists!!.source)
        val previous = markers("st2previous", 'b', v, 'a')
        assertTrue(previous, previous.startsWith("v=loaded") && previous.endsWith("strict=blocked"))
    }

    @Test
    fun mediaKeepsPlayingThroughLevelChanges() {
        compose.runOnIdle { app.tab().submit("localhost:8711/media-bg.html?run=stmedia") }
        compose.waitUntil(20_000) { app.tab().title == "media stmedia" && !app.tab().loading }
        tapPlay()
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        assertTrue(level(true))
        assertTrue("playing right after Strict", app.media().playing && MediaPlaybackService.running)
        SystemClock.sleep(2_000)
        assertTrue(level(false))
        assertTrue("playing right after Balanced", app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !MediaPlaybackService.running && !app.media().active }
    }

    /**
     * Two separate instrumentation runs (vhStrictRestartStage=prepare, then verify): the saved
     * Strict choice must be the engine of the very first READY in a new process, i.e. before
     * any page can load. Skipped in ordinary suite runs.
     */
    @Test
    fun savedStrictIsActiveBeforeTheFirstPageAfterARestart() {
        if (stage != "prepare" && stage != "verify") return // ordinary runs: nothing to check here
        if (stage == "prepare") {
            assertTrue(level(true))
            assertTrue(protection.savedStrict)
            keepStrict = true
            return
        }
        val active = app.engine().shield as ShieldStatus.Active
        assertTrue(active.ruleset, active.ruleset.contains("Fanboy's Annoyance"))
        assertTrue(updates.lists!!.strict)
        assertFalse(updates.lists!!.modeFallback)
        ownerStrict = false // restore the level the owner had before the prepare stage
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's full-width Play button (as MediaPlaybackTest). */
    private fun tapPlay() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }
}
