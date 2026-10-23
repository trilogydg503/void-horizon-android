package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsNotFocused
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performImeAction
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.SearchProvider
import com.voidhorizon.browser.browser.SearchSettings
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class SearchSubmissionTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp

    @Test
    fun typingStaysLocalThenGoNavigatesToDuckDuckGo() {
        val settings = app.tab().searchSettings
        val saved = settings.provider
        try {
            compose.runOnIdle { settings.select(SearchProvider.DUCKDUCKGO) }
            compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
            val before = app.tab().url
            val bar = compose.onNodeWithTag("address_bar")
            bar.performClick().performTextReplacement("void horizon browser")
            compose.waitForIdle()
            assertEquals(before, app.tab().url)
            bar.performImeAction()
            compose.waitForIdle()
            bar.assertIsNotFocused()
            assertNull(app.tab().notice)
            // The typed target is visible immediately; later site redirects may change it.
            org.junit.Assert.assertTrue(app.tab().url.startsWith("https://duckduckgo.com/"))
        } finally {
            compose.runOnIdle { settings.select(saved) }
        }
    }

    @Test
    fun bug006SeparateNetworkInputNeverChangesThePage() {
        loadFixture()
        val bar = compose.onNodeWithTag("address_bar")
        for ((input, network) in listOf(
            "https://abc.onion/a b" to AddressResult.Network.TOR,
            "abc.onion." to AddressResult.Network.TOR,
            "https://abc%2ei2p/" to AddressResult.Network.I2P,
        )) {
            val before = app.tab().url
            bar.performClick()
            bar.performTextReplacement(input)
            bar.performImeAction()
            compose.waitForIdle()
            assertEquals(TabNotice.SeparateNetwork(network), app.tab().notice)
            assertEquals(before, app.tab().url)
        }
    }

    @Test
    fun providerControlPersistsWithoutNavigating() {
        loadFixture()
        val settings = app.tab().searchSettings
        val saved = settings.provider
        try {
            val before = app.tab().url
            compose.onNodeWithTag("search_settings").performClick()
            compose.onNodeWithTag("search_NONE").performClick()
            compose.waitForIdle()
            assertEquals(SearchProvider.NONE, settings.provider)
            assertEquals(SearchProvider.NONE, SearchSettings(compose.activity).provider)
            assertEquals(before, app.tab().url)
        } finally {
            compose.runOnIdle { settings.select(saved) }
        }
    }

    private fun loadFixture() {
        // Start on a stable local page rather than racing a prior test's remote-site redirect.
        compose.runOnIdle { app.tab().submit("localhost:8711/cold.html?run=searchprivacy") }
        try {
            compose.waitUntil(30_000) {
                app.tab().url.contains("localhost:8711/cold.html") && !app.tab().loading && app.tab().title.isNotEmpty()
            }
        } catch (failure: Throwable) {
            // No page address, title text, cookies or personal content in diagnostics.
            compose.runOnIdle {
                android.util.Log.w("VHSearchFixture", "BUG-035: fixture=" +
                    app.tab().url.contains("localhost:8711/cold.html") +
                    " loading=" + app.tab().loading + " titleLength=" + app.tab().title.length +
                    " navigationAllowed=" + app.engine().navigationAllowed +
                    " notice=" + app.tab().notice?.javaClass?.simpleName)
            }
            throw failure
        }
    }

    @Test
    fun searchOptionsDismissTheAddressKeyboard() {
        org.junit.Assume.assumeTrue(android.os.Build.VERSION.SDK_INT >= 30)
        compose.onNodeWithTag("address_bar").performClick()
        compose.waitUntil(10_000) {
            compose.activity.window.decorView.rootWindowInsets?.isVisible(android.view.WindowInsets.Type.ime()) == true
        }
        compose.onNodeWithTag("search_settings").performClick()
        compose.waitUntil(10_000) {
            compose.activity.window.decorView.rootWindowInsets?.isVisible(android.view.WindowInsets.Type.ime()) == false
        }
        compose.onNodeWithTag("search_DUCKDUCKGO").assertExists()
        compose.onNodeWithTag("search_NONE").assertExists()
        compose.onNodeWithTag("search_NONE").assertIsNotFocused()
    }
}
