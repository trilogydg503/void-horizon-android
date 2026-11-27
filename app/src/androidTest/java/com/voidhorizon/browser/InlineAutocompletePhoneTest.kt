package com.voidhorizon.browser

import android.view.KeyEvent
import android.view.inputmethod.EditorInfo
import android.view.inputmethod.InputConnection
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.assertIsNotFocused
import androidx.compose.ui.test.hasContentDescription
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performImeAction
import androidx.compose.ui.text.TextRange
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
 * Inline address completion (owner request 2026-11-26). Keys go through the address field's
 * real InputConnection, as a keyboard sends them: committed characters, and a Gboard-style
 * composing word that is rewritten on every key. verify_inline_autocomplete.py checks at the
 * server that typing and completing load nothing; only Go does.
 */
@RunWith(AndroidJUnit4::class)
class InlineAutocompletePhoneTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private lateinit var settings: SearchSettings
    private var savedProvider = SearchProvider.DUCKDUCKGO
    private var savedSuggestions = true
    private var savedInline = true
    private val page = "localhost:8711/history/page.html?run="

    @Before fun setUp() {
        settings = app.tab().searchSettings
        savedProvider = settings.provider
        savedSuggestions = settings.suggestions
        savedInline = settings.inlineCompletion
        compose.runOnIdle {
            settings.enableSuggestions(true)
            settings.enableInlineCompletion(true)
        }
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tabs().newTab()?.let { owned += it } }
    }

    @After fun tearDown() {
        compose.runOnIdle {
            settings.select(savedProvider)
            settings.enableSuggestions(savedSuggestions)
            settings.enableInlineCompletion(savedInline)
            owned.forEach { app.tabs().close(it) }
        }
    }

    private fun load(run: String) {
        compose.runOnIdle { app.tab().submit(page + run) }
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == "history $run" }
    }

    private val bar get() = compose.onNodeWithTag("address_bar")
    private fun shown() = bar.fetchSemanticsNode().config[SemanticsProperties.EditableText].text
    private fun selection() = bar.fetchSemanticsNode().config[SemanticsProperties.TextSelectionRange]

    /**
     * Sends keyboard input through the focused field's own InputConnection. It waits for idle
     * first, as a person does: a key sent in the same frame as the focusing tap would reach the
     * field before its select-all (BUG-014) is applied.
     */
    private fun ime(action: (InputConnection) -> Unit) {
        compose.waitForIdle()
        compose.runOnUiThread {
            val view = compose.activity.window.decorView.findFocus() ?: error("no focused view")
            action(view.onCreateInputConnection(EditorInfo()) ?: error("no input connection"))
        }
        compose.waitForIdle()
    }

    /** One committed character per key, as many keyboards and hardware keys do. */
    private fun commitType(text: String) = text.forEach { c -> ime { it.commitText(c.toString(), 1) } }

    /** Gboard style: the whole address stays one composing word, rewritten on every key. */
    private fun composeType(text: String) {
        for (i in text.indices) {
            ime { ic ->
                ic.beginBatchEdit()
                if (i > 0) ic.setComposingRegion(0, i)
                ic.setComposingText(text.substring(0, i + 1), 1)
                ic.endBatchEdit()
            }
        }
        ime { it.finishComposingText() }
    }

    @Test
    fun typingCompletesTheAddressAndGoOpensIt() {
        load("ia-seed")
        load("ia-away")
        val away = app.tab().url

        bar.performClick()
        commitType(page + "ia-s")
        assertEquals(page + "ia-seed", shown())
        assertEquals(TextRange((page + "ia-s").length, (page + "ia-seed").length), selection())
        // The rows follow what was typed, so the completed page is still offered as a row.
        compose.onNode(hasContentDescription("Open http://${page}ia-seed")).assertExists()
        // Typing and completing loaded nothing.
        Thread.sleep(2_000)
        assertEquals(away, app.tab().url)

        bar.performImeAction()
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == "history ia-seed" }
        assertEquals("http://${page}ia-seed", app.tab().url)
    }

    @Test
    fun composingKeyboardsBackspaceAndPasteBehave() {
        load("ia-gboard")

        // Gboard-style composing: the tail is replaced, never left behind or doubled.
        bar.performClick()
        composeType(page + "ia-g")
        assertEquals(page + "ia-gboard", shown())
        assertEquals(TextRange((page + "ia-g").length, (page + "ia-gboard").length), selection())

        // Backspace removes only the highlight and does not bring it back; Go opens what was typed.
        ime { ic ->
            ic.sendKeyEvent(KeyEvent(KeyEvent.ACTION_DOWN, KeyEvent.KEYCODE_DEL))
            ic.sendKeyEvent(KeyEvent(KeyEvent.ACTION_UP, KeyEvent.KEYCODE_DEL))
        }
        assertEquals(page + "ia-g", shown())
        bar.performImeAction()
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == "history ia-g" }
        assertEquals("http://${page}ia-g", app.tab().url)

        // A paste is taken as it is, never completed.
        bar.performClick()
        ime { it.commitText(page + "ia-gb", 1) }
        assertEquals(page + "ia-gb", shown())
        assertEquals("http://${page}ia-g", app.tab().url)
    }

    @Test
    fun theSwitchAndPrivateTabsNeverComplete() {
        load("ia-seed3")

        // Search options switch: off, saved, and nothing completes.
        compose.openTool("search_settings")
        compose.onNodeWithTag("search_inline").performClick()
        compose.waitForIdle()
        assertFalse(settings.inlineCompletion)
        assertFalse(SearchSettings(compose.activity).inlineCompletion)
        compose.onNodeWithTag("search_${settings.provider.name}").performClick() // closes the dialog
        compose.waitForIdle()
        bar.performClick()
        commitType(page + "ia-seed")
        assertEquals(page + "ia-seed", shown())

        // Back on: private tabs still never complete, even from normal history. The Tabs
        // button releases the address field, as a person's tap does.
        compose.runOnIdle { settings.enableInlineCompletion(true) }
        val normal = app.tab()
        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_new_private").performClick()
        compose.waitForIdle()
        val private = app.tab().also { owned += it }
        assertTrue(private.isPrivate)
        bar.assertIsNotFocused()
        bar.performClick()
        commitType(page + "ia-seed")
        assertEquals(page + "ia-seed", shown())
        // Search options also releases the field; its provider button closes the dialog.
        compose.openTool("search_settings")
        compose.onNodeWithTag("search_${settings.provider.name}").performClick()
        compose.waitForIdle()
        compose.runOnIdle { owned.remove(private); app.tabs().close(private); app.tabs().select(normal) }
        compose.waitForIdle()
        assertFalse(app.tab().isPrivate)

        // Control: the same keys in a normal tab with the switch on complete.
        bar.assertIsNotFocused()
        bar.performClick()
        commitType(page + "ia-seed")
        assertEquals(page + "ia-seed3", shown())
        assertTrue(SearchSettings(compose.activity).inlineCompletion)
    }
}
