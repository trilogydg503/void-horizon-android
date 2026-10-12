package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotFocused
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performImeAction
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTextReplacement
import androidx.compose.ui.text.TextRange
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@RunWith(AndroidJUnit4::class)
class AddressBarTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    /** BUG-003: Go submits, releases focus and shows the typed address. */
    @Test
    fun goSubmitsReleasesFocusAndShowsTypedAddress() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val bar = compose.onNodeWithTag("address_bar")
        bar.performClick()
        bar.performTextReplacement("localhost:8711/cold.html?run=itest")
        bar.performImeAction()
        compose.waitForIdle()
        bar.assertIsNotFocused()
        assertEquals("http://localhost:8711/cold.html?run=itest", app.tab().url)
    }

    /** BUG-014: a real tap selects the whole address, so typing replaces it instead of splicing. */
    @Test
    fun bug014TapSelectsTheWholeAddress() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val address = "http://localhost:8711/cold.html?run=bug014"
        compose.runOnIdle { app.tab().submit("localhost:8711/cold.html?run=bug014") }
        compose.waitUntil(timeoutMillis = 15_000) { app.tab().url == address && !app.tab().loading }
        val bar = compose.onNodeWithTag("address_bar")
        bar.assertIsNotFocused()
        bar.performClick() // touch input at the centre of the field, as a finger tap
        compose.waitForIdle()
        assertEquals(TextRange(0, address.length), bar.fetchSemanticsNode().config[SemanticsProperties.TextSelectionRange])
        bar.performTextInput("example.org")
        compose.waitForIdle()
        assertEquals("example.org", bar.fetchSemanticsNode().config[SemanticsProperties.EditableText].text)
    }

    /** Disabled search remains local and displays an explicit notice. */
    @Test
    fun disabledSearchShowsNoticeAndSendsNothing() {
        val settings = app.tab().searchSettings
        val saved = settings.provider
        try {
            compose.runOnIdle { settings.select(com.voidhorizon.browser.browser.SearchProvider.NONE) }
            val before = app.tab().url
            val bar = compose.onNodeWithTag("address_bar")
            bar.performClick()
            bar.performTextReplacement("how to make tea")
            bar.performImeAction()
            compose.waitForIdle()
            assertEquals(TabNotice.NoSearchProvider, app.tab().notice)
            assertEquals(before, app.tab().url)
            compose.onNodeWithTag("notice").assertIsDisplayed()
        } finally {
            compose.runOnIdle { settings.select(saved) }
        }
    }

    /** .onion input gets the separate-network message, never a navigation or search. */
    @Test
    fun onionAddressGetsSeparateNetworkNotice() {
        val bar = compose.onNodeWithTag("address_bar")
        bar.performClick()
        bar.performTextReplacement("exampleonionaddress.onion")
        bar.performImeAction()
        compose.waitForIdle()
        assertEquals(TabNotice.SeparateNetwork(com.voidhorizon.browser.browser.AddressResult.Network.TOR), app.tab().notice)
    }
}
