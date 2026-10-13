package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * BUG-017: page fullscreen fills the whole window and Back leaves it without
 * navigating. The page's own size numbers are not trusted (Gecko gives the page a
 * screen-sized viewport even inside a small view); the GeckoView's real on-screen
 * bounds are measured instead. Fixture: /fullscreen.html (ports 8711/8712).
 */
@RunWith(AndroidJUnit4::class)
class FullscreenTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** Fraction of the window the GeckoView covers, and its top edge on screen. */
    private fun coverage(): Pair<Float, Int> = compose.runOnIdle {
        val decor = compose.activity.window.decorView
        val view = geckoView(decor)!!
        val location = IntArray(2).also { view.getLocationOnScreen(it) }
        (view.width.toFloat() * view.height) / (decor.width.toFloat() * decor.height) to location[1]
    }

    /** A real touch on the fixture's fullscreen block (top of the page): a user gesture. */
    private fun tapStage() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    @Test
    fun bug017FullscreenFillsTheWindowAndBackLeavesIt() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711/fullscreen.html?run=fstest") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title.startsWith("fs fstest: off") && !app.tab().loading }
        val url = app.tab().url
        val (before, _) = coverage()
        assertTrue("normal view should leave room for the browser chrome: $before", before < 0.9f)

        tapStage()
        compose.waitUntil(timeoutMillis = 10_000) { app.tab().fullScreen }
        compose.waitUntil(timeoutMillis = 10_000) { coverage().first > 0.98f }
        assertEquals(0, coverage().second)
        compose.onNodeWithTag("address_bar").assertDoesNotExist()
        compose.onNodeWithTag("shield_status").assertDoesNotExist()

        compose.runOnIdle { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.waitUntil(timeoutMillis = 10_000) { !app.tab().fullScreen && app.tab().title.startsWith("fs fstest: off") }
        compose.onNodeWithTag("address_bar").assertIsDisplayed()
        assertEquals(url, app.tab().url)
        compose.waitUntil(timeoutMillis = 5_000) { coverage().first < 0.9f }
    }
}
