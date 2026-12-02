package com.voidhorizon.browser

import androidx.compose.ui.test.SemanticsNodeInteraction
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performScrollToNode
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.shield.InspectedRequest
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Slice 8: the request inspector. The fixture server is the evidence that opening it never
 * reloads a page and that rows marked Blocked never arrived (verify_request_inspector.py).
 * cold.html loads blocked and allowed third-party script, image, frame, fetch and XHR.
 */
@RunWith(AndroidJUnit4::class)
class RequestInspectorTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val inspector get() = app.engine().protection.inspector
    private val owned = mutableListOf<BrowserTab>()

    @Before fun setUp() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tabs().newTab()?.let { owned += it } }
    }

    @After fun tearDown() {
        compose.runOnIdle {
            inspector.close()
            owned.forEach { app.tabs().close(it) }
        }
    }

    private fun load(run: String) {
        compose.runOnIdle { app.tab().submit("http://localhost:8711/cold.html?run=$run") }
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == "Cold load" &&
            app.tab().protection.state?.url?.endsWith("run=$run") == true }
    }

    /** The sheet is one lazy list: bring the item into view first (landscape has little room). */
    private fun node(tag: String): SemanticsNodeInteraction {
        compose.onNodeWithTag("inspector_sheet").performScrollToNode(hasTestTag(tag))
        return compose.onNodeWithTag(tag)
    }

    private fun openInspector() {
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("inspector_open").performScrollTo().performClick()
        compose.waitUntil(10_000) { inspector.tabId != null }
        compose.onNodeWithTag("inspector_sheet").assertExists()
    }

    private fun has(action: String, type: String, target: String, party: String) =
        inspector.entries.any { it.action == action && it.type == type && it.target == target && it.party == party }

    /** Only a scheme with a site or a generic label: no port, path, query or run marker. */
    private fun redacted(entries: List<InspectedRequest>) = entries.all {
        it.target.matches(Regex("(https?|wss?)(://[a-z0-9.-]+| · [A-Za-z ]+)|data|blob|other scheme|unreadable address")) &&
            !it.target.contains("insp") && !it.target.contains("87")
    }

    @Test
    fun showsRedactedDecisionsOnlyWhileOpenAndNeverReloads() {
        load("insp-cold")
        openInspector()
        // Opening alone never reloads: the server audit sees one document before Reload page.
        Thread.sleep(1_500)
        assertTrue(inspector.entries.none { it.type == "main_frame" })

        node("inspector_reload").performClick()
        compose.waitUntil(30_000) {
            has("allowed", "main_frame", "http · local name", "first") &&
                has("blocked", "script", "http · IP address", "third") &&
                has("allowed", "script", "http · IP address", "third") &&
                has("blocked", "image", "http · IP address", "third") &&
                has("allowed", "image", "http · IP address", "third") &&
                has("blocked", "sub_frame", "http · IP address", "third") &&
                has("blocked", "xmlhttprequest", "http · IP address", "third")
        }
        assertTrue(inspector.entries.toString(), redacted(inspector.entries))
        node("inspector_counts").assertTextContains("Older, discarded: 0", substring = true)
        node("inspector_row_0").assertExists()

        // Pause: Shield keeps blocking, nothing is recorded.
        node("inspector_pause").performClick()
        compose.waitUntil(5_000) { inspector.paused }
        node("inspector_paused").assertExists()
        val kept = inspector.entries.size
        compose.runOnIdle { app.tab().submit("http://localhost:8711/cold.html?run=insp-paused") }
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().protection.state?.url?.endsWith("run=insp-paused") == true }
        Thread.sleep(1_500)
        assertEquals(kept, inspector.entries.size)

        // Clear keeps the pause state; Resume records again.
        node("inspector_clear").performClick()
        compose.waitUntil(5_000) { inspector.entries.isEmpty() }
        assertTrue(inspector.paused)
        node("inspector_empty").assertExists()
        node("inspector_pause").performClick()
        compose.waitUntil(5_000) { !inspector.paused }
        node("inspector_reload").performClick()
        compose.waitUntil(30_000) { has("blocked", "script", "http · IP address", "third") }

        // Close clears everything; a later load is not recorded.
        node("inspector_close").performClick()
        compose.waitUntil(5_000) { inspector.tabId == null }
        assertTrue(inspector.entries.isEmpty())
        load("insp-closed")
        Thread.sleep(1_500)
        assertNull(inspector.tabId)
        assertTrue(inspector.entries.isEmpty())
    }

    @Test
    fun switchingTabsAndPrivateTabsEndTheInspection() {
        load("insp-switch")
        openInspector()
        compose.runOnIdle { app.tabs().newTab()?.let { owned += it } }
        compose.waitUntil(5_000) { inspector.tabId == null }
        assertTrue(inspector.entries.isEmpty())
        compose.onNodeWithTag("inspector_sheet").assertDoesNotExist()

        // Private tab: recorded only in memory while open; closing the tab clears it.
        compose.runOnIdle { app.tabs().newTab(privateMode = true)?.let { owned += it } }
        assertTrue(app.tab().isPrivate)
        load("insp-private")
        openInspector()
        node("inspector_reload").performClick()
        // Every allowed sub-resource the server audit counts must have been requested before the tab closes.
        compose.waitUntil(30_000) {
            has("blocked", "script", "http · IP address", "third") &&
                has("allowed", "script", "http · IP address", "third") &&
                has("allowed", "image", "http · IP address", "third") &&
                has("allowed", "sub_frame", "http · IP address", "third") &&
                has("allowed", "xmlhttprequest", "http · IP address", "third")
        }
        compose.runOnIdle { owned.removeAt(owned.lastIndex).let { app.tabs().close(it) } }
        compose.waitUntil(5_000) { inspector.tabId == null }
        assertTrue(inspector.entries.isEmpty())
    }
}
