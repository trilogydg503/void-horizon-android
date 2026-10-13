package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.HistoryStore
import com.voidhorizon.browser.ui.HistoryPanel
import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.util.UUID

/** "Clear history" through the real panel, on a throwaway store (never the owner's history). */
@RunWith(AndroidJUnit4::class)
class HistoryClearTest {

    @get:Rule
    val compose = createComposeRule()

    private val dir = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir, "history-clear-${UUID.randomUUID()}")
        .apply { mkdirs() }

    @After
    fun cleanUp() {
        dir.deleteRecursively()
    }

    @Test
    fun confirmedClearRemovesEveryEntryFromThePhone() {
        val store = HistoryStore(dir)
        listOf("a", "b", "c").forEach { store.recordVisit("https://example.com/$it") }
        compose.setContent { VoidHorizonTheme { HistoryPanel(store, tabs = null) {} } }

        compose.onNodeWithTag("history_row_2").assertExists()
        compose.onNodeWithTag("history_clear").performClick()
        compose.onNodeWithTag("history_clear_confirm").performClick()
        compose.waitForIdle()
        store.awaitWrites()

        assertTrue(store.entries.isEmpty())
        assertEquals(0, JSONObject(File(dir, HistoryStore.FILE).readText()).getJSONArray("entries").length())
        compose.onNodeWithTag("history_row_0").assertDoesNotExist()
    }
}
