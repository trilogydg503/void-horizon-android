package com.voidhorizon.browser

import android.content.pm.ActivityInfo
import android.content.res.Configuration
import android.os.SystemClock
import androidx.compose.ui.test.assertHasClickAction
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/** Owner request 2026-10-23: portrait keeps reading space with tools behind Tools ▾. Activity rotation only. */
@RunWith(AndroidJUnit4::class)
class PortraitToolsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val density get() = compose.activity.resources.displayMetrics.density
    private lateinit var tab: BrowserTab
    private var policy = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
    private var orientation = Configuration.ORIENTATION_PORTRAIT
    private val tools = listOf("tools_shield_details", "search_settings", "bookmark_toggle", "bookmarks_open",
        "history_open", "permissions_open", "find_open", "downloads_open")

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
        rotate(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        compose.waitUntil(30_000) { app.engine().navigationAllowed }
    }

    @After fun cleanup() {
        compose.runOnIdle { if (::tab.isInitialized) app.tabs().close(tab) }
        rotate(if (orientation == Configuration.ORIENTATION_LANDSCAPE)
            ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE else ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        compose.runOnIdle { compose.activity.requestedOrientation = policy }
    }

    private fun chromeDp() = compose.onNodeWithTag("browser_chrome").fetchSemanticsNode().boundsInRoot.height / density

    @Test fun portraitStartsCollapsedAndShieldStatusOpensDetails() {
        for (tag in tools) compose.onNodeWithTag(tag).assertDoesNotExist()
        // Toolbar plus the one-line Shield row; before this change portrait chrome was ~250dp.
        assertTrue("Portrait chrome height=${chromeDp()}dp", chromeDp() <= 132f)
        compose.onNodeWithTag("shield_status", useUnmergedTree = true).assertIsDisplayed()
        SystemClock.sleep(650) // Capture after Android's rotation/window animation settles.
        FailureCapture.capture("portrait-tools-collapsed", compose, compose.activity)
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_panel_close").performClick()
    }

    @Test fun toolsListsShieldDetailsAndEveryToolAndBackCollapsesIt() {
        val collapsed = chromeDp()
        compose.onNodeWithTag("tools_toggle").performClick()
        for (tag in tools) compose.onNodeWithTag(tag).assertIsDisplayed().assertHasClickAction()
        assertTrue("Expanded tools add rows", chromeDp() > collapsed)
        FailureCapture.capture("portrait-tools-open", compose, compose.activity)
        compose.onNodeWithTag("tools_shield_details").performClick()
        compose.onNodeWithTag("shield_panel_close").performClick()
        compose.onNodeWithTag("search_settings").assertIsDisplayed()
        // Back hides Tools before it would leave the page.
        InstrumentationRegistry.getInstrumentation().runOnMainSync { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.waitForIdle()
        for (tag in tools) compose.onNodeWithTag(tag).assertDoesNotExist()
        assertEquals(collapsed, chromeDp(), 1f)
    }

    @Test fun toolsStateAndPortraitSpaceSurviveRotation() {
        compose.onNodeWithTag("tools_toggle").performClick()
        rotate(ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE)
        rotate(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT)
        compose.onNodeWithTag("downloads_open").assertIsDisplayed()
        compose.onNodeWithTag("tools_toggle").performClick()
        compose.onNodeWithTag("search_settings").assertDoesNotExist()
        assertTrue("Portrait chrome height=${chromeDp()}dp", chromeDp() <= 132f)
    }
}
