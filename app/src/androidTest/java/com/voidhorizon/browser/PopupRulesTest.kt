package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * BUG-113: Horizon Shield's pop-up rules (desktop BUG-141). Fixtures: popup_fixtures.py on 8711/8712;
 * the debug fixture list's third-party `$popup` rule for localhost /popup-ad/ paths. Server evidence (no /popup-ad/ request
 * for refused runs): tools/fixtures/verify_popup_rules.py. Every test leaves exactly one tab behind
 * and 127.0.0.1's original Off choice.
 */
@RunWith(AndroidJUnit4::class)
class PopupRulesTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()

    @After
    fun keepOneTab() {
        compose.runOnIdle {
            tabs.tabs.drop(1).toList().forEach { tabs.close(it) }
            tabs.select(tabs.tabs.first())
        }
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's emerald button at the top of the page (user gesture), as TabsTest. */
    private fun tapTop() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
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

    /** Loads the opener page for [case] in [tab] and taps its button. */
    private fun open(tab: BrowserTab, case: String, run: String) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { tab.submit("http://127.0.0.1:8712/popup-case.html?run=$run&case=$case") }
        compose.waitUntil(timeoutMillis = 20_000) { tab.title == "popup $run ready" && !tab.loading }
        tapTop()
    }

    /** Waits for [tab]'s title; a timeout names the title it had instead. */
    private fun awaitTitle(tab: BrowserTab, expected: String, ms: Long = 10_000) {
        val until = SystemClock.uptimeMillis() + ms
        while (compose.runOnIdle { tab.title } != expected) {
            if (SystemClock.uptimeMillis() > until) {
                throw AssertionError("expected title '$expected', was '${compose.runOnIdle { tab.title }}' " +
                    "(tabs=${compose.runOnIdle { tabs.tabs.size }})")
            }
            SystemClock.sleep(100)
        }
    }

    /** No second tab for [ms] (a refused window never becomes one, or its tab was closed). */
    private fun staysOneTab(opener: BrowserTab, ms: Long = 4_000) {
        val until = SystemClock.uptimeMillis() + ms
        while (SystemClock.uptimeMillis() < until) {
            assertEquals("a refused pop-up must not stay open", 1, compose.runOnIdle { tabs.tabs.size })
            SystemClock.sleep(200)
        }
        assertSame(opener, compose.runOnIdle { tabs.selected })
    }

    private fun mode(off: Boolean) {
        val state = tabs.selected.protection.state!!
        if (state.off == off) return
        compose.runOnIdle { app.engine().protection.setMode(state, off) }
        compose.waitUntil(timeoutMillis = 10_000) { !app.engine().protection.changing && tabs.selected.protection.state?.off == off }
        assertNull(app.engine().protection.error)
    }

    @Test
    fun matchingPopupsAreRefusedBeforeATabExists() {
        val opener = tabs.selected
        open(opener, "direct", "popdirect")
        awaitTitle(opener, "popup popdirect null")
        staysOneTab(opener)

        open(opener, "link", "poplink")
        awaitTitle(opener, "popup poplink clicked")
        staysOneTab(opener)
    }

    @Test
    fun aPopupThatTurnsIntoAnAdIsClosed() {
        val opener = tabs.selected
        // window.open('') opens a blank tab (BUG-114); the ad it is sent to is refused inside it and
        // Shield closes the tab.
        open(opener, "blank", "popblank")
        awaitTitle(opener, "popup popblank opened")
        compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { tabs.tabs.size } == 1 }
        staysOneTab(opener, 2_000)

        // An allowed first hop that redirects to the ad: refused at the hop, the tab closes.
        open(opener, "redirect", "popredirect")
        awaitTitle(opener, "popup popredirect opened")
        compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { tabs.tabs.size } == 1 }
        staysOneTab(opener, 2_000)
    }

    @Test
    fun ordinaryPopupsOpenAndOffForTheSiteAllowsAll() {
        val opener = tabs.selected
        open(opener, "ok", "popok")
        compose.waitUntil(timeoutMillis = 15_000) { tabs.tabs.size == 2 && tabs.selected !== opener }
        val child = tabs.selected
        compose.waitUntil(timeoutMillis = 20_000) { child.title == "popup-ok popok" }
        assertSame(opener, child.opener)
        compose.runOnIdle { tabs.close(child) }

        // Off for the opener's site (127.0.0.1): its pop-ups are not judged.
        compose.runOnIdle { tabs.select(opener) }
        val originalOff = opener.protection.state!!.off
        try {
            mode(true)
            open(opener, "direct", "popoff")
            compose.waitUntil(timeoutMillis = 15_000) { tabs.tabs.size == 2 && tabs.selected !== opener }
            val ad = tabs.selected
            compose.waitUntil(timeoutMillis = 20_000) { ad.title == "popup-ad popoff" }
            compose.runOnIdle { tabs.close(ad); tabs.select(opener) }
        } finally {
            if (opener.protection.state?.site == "127.0.0.1" && opener.protection.state?.off != originalOff) mode(originalOff)
        }
    }

    /** The private storage fixture (PrivateTabsTest's): returns "cookie=… storage=… now=…". */
    private fun privateStorage(tab: BrowserTab, run: String, key: String, set: String = ""): String {
        compose.runOnIdle { tabs.select(tab); tab.submit("localhost:8711/private/storage.html?run=$run&key=$key&set=$set") }
        compose.waitUntil(timeoutMillis = 20_000) { !tab.loading && tab.title.startsWith("private $run cookie=") }
        return tab.title.removePrefix("private $run ")
    }

    @Test
    fun privateTabsKeepPopupRulesAndLeaveNothingBehind() {
        val normal = tabs.selected
        val key = "pp${SystemClock.uptimeMillis()}"
        val private = compose.runOnIdle { tabs.newTab(privateMode = true)!! }
        try {
            assertTrue(private.isPrivate)
            compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
            privateStorage(private, "popprivset", key, "secret")
            // BUG-115: private tabs open the window, and Shield refuses the ad inside it and closes it.
            open(private, "direct", "popprivate")
            awaitTitle(private, "popup popprivate opened")
            compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { tabs.tabs.size } == 2 }
            val until = SystemClock.uptimeMillis() + 2_000
            while (SystemClock.uptimeMillis() < until) {
                assertEquals(2, compose.runOnIdle { tabs.tabs.size })
                SystemClock.sleep(200)
            }
            assertSame(private, compose.runOnIdle { tabs.selected })
        } finally {
            compose.runOnIdle { tabs.close(private); tabs.select(normal) }
        }
        assertFalse(private.open)
        // The last private tab closed: a refused pop-up must not keep the private session (or its data) alive.
        val fresh = compose.runOnIdle { tabs.newTab(privateMode = true)!! }
        try {
            assertEquals("cookie=empty storage=empty now=empty/empty", privateStorage(fresh, "popprivfresh", key))
        } finally {
            compose.runOnIdle { tabs.close(fresh); tabs.select(normal) }
        }
    }
}
