package com.voidhorizon.browser

import android.content.Context
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertAny
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.shield.CheckOutcome
import com.voidhorizon.browser.shield.CheckResult
import com.voidhorizon.browser.shield.FilterUpdater
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.util.concurrent.atomic.AtomicReference

/**
 * In-app filter list updates against the debug-only list fixture origin
 * (tools/fixtures/list_update_server.py, port 8714) plus shield_fixture_server.py
 * (8711/8712, whose log proves which marker images never arrived; audit with
 * tools/fixtures/verify_filter_updates.py). The fixture lists are the bundled
 * EasyList/EasyPrivacy with a new version and one marker rule, so protection stays
 * complete even if a run is killed. Every test resets the fixture channel before and
 * after; the owner's own (live) update and setting are never touched.
 */
@RunWith(AndroidJUnit4::class)
class FilterUpdateTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val updates get() = app.engine().updates

    private fun ok(v: String, prev: String = "loaded", plain: String = "unset") =
        "v=$v prev=$prev ok=loaded ad=blocked trusted=unset plain=$plain"

    @Before
    fun ready() {
        compose.waitUntil(30_000) {
            app.engine().shield is ShieldStatus.Active && app.engine().protection.connected && updates.lists != null
        }
        assertTrue("fixture channel reset", hook("reset"))
        assertTrue(updates.lists!!.channel != FilterUpdater.FIXTURE)
    }

    @After
    fun cleanup() {
        FilterUpdater.channelForTesting = null
        FilterUpdater.scenarioForTesting = null
        compose.runOnIdle { if (app.media().active) app.media().stop() }
        assertTrue("fixture channel reset", hook("reset"))
    }

    private fun hook(action: String, slot: String? = null): Boolean {
        val result = AtomicReference<Boolean?>(null)
        compose.runOnIdle { updates.testHook(action, slot) { result.set(it) } }
        compose.waitUntil(60_000) { result.get() != null }
        return result.get()!!
    }

    private fun update(scenario: String, timeoutMs: Int? = null): CheckResult {
        val request = compose.runOnIdle { updates.checkFixture(scenario, timeoutMs) }
        assertNotNull("check started for $scenario", request)
        compose.waitUntil(240_000) { !updates.checking }
        return updates.lastResult!!
    }

    private fun easyList() = updates.lists!!.lists.first { it.title == "EasyList" }.version

    /** "Use previous lists" through FilterUpdater; true when Shield reports it switched. */
    private fun usePrevious(): Boolean {
        assertTrue("revert started", compose.runOnIdle { updates.usePrevious() })
        compose.waitUntil(60_000) { !updates.reverting }
        return updates.revertResult!!.ok
    }

    /** Loads the marker page; returns what it observed (see list_update_server.py). */
    private fun markers(run: String, v: String, prev: String = "", ev: Char, ep: Char = 'a'): String {
        compose.runOnIdle {
            app.tab().submit("http://localhost:8714/marker.html?run=$run&v=$v&prev=$prev&ev=$ev&ep=$ep")
        }
        compose.waitUntil(30_000) {
            app.tab().title.startsWith("markers $run: ") && !app.tab().title.endsWith(": pending")
        }
        return app.tab().title.removePrefix("markers $run: ")
    }

    @Test
    fun validUpdateIsCheckedActivatedAndKeptAcrossReload() {
        val v = "209901010001"
        assertEquals(ok(v = "loaded"), markers("fu1before", v, ev = 'a'))
        assertEquals(CheckOutcome.UPDATED, update("ok-$v").outcome)
        assertEquals(FilterUpdater.FIXTURE, updates.lists!!.channel)
        assertEquals("updated", updates.lists!!.source)
        assertEquals(v, easyList())
        assertTrue((app.engine().shield as ShieldStatus.Active).lists.contains("EasyList · $v"))
        assertEquals(ok(v = "blocked"), markers("fu1after", v, ev = 'b'))
        // Same version: nothing to parse, nothing replaced.
        assertEquals(CheckOutcome.CURRENT, update("ok-$v").outcome)
        // Older than what is active: refused.
        update("ok-209801010000").let {
            assertEquals(CheckOutcome.FAILED, it.outcome)
            assertEquals("older", it.reason)
        }
        assertEquals(v, easyList())
        // The startup path picks the stored update again.
        assertTrue(hook("reload"))
        assertEquals(v, easyList())
        assertNull(updates.lists!!.fallback)
        assertEquals(ok(v = "blocked"), markers("fu1reload", v, ev = 'b'))
    }

    @Test
    fun invalidDownloadsNeverReplaceWorkingLists() {
        val v = "209901010002"
        assertEquals(CheckOutcome.UPDATED, update("ok-$v").outcome)
        val cases = listOf(
            "big" to "too-large", "badheader" to "bad-header", "wrongtitle" to "wrong-title",
            "notutf8" to "not-utf8", "http500" to "http-500", "redirect" to "network",
            "truncated-209901010003" to "too-few-rules", "nocanary-209901010003" to "canary",
        )
        for ((scenario, reason) in cases) {
            val result = update(scenario)
            assertEquals(scenario, CheckOutcome.FAILED, result.outcome)
            assertEquals(scenario, reason, result.reason)
            assertEquals(scenario, v, easyList())
        }
        update("slow", timeoutMs = 3_000).let {
            assertEquals(CheckOutcome.FAILED, it.outcome)
            assertEquals("timeout", it.reason)
        }
        assertEquals(v, easyList())
        assertEquals(ok(v = "blocked"), markers("fu2after", v, prev = "209901010003", ev = 'b', ep = 'a'))
    }

    @Test
    fun damagedSavedUpdateFallsBackToPreviousThenBundled() {
        val a = "209901010004"
        val b = "209901010005"
        assertEquals(CheckOutcome.UPDATED, update("ok-$a").outcome)
        assertEquals(CheckOutcome.UPDATED, update("ok-$b").outcome)
        assertTrue(hook("corrupt", "current"))
        assertTrue(hook("reload"))
        assertEquals(a, easyList())
        assertEquals("previous", updates.lists!!.fallback)
        assertEquals(ok(v = "loaded", prev = "blocked"), markers("fu3prev", b, prev = a, ev = 'a', ep = 'b'))
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_lists_fallback").performScrollTo()
            .assertTextContains("previous update", substring = true)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()

        assertTrue(hook("corrupt", "previous"))
        assertTrue(hook("reload"))
        assertEquals("bundled", updates.lists!!.source)
        assertEquals("bundled", updates.lists!!.fallback)
        // Bundled rules still block (fixture ad), and neither marker rule is active.
        assertEquals(ok(v = "loaded"), markers("fu3bundled", b, prev = a, ev = 'a', ep = 'a'))
    }

    @Test
    fun trustedScriptletsFromDownloadsAreRemoved() {
        val v = "209901010006"
        assertEquals(CheckOutcome.UPDATED, update("trusted-$v").outcome)
        // The ordinary downloaded scriptlet runs; the trusted one was stripped.
        assertEquals(ok(v = "blocked", plain = "set"), markers("fu4", v, ev = 'b'))
    }

    @Test
    fun mediaKeepsPlayingThroughAListUpdate() {
        compose.runOnIdle { app.tab().submit("localhost:8711/media-bg.html?run=fumedia") }
        compose.waitUntil(20_000) { app.tab().title == "media fumedia" && !app.tab().loading }
        tapPlay()
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        assertEquals(CheckOutcome.UPDATED, update("ok-209901010007").outcome)
        assertTrue("playing right after the swap", app.media().playing && MediaPlaybackService.running)
        SystemClock.sleep(3_000)
        assertTrue("still playing 3 s later", app.media().playing && MediaPlaybackService.running)
        // Slice 7a: "Use previous lists" swaps engines the same way; the tone keeps playing.
        assertTrue("use previous lists", usePrevious())
        assertTrue("playing right after Use previous lists", app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !MediaPlaybackService.running && !app.media().active }
    }

    @Test
    fun panelShowsSourceChecksOnDemandAndKeepsTheOwnersSetting() {
        val v = "209901010008"
        markers("fupanel", v, ev = 'a')
        FilterUpdater.channelForTesting = FilterUpdater.FIXTURE
        FilterUpdater.scenarioForTesting = "ok-$v"
        val prefs = compose.activity.getSharedPreferences("shield-updates-v1", Context.MODE_PRIVATE)
        val automatic = updates.automatic
        val before = updates.lastResult?.at
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_lists_source").performScrollTo()
        compose.onNodeWithTag("shield_lists_check").performScrollTo().performClick()
        compose.waitUntil(240_000) { !updates.checking && updates.lastResult?.at != before }
        assertEquals(CheckOutcome.UPDATED, updates.lastResult!!.outcome)
        compose.onNodeWithTag("shield_lists_source").performScrollTo()
            .assertTextContains("local test server", substring = true)
        compose.onNodeWithTag("shield_lists_result").assertTextContains("newer lists installed", substring = true)
        compose.onAllNodesWithTag("shield_list_version").assertAny(hasText("EasyList · $v"))
        try {
            compose.onNodeWithTag("shield_lists_automatic").performScrollTo().performClick()
            compose.waitForIdle()
            assertEquals(!automatic, prefs.getBoolean("automatic", true))
        } finally {
            compose.onNodeWithTag("shield_lists_automatic").performScrollTo().performClick()
            compose.waitForIdle()
        }
        assertEquals(automatic, prefs.getBoolean("automatic", true))
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
    }

    @Test
    fun usePreviousListsSwapsBetweenTwoDownloadsAndSurvivesRestart() {
        val a = "209901010009"
        val b = "209901010010"
        assertEquals(CheckOutcome.UPDATED, update("ok-$a").outcome)
        assertEquals("bundled", updates.lists!!.previous!!.source)
        assertEquals(CheckOutcome.UPDATED, update("ok-$b").outcome)
        assertEquals("updated", updates.lists!!.previous!!.source)
        assertEquals(a, updates.lists!!.previous!!.lists.first { it.title == "EasyList" }.version)
        assertTrue(usePrevious())
        assertEquals(a, easyList())
        assertTrue((app.engine().shield as ShieldStatus.Active).lists.contains("EasyList · $a"))
        assertEquals(ok(v = "loaded", prev = "blocked"), markers("fu7prev", b, prev = a, ev = 'a', ep = 'b'))
        // The startup path keeps the choice, then a second use returns to the newer lists.
        assertTrue(hook("reload"))
        assertEquals(a, easyList())
        assertNull(updates.lists!!.fallback)
        assertTrue(usePrevious())
        assertEquals(b, easyList())
        assertEquals(ok(v = "blocked", prev = "loaded"), markers("fu7back", b, prev = a, ev = 'b', ep = 'a'))
    }

    @Test
    fun usePreviousAfterOneDownloadKeepsTheBundledListsUntilTheNextUpdate() {
        val v = "209901010011"
        assertEquals(CheckOutcome.UPDATED, update("ok-$v").outcome)
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_lists_previous_note").performScrollTo()
            .assertTextContains("bundled with this app", substring = true)
        compose.onNodeWithTag("shield_lists_previous").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.reverting }
        compose.onNodeWithTag("shield_lists_previous_result").performScrollTo()
            .assertTextContains("Previous lists restored", substring = true)
        compose.onNodeWithTag("shield_lists_source").performScrollTo().assertTextContains("Bundled", substring = true)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        assertEquals("bundled", updates.lists!!.source)
        assertNull(updates.lists!!.fallback)
        assertEquals("updated", updates.lists!!.previous!!.source)
        assertEquals(ok(v = "loaded"), markers("fu7bundled", v, ev = 'a'))
        assertTrue(hook("reload"))
        assertEquals("bundled", updates.lists!!.source)
        assertEquals(ok(v = "loaded"), markers("fu7bundledreload", v, ev = 'a'))
        // A new download replaces the choice; its own previous is the bundled set.
        val w = "209901010012"
        assertEquals(CheckOutcome.UPDATED, update("ok-$w").outcome)
        assertEquals(w, easyList())
        assertEquals("bundled", updates.lists!!.previous!!.source)
        assertEquals(ok(v = "blocked"), markers("fu7next", w, ev = 'b'))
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
