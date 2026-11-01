package com.voidhorizon.browser

import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.requiredSize
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFontFamilyResolver
import androidx.compose.ui.text.font.createFontFamilyResolver
import androidx.compose.runtime.remember
import androidx.compose.ui.test.hasScrollToIndexAction
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.performScrollToNode
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.test.assertIsNotSelected
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsFocused
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performTextReplacement
import androidx.compose.ui.unit.Density
import androidx.compose.ui.unit.dp
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.ui.BrowserScreen
import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import org.junit.After
import org.junit.Assert.assertTrue
import org.junit.Assert.assertSame
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import android.content.pm.ActivityInfo
import android.content.res.Configuration
import android.view.View
import android.view.ViewGroup
import android.os.SystemClock
import androidx.lifecycle.Lifecycle
import org.mozilla.geckoview.GeckoView

/** App-only size/font overrides: never changes the phone's display, font or accessibility settings. */
@RunWith(AndroidJUnit4::class)
class AccessibilityLayoutTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private var width by mutableStateOf(390.dp)
    private var height by mutableStateOf(700.dp)
    private var fontScale by mutableStateOf(1f)
    private var fontWeightAdjustment by mutableStateOf(0)
    private val density get() = compose.activity.resources.displayMetrics.density
    private var renderGeneration = 0

    @Before fun setup() {
        compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
    }

    @After fun cleanup() {
        compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } }
    }

    private fun render(w: Int, h: Int, scale: Float, weight: Int = 0) {
        // A queued Activity resume is outside Compose's idle contract (BUG-045/101).
        compose.waitUntil(10_000) {
            compose.runOnUiThread {
                compose.activity.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED) &&
                    compose.activity.window.decorView.isAttachedToWindow
            }
        }
        val fixtureTag = "a11y_fixture_${++renderGeneration}"
        compose.runOnIdle {
            width = w.dp; height = h.dp; fontScale = scale; fontWeightAdjustment = weight
            compose.activity.setContent {
                val physical = LocalDensity.current
                // A density override alone inherits the host's font-weight resolver. Build a
                // resolver from an app-only configuration; never change the phone's settings.
                val resolver = remember(fontWeightAdjustment) {
                    val config = Configuration(compose.activity.resources.configuration)
                    if (android.os.Build.VERSION.SDK_INT >= 31) config.fontWeightAdjustment = fontWeightAdjustment
                    createFontFamilyResolver(compose.activity.createConfigurationContext(config))
                }
                CompositionLocalProvider(
                    LocalDensity provides Density(physical.density, fontScale),
                    LocalFontFamilyResolver provides resolver,
                ) {
                    VoidHorizonTheme {
                        Box(Modifier.requiredSize(width, height).testTag(fixtureTag)) {
                            BrowserScreen(app.engine(), app.tabs(), app.bookmarks(), app.history(), app.downloads(), "test")
                        }
                    }
                }
            }
        }
        // setContent replaces an existing tree; idle alone can finish before the new root registers.
        try {
            compose.waitUntil(10_000) {
                runCatching { compose.onNodeWithTag(fixtureTag).fetchSemanticsNode() }.isSuccess
            }
        } catch (error: Throwable) {
            val state = compose.runOnUiThread {
                "lifecycle=${compose.activity.lifecycle.currentState} focus=${compose.activity.window.decorView.hasWindowFocus()} " +
                    "attached=${compose.activity.window.decorView.isAttachedToWindow} tag=$fixtureTag"
            }
            FailureCapture.capture("a11y-root-readiness", compose, compose.activity)
            throw AssertionError("Replacement fixture unavailable: $state", error)
        }
        compose.waitForIdle()
        // Geometry fixtures start without the previous Activity's keyboard transition.
        compose.runOnIdle {
            androidx.core.view.WindowCompat.getInsetsController(compose.activity.window,
                compose.activity.window.decorView).hide(androidx.core.view.WindowInsetsCompat.Type.ime())
        }
        compose.waitUntil(5_000) {
            compose.runOnIdle {
                val insets = androidx.core.view.ViewCompat.getRootWindowInsets(compose.activity.window.decorView)
                insets != null && insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.ime()).bottom == 0
            }
        }
    }

    @Test fun bug042AddressKeepsUsableWidthWithNarrowLargeText() {
        render(280, 700, 2f)
        val field = compose.onNodeWithTag("address_bar").fetchSemanticsNode().boundsInRoot
        assertTrue("Address field must retain at least 180dp, got ${field.width / density}", field.width / density >= 180f)
    }

    @Test fun bug042FindQueryKeepsUsableWidthWithNarrowLargeText() {
        // Find's UI is enabled only for a started page, not a session's initial blank callback.
        load("a11yfindgeometry")
        render(280, 700, 2f)
        compose.runOnIdle { app.tab().find.show() }
        compose.waitForIdle()
        val field = compose.onNodeWithTag("find_field").fetchSemanticsNode().boundsInRoot
        assertTrue("Find field must retain at least 240dp, got ${field.width / density}", field.width / density >= 240f)
    }

    @Test fun bug092NarrowGeometryWithRegularAndBoldText() {
        load("a11yboldgeometry")
        for (weight in listOf(0, 300)) {
            render(280, 700, 2f, weight)
            val address = compose.onNodeWithTag("address_bar").performScrollTo().fetchSemanticsNode()
            val addressWidth = compose.runOnIdle { address.size.width / density }
            assertTrue("weight=$weight measured address=$addressWidth", addressWidth >= 180f)
            compose.runOnIdle { app.tab().find.show() }
            compose.waitForIdle()
            val find = compose.onNodeWithTag("find_field").performScrollTo().fetchSemanticsNode()
            val findWidths = compose.runOnIdle { (find.size.width / density) to (find.boundsInRoot.width / density) }
            assertTrue("weight=$weight measured find=${findWidths.first} visible=${findWidths.second}",
                findWidths.first >= 240f)
            compose.runOnIdle { app.tab().find.close() }
        }
    }

    private fun scrollToTab(index: Int) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasTestTag("tab_row_$index"))
    }

    @Test fun bug043TabSwitcherExposesTheSelectedTab() {
        val first = app.tab()
        val second = compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        compose.onNodeWithTag("tabs_open").performClick()
        val firstIndex = app.tabs().tabs.indexOf(first)
        val secondIndex = app.tabs().tabs.indexOf(second)
        scrollToTab(secondIndex)
        compose.onNodeWithTag("tab_row_$secondIndex").assertIsSelected()
        scrollToTab(firstIndex)
        compose.onNodeWithTag("tab_row_$firstIndex").assertIsNotSelected()
        compose.onNodeWithTag("tab_row_$firstIndex").performClick()
        compose.onNodeWithTag("tabs_open").performClick()
        scrollToTab(firstIndex)
        compose.onNodeWithTag("tab_row_$firstIndex").assertIsSelected()
        scrollToTab(secondIndex)
        compose.onNodeWithTag("tab_row_$secondIndex").assertIsNotSelected()
    }

    @Test fun shortWindowRetainsPageSpaceAndEveryToolIsReachable() {
        render(280, 360, 2f)
        val chrome = compose.onNodeWithTag("browser_chrome").fetchSemanticsNode().boundsInRoot
        val page = compose.onNodeWithTag("browser_page").fetchSemanticsNode().boundsInRoot
        assertTrue("At least a third of usable height remains for the page", page.height / (page.height + chrome.height) >= 0.34f)
        compose.onNodeWithTag("tools_toggle").performScrollTo().performClick()
        for (tag in listOf("search_settings", "page_display_open", "bookmark_toggle", "bookmarks_open", "history_open",
            "permissions_open", "find_open", "downloads_open")) {
            val node = compose.onNodeWithTag(tag).performScrollTo().assertIsDisplayed().fetchSemanticsNode()
            // boundsInRoot is clipped by the scroll viewport; size is the measured layout.
            assertTrue("$tag measured height=${node.size.height / density}dp, visible=${node.boundsInRoot.height / density}dp",
                node.size.height / density >= 47.5f)
            assertTrue("$tag measured width=${node.size.width / density}dp", node.size.width / density >= 47.5f)
        }
        compose.onNodeWithTag("newtab_version").performScrollTo().assertIsDisplayed()
        FailureCapture.capture("a11y-narrow-tools", compose, compose.activity)
    }

    /**
     * BUG-045: a root counts only while its Activity is RESUMED; waitForIdle does not wait for
     * a resume. The old sequence fails exactly as the historical run did; render() waits it out.
     */
    @Test fun bug045RenderWaitsForAPausedActivityToResume() {
        val scenario = compose.activityRule.scenario
        scenario.moveToState(Lifecycle.State.STARTED)
        compose.runOnIdle { compose.activity.setContent { Box(Modifier.testTag("bug045_old")) } }
        compose.waitForIdle()
        val old = runCatching { compose.onNodeWithTag("bug045_old").fetchSemanticsNode() }.exceptionOrNull()
        assertTrue("A paused Activity must expose no Compose root, got $old",
            old is IllegalStateException && old.message.orEmpty().startsWith("No compose hierarchies found"))
        val resumeAfterMs = 1_500L
        val started = SystemClock.uptimeMillis()
        val resumer = Thread {
            SystemClock.sleep(resumeAfterMs)
            scenario.moveToState(Lifecycle.State.RESUMED)
        }.apply { start() }
        render(390, 700, 1f)
        resumer.join()
        assertTrue("render() returned before the Activity resumed", SystemClock.uptimeMillis() - started >= resumeAfterMs)
        compose.onNodeWithTag("browser_chrome").assertExists()
    }

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    private fun load(run: String): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = app.tab()
        val url = "http://localhost:8711/cold.html?run=$run"
        compose.runOnIdle { tab.submit(url) }
        compose.waitUntil(20_000) { tab.url == url && !tab.loading && tab.protection.state?.url == url }
        return tab
    }

    @Test fun reflowPreservesTheAddressEditSessionAndEngineView() {
        val tab = load("a11yresize")
        render(390, 700, 1f)
        val beforeView = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        val beforeSession = tab.session
        compose.onNodeWithTag("address_bar").performClick().performTextReplacement("typed locally")
        compose.runOnIdle { width = 280.dp; fontScale = 2f; height = 500.dp }
        compose.waitForIdle()
        compose.onNodeWithTag("address_bar").performScrollTo().assertTextEquals("typed locally").assertIsFocused()
        assertSame(beforeSession, tab.session)
        assertSame(beforeView, compose.runOnIdle { view(compose.activity.window.decorView) })
        compose.runOnIdle { width = 390.dp; fontScale = 1f; height = 700.dp }
        compose.waitForIdle()
        assertSame(beforeView, compose.runOnIdle { view(compose.activity.window.decorView) })
        assertTrue(tab.url.contains("run=a11yresize"))
    }

    @Test fun realLandscapeKeepsTheSessionViewAndPageSpace() {
        val tab = load("a11yrotate")
        val beforeSession = tab.session
        val beforeView = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        val previous = compose.activity.requestedOrientation
        val originalConfiguration = compose.activity.resources.configuration.orientation
        try {
            compose.runOnIdle { compose.activity.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE }
            compose.waitUntil(10_000) { compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_LANDSCAPE }
            compose.waitForIdle()
            val chrome = compose.onNodeWithTag("browser_chrome").fetchSemanticsNode().boundsInRoot
            val page = compose.onNodeWithTag("browser_page").fetchSemanticsNode().boundsInRoot
            assertTrue(page.height / (page.height + chrome.height) >= 0.34f)
            assertSame(beforeSession, tab.session)
            assertSame(beforeView, compose.runOnIdle { view(compose.activity.window.decorView) })
            FailureCapture.capture("a11y-landscape", compose, compose.activity)
        } finally {
            // Restoring a policy (e.g. NOSENSOR/UNSPECIFIED) need not restore the starting rotation.
            compose.runOnIdle {
                compose.activity.requestedOrientation = if (originalConfiguration == Configuration.ORIENTATION_LANDSCAPE)
                    ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT
            }
            compose.waitUntil(10_000) { compose.activity.resources.configuration.orientation == originalConfiguration }
            compose.runOnIdle { compose.activity.requestedOrientation = previous }
        }
    }
}
