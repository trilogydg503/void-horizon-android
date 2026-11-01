package com.voidhorizon.browser

import android.net.Uri
import android.os.SystemClock
import android.view.InputDevice
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.PageDisplaySettings
import com.voidhorizon.browser.engine.PageTextSize
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** Rendered geometry + actual APZ input, with server acknowledgements and no page/native bridge. */
@RunWith(AndroidJUnit4::class)
class PageDisplayTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val settings get() = app.engine().pageDisplay
    private val owned = mutableListOf<BrowserTab>()
    @Before fun before() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        compose.runOnIdle { settings.reset() }
    }
    @After fun after() {
        compose.runOnIdle { app.media().stop(); settings.reset(); owned.forEach { app.tabs().close(it) } }
    }
    private fun tab(privateMode: Boolean = false) = compose.runOnIdle {
        app.tabs().newTab(privateMode)!!.also { owned += it }
    }
    private fun value(tab: BrowserTab, name: String): String? = if (!tab.title.startsWith("display ")) null else
        Uri.parse("https://fixture.invalid/?" + tab.title.removePrefix("display ")).getQueryParameter(name)
    private fun load(tab: BrowserTab, run: String) {
        compose.runOnIdle { tab.submit("http://localhost:8711/display/page.html?run=$run") }
        compose.waitUntil(25_000) { !tab.loading && value(tab, "run") == run }
    }
    private fun height(tab: BrowserTab) = value(tab, "h")?.toFloatOrNull()
    private fun panel() {
        if (compose.onAllNodesWithTag("page_display_open").fetchSemanticsNodes().isEmpty()) {
            compose.onNodeWithTag("tools_toggle").performClick()
        }
        compose.onNodeWithTag("page_display_open").performScrollTo().performClick()
    }
    private fun closePanel() { compose.onNodeWithTag("page_display_close").performClick() }
    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root.takeIf { it.isShown && it.isAttachedToWindow }
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }
    private fun gecko() = compose.runOnIdle { view(compose.activity.window.decorView)!! }
    private fun markerHeight(): Int {
        val view = gecko()
        var rows = 0
        compose.waitUntil(15_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                rows = (0 until bitmap.height).count { (bitmap.getPixel(bitmap.width / 2, it) and 0xffffff) == 0x0ff09e }
                bitmap.recycle()
                rows > 10
            }
        }
        return rows
    }
    private fun pinch() {
        val view = gecko()
        compose.waitUntil(5_000) { compose.runOnIdle { view.hasWindowFocus() && view.isShown } }
        val xy = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(xy) }
        val x = xy[0] + view.width / 2f
        val y = xy[1] + view.height / 2f
        check(view.width > 200 && view.height > 150)
        val start = SystemClock.uptimeMillis()
        val props = Array(2) { i -> MotionEvent.PointerProperties().apply { id = i; toolType = MotionEvent.TOOL_TYPE_FINGER } }
        fun send(action: Int, count: Int, distance: Float) {
            val coords = Array(count) { i -> MotionEvent.PointerCoords().apply {
                this.x = x + (if (i == 0) -distance else distance); this.y = y; pressure = 1f; size = 1f
            } }
            val event = MotionEvent.obtain(start, SystemClock.uptimeMillis(), action, count, props, coords,
                0, 0, 1f, 1f, 0, 0, InputDevice.SOURCE_TOUCHSCREEN, 0)
            try { InstrumentationRegistry.getInstrumentation().sendPointerSync(event) } finally { event.recycle() }
        }
        send(MotionEvent.ACTION_DOWN, 1, view.width * 0.10f)
        send(MotionEvent.ACTION_POINTER_DOWN or (1 shl MotionEvent.ACTION_POINTER_INDEX_SHIFT), 2, view.width * 0.10f)
        repeat(16) { send(MotionEvent.ACTION_MOVE, 2, view.width * (0.10f + it * 0.013f)); SystemClock.sleep(20) }
        send(MotionEvent.ACTION_POINTER_UP or (1 shl MotionEvent.ACTION_POINTER_INDEX_SHIFT), 2, view.width * 0.295f)
        send(MotionEvent.ACTION_UP, 1, view.width * 0.295f)
    }

    @Test fun textControlChangesRenderedSizeWithoutReplacingTheTab() {
        compose.runOnIdle { settings.select(PageTextSize.NORMAL) }
        val page = tab(); load(page, "display-text")
        val original = height(page)!!
        val marker = markerHeight()
        val session = page.session
        panel()
        compose.onNodeWithTag("page_text_LARGER").performScrollTo().performClick().assertIsSelected()
        FailureCapture.capture("page-display-panel", compose, compose.activity)
        closePanel()
        assertSame(session, page.session)
        assertEquals("keep this form", value(page, "value"))
        assertEquals(1.5f, app.engine().runtime.settings.fontSizeFactor, 0.01f)
        compose.runOnIdle { page.reload() } // Explicit user-equivalent navigation; never triggered by the setting.
        compose.waitUntil(20_000) { !page.loading && height(page)?.let { it > original * 1.4f } == true }
        assertEquals(original * 1.5f, height(page)!!, 2f)
        assertEquals("Text zoom must leave the nontext control unchanged", marker.toFloat(), markerHeight().toFloat(), 2f)
        FailureCapture.capture("page-display-text", compose, compose.activity)
    }

    @Test fun globalChoiceAppliesToNewNormalAndPrivateTabsAndResetFollowsAndroid() {
        compose.runOnIdle { settings.select(PageTextSize.LARGEST); settings.allowZoom(true) }
        assertEquals(PageTextSize.LARGEST, PageDisplaySettings(compose.activity).textSize)
        assertTrue(PageDisplaySettings(compose.activity).forceZoom)
        val normal = tab(); load(normal, "display-normal")
        val privatePage = tab(true); load(privatePage, "display-private")
        assertEquals(40f, height(normal)!!, 2f)
        assertEquals(height(normal)!!, height(privatePage)!!, 1f)
        assertTrue(app.history().entries.none { it.url.contains("run=display-private") })
        panel(); compose.onNodeWithTag("page_display_reset").performClick()
        compose.onNodeWithTag("page_text_SYSTEM").performScrollTo().assertIsSelected()
        compose.onNodeWithTag("page_force_zoom").performScrollTo().assertIsOff()
        closePanel()
        assertTrue(app.engine().runtime.settings.automaticFontSizeAdjustment)
        assertFalse(app.engine().runtime.settings.forceUserScalableEnabled)
    }

    @Test fun forceZoomOverridesLockedViewportAndResetRestoresTheRestriction() {
        compose.runOnIdle { settings.select(PageTextSize.NORMAL) }
        val page = tab(); load(page, "display-zoom")
        pinch(); SystemClock.sleep(700)
        assertEquals(1f, value(page, "scale")!!.toFloat(), 0.05f)
        panel(); compose.onNodeWithTag("page_force_zoom").performScrollTo().performClick().assertIsOn(); closePanel()
        // Let APZ consume the runtime preference before injecting a second real gesture.
        compose.waitForIdle(); SystemClock.sleep(500)
        pinch()
        compose.waitUntil(10_000) { value(page, "scale")!!.toFloat() > 1.2f }
        compose.runOnIdle { settings.allowZoom(false); page.reload() }
        compose.waitUntil(20_000) { !page.loading && value(page, "scale")?.toFloatOrNull() == 1f }
        pinch(); SystemClock.sleep(700)
        assertEquals(1f, value(page, "scale")!!.toFloat(), 0.05f)
    }

    @Test fun changingDisplayControlsKeepsTheSamePlayingSession() {
        val audio = tab()
        compose.runOnIdle { audio.submit("http://localhost:8711/media-bg.html?run=display-audio") }
        compose.waitUntil(20_000) { !audio.loading && audio.title == "media display-audio" }
        // Existing media fixture exposes a real clickable HTML Play button through Gecko pixels/input.
        val view = gecko()
        compose.waitUntil(5_000) { view.hasWindowFocus() }
        val pos = IntArray(2); compose.runOnIdle { view.getLocationOnScreen(pos) }
        val now = SystemClock.uptimeMillis()
        val density = view.resources.displayMetrics.density
        for (action in listOf(MotionEvent.ACTION_DOWN, MotionEvent.ACTION_UP)) {
            val event = MotionEvent.obtain(now, SystemClock.uptimeMillis(), action, pos[0] + view.width * 0.5f,
                pos[1] + 60f * density, 0)
            try { InstrumentationRegistry.getInstrumentation().sendPointerSync(event) } finally { event.recycle() }
        }
        compose.waitUntil(20_000) { app.media().playing }
        val session = audio.session
        panel(); compose.onNodeWithTag("page_text_LARGE").performScrollTo().performClick()
        compose.onNodeWithTag("page_force_zoom").performScrollTo().performClick(); closePanel()
        assertSame(session, audio.session)
        assertTrue(app.media().playing)
        SystemClock.sleep(6_000)
        assertTrue(app.media().playing)
    }
}
