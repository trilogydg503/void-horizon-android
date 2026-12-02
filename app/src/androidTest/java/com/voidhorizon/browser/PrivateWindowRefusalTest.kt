package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * BUG-115: a private page's refused new window (another scheme, .onion/.i2p, or a blank window that turns
 * into a listed pop-up) must not keep the private session alive: after the last private tab closes, a new
 * private tab sees none of the earlier private cookies or storage. Fixtures: popup_fixtures.py and the
 * private storage page (PrivateTabsTest). Normal tabs keep refusing outright.
 */
@RunWith(AndroidJUnit4::class)
class PrivateWindowRefusalTest {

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

    /** A real touch on the fixture's emerald button (user gesture), as TabsTest. */
    private fun tapTop() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(timeoutMillis = 10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60f * view.resources.displayMetrics.density).toInt().coerceAtMost(bitmap.height - 1)
                (bitmap.getPixel(bitmap.width / 8, y) == android.graphics.Color.rgb(11, 61, 46)).also { bitmap.recycle() }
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

    private fun open(tab: BrowserTab, case: String, run: String) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { tabs.select(tab); tab.submit("http://127.0.0.1:8712/popup-case.html?run=$run&case=$case") }
        compose.waitUntil(timeoutMillis = 20_000) { tab.title == "popup $run ready" && !tab.loading }
        tapTop()
    }

    private fun storage(tab: BrowserTab, run: String, key: String, set: String = ""): String {
        compose.runOnIdle { tabs.select(tab); tab.submit("localhost:8711/private/storage.html?run=$run&key=$key&set=$set") }
        compose.waitUntil(timeoutMillis = 20_000) { !tab.loading && tab.title.startsWith("private $run cookie=") }
        return tab.title.removePrefix("private $run ")
    }

    /** Waits for [count] tabs; a timeout describes every tab (fixture addresses only). */
    private fun awaitTabCount(count: Int, ms: Long = 10_000) {
        val until = SystemClock.uptimeMillis() + ms
        while (compose.runOnIdle { tabs.tabs.size } != count) {
            if (SystemClock.uptimeMillis() > until) {
                val state = compose.runOnIdle {
                    tabs.tabs.joinToString { "[url=${it.url} title=${it.title} notice=${it.notice} loading=${it.loading} " +
                        "page-opened=${it.openedByPage} before-first-page=${it.beforeFirstPage}]" }
                }
                throw AssertionError("expected $count tabs: $state")
            }
            SystemClock.sleep(100)
        }
    }

    /** Exactly [count] tabs for [ms]: a throwaway window is never a tab. */
    private fun staysAt(count: Int, ms: Long) {
        val until = SystemClock.uptimeMillis() + ms
        while (SystemClock.uptimeMillis() < until) {
            assertEquals(count, compose.runOnIdle { tabs.tabs.size })
            SystemClock.sleep(200)
        }
    }

    /**
     * Private tab: store a secret, trigger [case], check the window was not refused outright ([title]) and
     * the opener's [notice]; close every private tab; a fresh private tab must read nothing.
     */
    private fun privateCase(case: String, run: String, title: String, notice: TabNotice?, blankThenClosed: Boolean = false) {
        val normal = tabs.selected
        val key = "pw${SystemClock.uptimeMillis()}"
        val private = compose.runOnIdle { tabs.newTab(privateMode = true)!! }
        try {
            storage(private, "${run}set", key, "secret")
            open(private, case, run)
            awaitTitle(private, "popup $run $title")
            if (blankThenClosed) awaitTabCount(2)
            staysAt(2, 4_000)
            assertSame(private, compose.runOnIdle { tabs.selected })
            if (notice != null) assertEquals(notice, compose.runOnIdle { private.notice })
        } finally {
            compose.runOnIdle { tabs.tabs.filter { it.isPrivate }.forEach { tabs.close(it) }; tabs.select(normal) }
        }
        val fresh = compose.runOnIdle { tabs.newTab(privateMode = true)!! }
        try {
            assertEquals("private session survived ($case)", "cookie=empty storage=empty now=empty/empty",
                storage(fresh, "${run}fresh", key))
        } finally {
            compose.runOnIdle { tabs.close(fresh); tabs.select(normal) }
        }
    }

    @Test
    fun privateAppLinkWindowLeavesNothingBehind() =
        privateCase("intent", "pwintent", "opened", TabNotice.ExternalSchemeBlocked("intent"))

    @Test
    fun privateOnionWindowLeavesNothingBehind() =
        privateCase("onion", "pwonion", "opened", TabNotice.SeparateNetwork(AddressResult.Network.TOR))

    @Test
    fun privateI2pWindowLeavesNothingBehind() =
        privateCase("i2p", "pwi2p", "opened", TabNotice.SeparateNetwork(AddressResult.Network.I2P))

    /** BUG-114 too: the blank window opens; the ad it is sent to is refused inside it and the tab closes. */
    @Test
    fun privateBlankWindowTurnedIntoAnAdLeavesNothingBehind() =
        privateCase("blank", "pwblank", "opened", null, blankThenClosed = true)

    /**
     * An allowed pop-up whose first hop redirects to .i2p: the pop-up tab's own navigation policy refuses the
     * redirect (redirects reach onLoadRequest; only a window's first load does not) and shows the notice.
     */
    @Test
    fun popupRedirectedToASeparateNetworkIsRefusedInThePopup() {
        val opener = tabs.selected
        open(opener, "hopi2p", "pwhop")
        awaitTitle(opener, "popup pwhop opened")
        compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { tabs.tabs.size } == 2 && tabs.selected !== opener }
        val popup = compose.runOnIdle { tabs.selected }
        compose.waitUntil(timeoutMillis = 10_000) { compose.runOnIdle { popup.notice } != null }
        assertEquals(TabNotice.SeparateNetwork(AddressResult.Network.I2P), compose.runOnIdle { popup.notice })
    }

    /**
     * BUG-116: another TabManager on the same engine (as PrivateTabsTest builds) must not take over closing
     * Shield-refused pop-ups in the app's tabs. Before the fix the blank pop-up below stayed open, empty.
     */
    @Test
    fun aSecondTabManagerDoesNotTakeOverClosingRefusedPopups() {
        val directory = java.io.File(compose.activity.cacheDir, "vh-popup-owner-${SystemClock.uptimeMillis()}").apply { mkdirs() }
        try {
            val other = compose.runOnIdle {
                com.voidhorizon.browser.browser.TabManager(app.engine(), tabs.selected.searchSettings, app.media(),
                    sessionStore = com.voidhorizon.browser.profile.SessionStore(directory))
            }
            val opener = tabs.selected
            open(opener, "blank", "pwowner")
            awaitTitle(opener, "popup pwowner opened")
            awaitTabCount(1)
            staysAt(1, 2_000)
            compose.runOnIdle { other.tabs.toList().forEach { other.close(it) } }
        } finally {
            directory.deleteRecursively()
        }
    }

    @Test
    fun normalTabsStillRefuseOutright() {
        val opener = tabs.selected
        open(opener, "intent", "pwnormal")
        awaitTitle(opener, "popup pwnormal null")
        staysAt(1, 2_000)
        assertEquals(TabNotice.ExternalSchemeBlocked("intent"), compose.runOnIdle { opener.notice })
        assertTrue(compose.runOnIdle { !opener.isPrivate })
    }
}
