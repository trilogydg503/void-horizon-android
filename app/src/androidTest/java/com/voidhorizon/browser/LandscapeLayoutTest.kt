package com.voidhorizon.browser

import android.content.pm.ActivityInfo
import android.content.res.Configuration
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.activity.compose.setContent
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertHasClickAction
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextReplacement
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeUp
import androidx.compose.ui.unit.Density
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.ui.BrowserScreen
import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import org.junit.After
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** Actual Activity rotation only; no Android display/rotation settings are changed. */
@RunWith(AndroidJUnit4::class)
class LandscapeLayoutTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private lateinit var tab: BrowserTab
    private var policy = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
    private var orientation = Configuration.ORIENTATION_PORTRAIT

    private fun rotate(value: Int) {
        compose.runOnIdle { compose.activity.requestedOrientation = value }
        val expected = if (value == ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
            Configuration.ORIENTATION_LANDSCAPE else Configuration.ORIENTATION_PORTRAIT
        compose.waitUntil(10_000) { compose.activity.resources.configuration.orientation == expected }
        compose.waitForIdle()
    }

    @Before fun setup() {
        policy = compose.activity.requestedOrientation
        orientation = compose.activity.resources.configuration.orientation
        compose.runOnIdle { tab = app.tabs().newTab()!! }
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        compose.waitUntil(10_000) { runCatching { compose.onNodeWithTag("browser_chrome").fetchSemanticsNode() }.isSuccess }
    }

    @After fun cleanup() {
        compose.runOnIdle { app.media().stop(); if (::tab.isInitialized) app.tabs().close(tab) }
        rotate(if (orientation == Configuration.ORIENTATION_LANDSCAPE)
            ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        compose.runOnIdle { compose.activity.requestedOrientation = policy }
    }

    private fun assertPageSpace(minimumShare: Float = 0.65f, maximumChromeDp: Float = 132f) {
        val chrome = compose.onNodeWithTag("browser_chrome").fetchSemanticsNode().boundsInRoot.height
        val page = compose.onNodeWithTag("browser_page").fetchSemanticsNode().boundsInRoot.height
        assertTrue("Landscape page share=${page / (page + chrome)}", page / (page + chrome) >= minimumShare)
        assertTrue("Chrome height=${chrome / compose.activity.resources.displayMetrics.density}dp",
            chrome / compose.activity.resources.displayMetrics.density <= maximumChromeDp)
    }

    @Test fun bug056LandscapeDefaultsToReadingSpaceAndShieldRemainsReachable() {
        compose.waitUntil(30_000) { app.engine().navigationAllowed }
        assertPageSpace()
        compose.onNodeWithTag("search_settings").assertDoesNotExist()
        compose.onNodeWithTag("shield_panel_open").assertIsDisplayed().performClick()
        compose.onNodeWithTag("shield_panel_close").performClick()
        SystemClock.sleep(650) // Capture after Android's rotation/window animation settles.
        FailureCapture.capture("bug056-landscape-collapsed", compose, compose.activity)
    }

    @Test fun bug056EverySecondaryToolIsReachableAndBackCollapsesTools() {
        compose.onNodeWithTag("landscape_tools_toggle").performClick()
        for (tag in listOf("search_settings", "bookmark_toggle", "bookmarks_open", "history_open",
            "permissions_open", "find_open", "downloads_open")) {
            compose.onNodeWithTag(tag).performScrollTo().assertIsDisplayed().assertHasClickAction()
        }
        InstrumentationRegistry.getInstrumentation().runOnMainSync { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.waitForIdle()
        compose.onNodeWithTag("search_settings").assertDoesNotExist()
        assertPageSpace()
    }

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    private fun load() {
        compose.waitUntil(30_000) { app.engine().navigationAllowed }
        // BUG-061: 8720, not 8719 — LoadErrorTest/HistoryTest need 8719 to refuse connections.
        compose.runOnIdle { tab.submit("http://localhost:8720/landscape.html") }
        compose.waitUntil(20_000) { !tab.loading && tab.title == "Landscape ready" }
    }

    @Test fun bug056PageScrollAndRotationPreserveTheEngineView() {
        load()
        val session = tab.session
        val engineView = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        compose.onNodeWithTag("browser_page").performTouchInput { swipeUp() }
        compose.waitUntil(10_000) { tab.title == "Landscape scrolled" }
        compose.onNodeWithTag("landscape_tools_toggle").performClick()
        compose.onNodeWithTag("landscape_tools_toggle").performClick()
        rotate(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        assertSame(session, tab.session)
        assertSame(engineView, compose.runOnIdle { view(compose.activity.window.decorView) })
        assertTrue(tab.title == "Landscape scrolled")
        // HTTP fixture retains the visible insecure-connection warning above the compact row.
        assertPageSpace(minimumShare = 0.60f, maximumChromeDp = 152f)
        SystemClock.sleep(650)
        FailureCapture.capture("bug056-landscape-page", compose, compose.activity)
    }

    @Test fun bug056MediaStateSurvivesToolsAndRotationAndStopReleasesIt() {
        compose.waitUntil(30_000) { app.engine().navigationAllowed }
        // Reuse the established media fixture, whose nonzero quiet samples activate Gecko's media session.
        compose.runOnIdle { tab.submit("http://localhost:8711/media-bg.html?run=landscapemedia") }
        compose.waitUntil(20_000) { !tab.loading && tab.title == "media landscapemedia" }
        // Loading/title callbacks can precede the compositor's first painted button.
        val engineView = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { engineView.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60 * engineView.resources.displayMetrics.density).toInt().coerceAtMost(bitmap.height - 1)
                val ready = bitmap.getPixel(bitmap.width / 8, y) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle()
                ready
            }
        }
        val location = IntArray(2)
        compose.runOnIdle {
            assertTrue("Fixture Activity owns focus", compose.activity.hasWindowFocus())
            engineView.getLocationOnScreen(location)
        }
        val x = location[0] + engineView.width / 2f
        val y = location[1] + 60 * engineView.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
        compose.waitUntil(20_000) { app.media().playing }
        val session = tab.session
        compose.onNodeWithTag("landscape_tools_toggle").performClick()
        compose.onNodeWithTag("landscape_tools_toggle").performClick()
        rotate(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        assertSame(session, tab.session)
        assertTrue("User-started media state retained", app.media().playing)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active }
    }

    @Test fun bug056LargeTextStillHasReachableToolsAndRotationKeepsAddressEdit() {
        compose.runOnIdle {
            compose.activity.setContent {
                val physical = LocalDensity.current
                CompositionLocalProvider(LocalDensity provides Density(physical.density, 2f)) {
                    VoidHorizonTheme {
                        BrowserScreen(app.engine(), app.tabs(), app.bookmarks(), app.history(), app.downloads(), "test")
                    }
                }
            }
        }
        // Replacing the composition runs its initial window effect; then request test orientation.
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        compose.waitUntil(10_000) { runCatching { compose.onNodeWithTag("landscape_tools_toggle").fetchSemanticsNode() }.isSuccess }
        compose.onNodeWithTag("landscape_tools_toggle").performScrollTo().performClick()
        compose.onNodeWithTag("downloads_open").performScrollTo().assertIsDisplayed()
        compose.onNodeWithTag("landscape_tools_toggle").performScrollTo().performClick()
        compose.onNodeWithTag("address_bar").performScrollTo().performClick().performTextReplacement("typed locally")
        rotate(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        compose.onNodeWithTag("address_bar").performScrollTo().assertTextEquals("typed locally")
    }
}
