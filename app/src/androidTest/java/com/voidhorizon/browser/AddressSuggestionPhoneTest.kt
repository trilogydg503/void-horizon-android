package com.voidhorizon.browser

import androidx.compose.ui.test.SemanticsMatcher
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.SearchProvider
import com.voidhorizon.browser.browser.SearchSettings
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Slice 5: local address-bar suggestions. The server log is the evidence that typing sends
 * nothing (verify_address_suggestions.py): every run marker below is typed but only the seed
 * pages are ever loaded, once to seed and once from a tapped suggestion.
 */
@RunWith(AndroidJUnit4::class)
class AddressSuggestionPhoneTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private lateinit var settings: SearchSettings
    private var savedProvider = SearchProvider.DUCKDUCKGO
    private var savedSuggestions = true

    @Before fun setUp() {
        settings = app.tab().searchSettings
        savedProvider = settings.provider
        savedSuggestions = settings.suggestions
        compose.runOnIdle { settings.enableSuggestions(true) }
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tabs().newTab()?.let { owned += it } }
    }

    @After fun tearDown() {
        compose.runOnIdle {
            settings.select(savedProvider)
            settings.enableSuggestions(savedSuggestions)
            owned.forEach { app.tabs().close(it) }
        }
    }

    private fun load(address: String, title: String) {
        compose.runOnIdle { app.tab().submit(address) }
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == title }
    }

    private fun type(text: String) {
        compose.onNodeWithTag("address_bar").performClick().performTextReplacement(text)
        compose.waitForIdle()
    }

    private fun rows() = compose.onAllNodesWithTag("address_suggestions")

    private fun row(description: String) =
        compose.onNode(SemanticsMatcher("suggestion row") { node ->
            node.config.getOrElseNullable(androidx.compose.ui.semantics.SemanticsProperties.TestTag) { null }
                ?.startsWith("suggestion_") == true
        }.and(hasContentDescription(description)))

    @Test
    fun suggestionsComeFromHistorySiteFirstAndOpenOnlyWhenTapped() {
        val seed = "http://localhost:8711/history/page.html?run=sg-seed"
        load("localhost:8711/history/page.html?run=sg-seed", "history sg-seed")
        load("localhost:8711/history/page.html?run=sg-away", "history sg-away")
        val away = app.tab().url

        // A full address that matches nothing: no rows, no load.
        type("localhost:8711/history/page.html?run=sg-typed")
        rows().assertCountEquals(0)

        // Site first: before the path only the site root is offered.
        type("localhost:87")
        row("Open http://localhost:8711").assertExists()

        // Past the host: the visited page.
        type("localhost:8711/history/page.html?run=sg-s")
        row("Open http://localhost:8711/history/page.html?run=sg-seed").assertExists()
        // Typing changed nothing yet.
        compose.waitForIdle()
        Thread.sleep(2_000)
        assertEquals(away, app.tab().url)

        row("Open http://localhost:8711/history/page.html?run=sg-seed").performClick()
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == "history sg-seed" }
        assertEquals(seed, app.tab().url)
        rows().assertCountEquals(0)
    }

    @Test
    fun privateTabsTheSwitchAndClearedHistoryShowNoSuggestions() {
        load("localhost:8711/history/page.html?run=sg-seed2", "history sg-seed2")
        type("localhost:8711/history/page.html?run=sg-seed")
        row("Open http://localhost:8711/history/page.html?run=sg-seed2").assertExists()

        // Private tabs never suggest, even from normal history.
        compose.runOnIdle { app.tabs().newTab(privateMode = true)?.let { owned += it } }
        assertTrue(app.tab().isPrivate)
        type("localhost:8711/history/page.html?run=sg-private")
        rows().assertCountEquals(0)
        compose.runOnIdle { owned.removeAt(owned.lastIndex).let { app.tabs().close(it) } }
        assertFalse(app.tab().isPrivate)

        // The switch in Search options turns them off and is saved.
        compose.openTool("search_settings")
        compose.onNodeWithTag("search_suggestions").performClick()
        compose.waitForIdle()
        assertFalse(settings.suggestions)
        assertFalse(SearchSettings(compose.activity).suggestions)
        compose.onNodeWithTag("search_BING").performClick()
        compose.waitForIdle()
        assertEquals(SearchProvider.BING, SearchSettings(compose.activity).provider)
        type("localhost:8711/history/page.html?run=sg-off")
        rows().assertCountEquals(0)

        // Back on: a removed history entry is gone from the suggestions at once.
        compose.runOnIdle { settings.enableSuggestions(true) }
        type("localhost:8711/history/page.html?run=sg-seed")
        row("Open http://localhost:8711/history/page.html?run=sg-seed2").assertExists()
        compose.runOnIdle {
            app.history().entries.filter { it.url.endsWith("run=sg-seed2") }.forEach { app.history().remove(it.id) }
        }
        type("localhost:8711/history/page.html?run=sg-seed2x")
        type("localhost:8711/history/page.html?run=sg-seed")
        compose.onNode(hasContentDescription("Open http://localhost:8711/history/page.html?run=sg-seed2")).assertDoesNotExist()
    }
}
