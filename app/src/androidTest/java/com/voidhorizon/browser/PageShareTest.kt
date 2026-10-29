package com.voidhorizon.browser

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.content.Intent
import android.os.SystemClock
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.ui.pageShareIntent
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

@RunWith(AndroidJUnit4::class)
class PageShareTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private var saved = false
    private var clip: ClipData? = null
    private val clipboard get() = compose.activity.getSystemService(ClipboardManager::class.java)!!
    @After fun cleanup() = compose.runOnIdle {
        owned.filter { it.open }.forEach { app.tabs().close(it) }
        if (saved) clip?.let(clipboard::setPrimaryClip) ?: clipboard.clearPrimaryClip()
    }
    private fun open(run: String, privateMode: Boolean = false, media: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val page = if (media) "media" else "link"
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("http://localhost:8724/$page.html?run=$run&utm_source=fixture&unknown=keep#part") } }
        compose.waitUntil(20_000) { !tab.loading && tab.title.endsWith(" ready") }
        return tab
    }
    private fun panel() {
        compose.openTool("share_open")
        compose.onNodeWithTag("share_panel").assertExists()
    }
    private fun saveClipboard() = compose.runOnIdle { clip = clipboard.primaryClip; saved = true }
    private fun copied() = compose.runOnIdle { clipboard.primaryClip!!.getItemAt(0).text.toString() }

    @Test fun originalCleanAndTitleCopiesPreserveTheLoadedDocument() {
        val tab = open("share-copy")
        saveClipboard()
        val original = tab.url
        panel(); compose.onNodeWithTag("share_copy").performClick()
        assertEquals(original, copied())
        panel(); compose.onNodeWithTag("share_clean").performClick()
        assertEquals(original.replace("&utm_source=fixture", ""), copied())
        panel(); compose.onNodeWithTag("share_title").performClick()
        assertEquals("${tab.title}\n$original", copied())
        assertEquals(original, tab.url)
        assertFalse(tab.loading)
    }
    @Test fun privateCopiesAreSensitiveAndPanelDisclosesSharing() {
        open("share-private", privateMode = true)
        saveClipboard()
        panel(); compose.onNodeWithTag("share_private").assertExists()
        compose.onNodeWithTag("share_copy").performClick()
        compose.runOnIdle { assertTrue(clipboard.primaryClip!!.description.extras!!.getBoolean(ClipDescription.EXTRA_IS_SENSITIVE)) }
    }
    @Test fun chooserContainsOnlyPlainTextAndSanitizedSubject() {
        val chooser = pageShareIntent("https://example.com/?secret=original", "A\n\u202eB")
        assertEquals(Intent.ACTION_CHOOSER, chooser.action)
        @Suppress("DEPRECATION") val send = chooser.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)!!
        assertEquals(Intent.ACTION_SEND, send.action)
        assertEquals("text/plain", send.type)
        assertEquals("https://example.com/?secret=original", send.getStringExtra(Intent.EXTRA_TEXT))
        assertEquals("A B", send.getStringExtra(Intent.EXTRA_SUBJECT))
        assertNull(send.component); assertNull(send.data); assertNull(send.clipData)
        assertEquals(0, send.flags)
    }
    @Test fun blankDormantAndNavigatingTabsCannotRetainASharePanel() {
        compose.runOnIdle {
            val blank = app.tabs().newTab()!!.also { owned += it }
            assertNull(blank.shareAddress)
            blank.prepareRestore("https://example.invalid/dormant", "saved")
            assertNull(blank.shareAddress)
        }
        val tab = open("share-lifecycle")
        panel()
        // Capture only a public synthetic fixture; private tabs are never screenshotted.
        SystemClock.sleep(500) // Let the platform dialog window's entry animation settle.
        InstrumentationRegistry.getInstrumentation().uiAutomation.takeScreenshot()?.let { bitmap ->
            java.io.FileOutputStream(java.io.File(compose.activity.getExternalFilesDir(null), "vh-share-fixture.png")).use {
                bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it)
            }
            bitmap.recycle()
        }
        compose.runOnIdle { tab.submit("http://localhost:8724/landing.html?run=share-navigated") }
        compose.waitUntil(10_000) { compose.onAllNodesWithTag("share_panel").fetchSemanticsNodes().isEmpty() }
        compose.waitUntil(20_000) { !tab.loading && tab.url.contains("share-navigated") }
        panel()
        compose.onNodeWithTag("share_clean").assertIsNotEnabled()
        compose.onNodeWithTag("share_close").performClick()
    }
    @Test fun shareSheetCanBeCancelledWithoutReloadingOrPausingAudio() {
        val tab = open("share-media", media = true)
        val view = compose.runOnIdle { find(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) { compose.runOnIdle { view.capturePixels() }.poll(2000)?.let { b ->
            val ok = b.getPixel(4, (60 * view.resources.displayMetrics.density).toInt()) == android.graphics.Color.rgb(11,61,46)
            b.recycle(); ok
        } ?: false }
        val xy = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(xy) }
        val x = xy[0] + view.width / 3f
        val y = xy[1] + 210 * view.resources.displayMetrics.density
        val inst = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        inst.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        inst.sendPointerSync(MotionEvent.obtain(down, down+50, MotionEvent.ACTION_UP, x, y, 0))
        compose.waitUntil(15_000) { tab.title.contains("paused=false") }
        val original = tab.url
        panel(); SystemClock.sleep(2000)
        compose.onNodeWithTag("share_send").performClick()
        compose.waitUntil(10_000) { !compose.activity.hasWindowFocus() }
        SystemClock.sleep(2000)
        inst.sendKeyDownUpSync(KeyEvent.KEYCODE_BACK)
        compose.waitUntil(10_000) { compose.activity.hasWindowFocus() }
        compose.waitUntil(10_000) { tab.title.contains("paused=false") }
        assertEquals(original, tab.url)
    }
    private fun find(view: View): GeckoView? = when(view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { find(view.getChildAt(it)) }
        else -> null
    }
}
