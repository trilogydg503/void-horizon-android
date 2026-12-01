package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.shield.CheckOutcome
import com.voidhorizon.browser.shield.ListSelection
import com.voidhorizon.browser.shield.ShieldController
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoView
import org.mozilla.geckoview.WebExtensionController.EnableSource
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicReference

/** Fixed synthetic probes only; owner's selection and level are restored after every case. */
@RunWith(AndroidJUnit4::class)
class ListSelectionTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val updates get() = app.engine().updates
    private val protection get() = app.engine().protection
    private var ownerSelection = ListSelection()
    private var ownerStrict = false

    @Before fun ready() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && protection.connected && updates.lists != null }
        ownerSelection = protection.savedSelection
        ownerStrict = protection.savedStrict
        assertTrue(hook("reset"))
        select(ListSelection())
        level(false)
    }

    @After fun cleanup() {
        compose.runOnIdle { if (app.media().active) app.media().stop() }
        // Remove this test's fixture records before restoring the owner's normal preferences.
        assertTrue(hook("reset"))
        select(ownerSelection)
        level(ownerStrict)
        protection.saveConfiguration(ownerStrict, ownerSelection)
    }

    private fun hook(action: String): Boolean {
        val done = AtomicReference<Boolean?>(null)
        compose.runOnIdle { updates.testHook(action) { done.set(it) } }
        compose.waitUntil(60_000) { done.get() != null }
        return done.get()!!
    }

    private fun select(value: ListSelection) {
        assertTrue(compose.runOnIdle { updates.setSelection(value) })
        compose.waitUntil(60_000) { !updates.switchingLevel }
        assertTrue(updates.levelResult.toString(), updates.levelResult!!.ok)
        assertEquals(value, updates.lists!!.selection)
        assertEquals(value, protection.savedSelection)
    }

    private fun level(strict: Boolean) {
        assertTrue(compose.runOnIdle { updates.setStrict(strict) })
        compose.waitUntil(60_000) { !updates.switchingLevel }
        assertTrue(updates.levelResult.toString(), updates.levelResult!!.ok)
        assertEquals(strict, updates.lists!!.strict)
    }

    private fun page(run: String, el: Boolean, ep: Boolean, fb: Boolean) {
        fun bit(v: Boolean) = if (v) 1 else 0
        val url = "http://localhost:8714/selection.html?run=$run&el=${bit(el)}&ep=${bit(ep)}&fb=${bit(fb)}"
        compose.runOnIdle { app.tab().submit(url) }
        compose.waitUntil(30_000) { app.tab().title.startsWith("selection $run: ") }
        fun state(v: Boolean) = if (v) "blocked" else "loaded"
        assertEquals("selection $run: el=${state(el)} ep=${state(ep)} fb=${state(fb)} ok=loaded", app.tab().title)
    }

    @Test fun panelKeepsOneCoreListAndMakesStrictUnavailableWhenFanboyIsOff() {
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_list_easylist").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.switchingLevel }
        assertFalse(updates.lists!!.selection.easylist)
        compose.onNodeWithTag("shield_list_easyprivacy").assertIsNotEnabled()
        assertFalse(compose.runOnIdle { updates.setSelection(ListSelection(false, false, true)) })
        compose.onNodeWithTag("shield_level_strict").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.switchingLevel }
        assertTrue(updates.lists!!.strict)
        compose.onNodeWithTag("shield_list_fanboy").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.switchingLevel }
        assertFalse(updates.lists!!.strict)
        assertFalse(protection.savedStrict)
        compose.onNodeWithTag("shield_level_strict").performScrollTo().assertIsNotEnabled()
        compose.onNodeWithTag("shield_list_easylist").performScrollTo()
        FailureCapture.capture("list-selection-panel", compose, compose.activity)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
    }

    @Test fun disabledListsAreNotUsedEvenInPrivateTabsAndSavedChoiceSurvivesShieldRestart() {
        page("sel-all", true, true, false)
        select(ListSelection(easylist = false))
        page("sel-noads", false, true, false)
        select(ListSelection(easyprivacy = false))
        page("sel-notrackers", true, false, false)
        val private = compose.runOnIdle { app.tabs().newTab(true)!! }
        try {
            page("sel-private", true, false, false)
            compose.onNodeWithTag("shield_panel_open").performClick()
            compose.onNodeWithTag("shield_list_easylist").performScrollTo().assertIsNotEnabled()
            compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        } finally { compose.runOnIdle { app.tabs().close(private) } }
        // A fresh background has no in-memory selection: it must take the saved INIT before READY.
        val extension = await { app.engine().runtime.webExtensionController.list() }.single { it.id == ShieldController.ID }
        val disabled = await { app.engine().runtime.webExtensionController.disable(extension, EnableSource.USER) }
        try {
            compose.waitUntil(15_000) { !protection.connected }
        } finally { await { app.engine().runtime.webExtensionController.enable(disabled, EnableSource.USER) } }
        compose.waitUntil(30_000) { protection.connected && (app.engine().shield as? ShieldStatus.Active)?.ruleset?.startsWith("EasyList + uBlock") == true }
        page("sel-restart", true, false, false)
        assertTrue(hook("reload"))
        assertEquals(ListSelection(easyprivacy = false), updates.lists!!.selection)
    }

    @Test fun updatesAndRollbackStayWithinTheEnabledLists() {
        fun update(scenario: String) {
            assertNotNull(compose.runOnIdle { updates.checkFixture(scenario) })
            compose.waitUntil(240_000) { !updates.checking }
            assertEquals(updates.lastResult.toString(), CheckOutcome.UPDATED, updates.lastResult!!.outcome)
        }
        select(ListSelection(easylist = false))
        update("ok-209901010021")
        assertEquals(listOf("EasyPrivacy", "uBlock filters", "uBlock filters (YouTube subset)"), updates.lists!!.lists.map { it.title })
        select(ListSelection(easyprivacy = false))
        assertEquals("bundled", updates.lists!!.source)
        update("ok-209901010022")
        level(true)
        update("ok-209901010023")
        assertTrue(compose.runOnIdle { updates.usePrevious() })
        compose.waitUntil(60_000) { !updates.reverting }
        assertTrue(updates.revertResult!!.ok)
        assertTrue(updates.lists!!.strict)
        assertFalse(updates.lists!!.lists.any { it.title == "EasyPrivacy" })
        assertTrue(hook("reload"))
        assertFalse(updates.lists!!.lists.any { it.title == "EasyPrivacy" })
    }

    @Test fun listChangesDoNotReloadThePageOrStopUserStartedMedia() {
        compose.runOnIdle { app.tab().submit("http://localhost:8711/media-bg.html?run=sel-media") }
        compose.waitUntil(20_000) { app.tab().title == "media sel-media" && !app.tab().loading }
        val location = IntArray(2)
        val view = compose.runOnIdle { gecko(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        select(ListSelection(easylist = false))
        select(ListSelection(easyprivacy = false))
        select(ListSelection(fanboy = false))
        // The server audit requires two distinct 2-second ticks before Stop.
        SystemClock.sleep(6_000)
        assertTrue(app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running }
    }

    private fun gecko(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { gecko(view.getChildAt(it)) }
        else -> null
    }

    private fun <T> await(call: () -> GeckoResult<T>): T {
        val latch = CountDownLatch(1)
        var value: T? = null
        var failure: Throwable? = null
        compose.runOnUiThread { call().accept({ value = it; latch.countDown() }, { failure = it; latch.countDown() }) }
        assertTrue(latch.await(20, TimeUnit.SECONDS))
        failure?.let { throw AssertionError(it) }
        return value!!
    }
}
