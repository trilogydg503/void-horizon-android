package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

@RunWith(AndroidJUnit4::class)
class ReopenTabsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()
    private val owned = mutableListOf<BrowserTab>()
    @Before fun ready() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        compose.runOnIdle { tabs.clearRecentlyClosed() }
    }
    @After fun cleanup() = compose.runOnIdle {
        owned.filter { it.open }.forEach(tabs::close)
        tabs.clearRecentlyClosed()
    }
    private fun open(address: String, privateMode: Boolean = false): BrowserTab {
        val tab = compose.runOnIdle { tabs.newTab(privateMode)!!.also { owned += it; it.submit(address) } }
        compose.waitUntil(20_000) { !tab.loading && tab.title.isNotEmpty() }
        return tab
    }
    @Test fun uiUndoCreatesANewProtectedSessionAndRecentlyClosedCanBeCleared() {
        val original = open("http://localhost:8711/cold.html?run=reopen-shield")
        val oldSession = original.session
        compose.runOnIdle { tabs.close(original) }
        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_undo_close").performClick()
        val reopened = compose.runOnIdle { tabs.selected.also { owned += it } }
        compose.waitUntil(20_000) { !reopened.loading && reopened.title == original.title &&
            reopened.protection.state?.url?.contains("run=reopen-shield") == true }
        assertNotSame(oldSession, reopened.session)
        compose.runOnIdle { assertFalse(oldSession.isOpen) }
        assertFalse(reopened.isPrivate)
        compose.runOnIdle { assertTrue(tabs.recentlyClosed.isEmpty()); tabs.close(reopened) }
        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_recent").performClick()
        compose.onNodeWithTag("tabs_reopen_0").assertExists()
        SystemClock.sleep(500)
        InstrumentationRegistry.getInstrumentation().uiAutomation.takeScreenshot()?.let { b ->
            java.io.FileOutputStream(java.io.File(compose.activity.getExternalFilesDir(null), "vh-reopen-fixture.png")).use {
                b.compress(android.graphics.Bitmap.CompressFormat.PNG,100,it)
            }; b.recycle()
        }
        compose.onNodeWithTag("tabs_recent_clear").performClick()
        compose.onNodeWithTag("tabs_reopen_0").assertDoesNotExist()
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK)
    }
    @Test fun privateClosesAreExcludedAndPrivateTabsCannotConsumeNormalEntries() {
        val normal = open("http://localhost:8724/landing.html?run=reopen-normal")
        compose.runOnIdle { tabs.close(normal) }
        val privateTab = open("http://localhost:8724/landing.html?run=reopen-private", true)
        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_undo_close").assertDoesNotExist()
        compose.onNodeWithTag("tabs_recent").assertDoesNotExist()
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK)
        compose.runOnIdle {
            assertNull(tabs.reopenClosed())
            tabs.close(privateTab)
            assertEquals(listOf(normal.url), tabs.recentlyClosed)
        }
    }
    @Test fun tabLimitRetainsTheEntryUntilReopenSucceeds() {
        val closed = open("http://localhost:8724/landing.html?run=reopen-limit")
        compose.runOnIdle {
            tabs.close(closed)
            while(tabs.canOpen) owned += tabs.newTab()!!
            assertEquals(TabManager.MAX_TABS, tabs.tabs.size)
            assertNull(tabs.reopenClosed())
            assertEquals(listOf(closed.url), tabs.recentlyClosed)
            tabs.close(owned.last())
            assertNotNull(tabs.reopenClosed()?.also { owned += it })
            assertTrue(tabs.recentlyClosed.isEmpty())
        }
    }
    @Test fun reopenDoesNotReplayAudioOrRestoreFormValues() {
        val tab = open("http://localhost:8724/reopen.html?run=reopen-media")
        compose.waitUntil(15_000) { tab.title == "reopen blocked initial" }
        val view = compose.runOnIdle { find(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) { compose.runOnIdle { view.capturePixels() }.poll(2000)?.let { b ->
            val ok=b.getPixel(4,(60*view.resources.displayMetrics.density).toInt())==android.graphics.Color.rgb(11,61,46)
            b.recycle();ok
        } ?: false }
        val xy=IntArray(2); compose.runOnIdle { view.getLocationOnScreen(xy) }
        val down=SystemClock.uptimeMillis();val x=xy[0]+view.width/3f;val y=xy[1]+60*view.resources.displayMetrics.density
        val inst=InstrumentationRegistry.getInstrumentation()
        inst.sendPointerSync(MotionEvent.obtain(down,down,MotionEvent.ACTION_DOWN,x,y,0))
        inst.sendPointerSync(MotionEvent.obtain(down,down+50,MotionEvent.ACTION_UP,x,y,0))
        compose.waitUntil(10_000) { tab.title == "reopen playing changed" }
        val reopened = compose.runOnIdle { tabs.close(tab); tabs.reopenClosed()!!.also { owned += it } }
        compose.waitUntil(20_000) { reopened.title == "reopen blocked initial" && !reopened.loading }
        compose.runOnIdle { assertFalse(tab.session.isOpen) }
    }
    private fun find(view: View): GeckoView? = when(view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { find(view.getChildAt(it)) }
        else -> null
    }
}
