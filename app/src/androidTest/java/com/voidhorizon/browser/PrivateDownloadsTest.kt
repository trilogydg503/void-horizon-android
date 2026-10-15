package com.voidhorizon.browser

import android.net.Uri
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * BUG-047: a private download's name belongs to the private session. Fixture:
 * shield_fixture_server.py (8711). Deletes exactly the files it saved.
 */
@RunWith(AndroidJUnit4::class)
class PrivateDownloadsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()
    private val owned = mutableListOf<BrowserTab>()
    private val saved = mutableListOf<Uri>()
    private var beforeIds = emptySet<String>()

    @Before fun snapshot() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet() }
    }

    @After fun cleanup() {
        DownloadTestCleanup.after(app.downloads(), beforeIds)
        // Forgotten private items are no longer in the list the shared cleanup walks.
        val resolver = InstrumentationRegistry.getInstrumentation().targetContext.contentResolver
        saved.forEach { resolver.delete(it, null, null) }
        compose.runOnIdle { owned.toList().forEach { tabs.close(it) } }
    }

    private fun new(privateMode: Boolean): BrowserTab = compose.runOnIdle {
        tabs.newTab(privateMode)!!.also { owned += it }
    }

    private fun offerIn(tab: BrowserTab, run: String) {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle {
            tabs.select(tab)
            tab.submit("localhost:8711/download/report.txt?run=$run")
        }
        compose.waitUntil(20_000) { app.downloads().pending != null }
    }

    private fun nameShown(): Int =
        compose.onAllNodesWithText("report.txt", substring = true, useUnmergedTree = true).fetchSemanticsNodes().size

    @Test fun privateDownloadShowsOnlyInPrivateTabsAndIsForgottenAfterTheLastCloses() {
        val normal = new(false)
        val private = new(true)
        offerIn(private, "dlprivate")
        assertTrue(app.downloads().pending!!.isPrivate)
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(20_000) { app.downloads().items.firstOrNull()?.state == DownloadItem.State.DONE }
        val item = compose.runOnIdle { app.downloads().items.first() }
        assertTrue(item.isPrivate)
        item.uri?.let { saved += it }
        compose.onNodeWithTag("download_status").assertIsDisplayed()

        compose.runOnIdle { tabs.select(normal) }
        compose.waitForIdle()
        assertEquals("private download name shown in a normal tab", 0, nameShown())

        compose.runOnIdle { tabs.close(private); owned.remove(private) }
        compose.waitForIdle()
        assertTrue("finished private item kept after the last private tab closed",
            compose.runOnIdle { app.downloads().items.none { it.id == item.id } })
        assertTrue(compose.runOnIdle { app.downloads().ledger.records.none { it.id == item.id } })

        val fresh = new(true)
        compose.runOnIdle { tabs.select(fresh) }
        compose.waitForIdle()
        assertEquals("previous private session's download shown in a new private tab", 0, nameShown())
    }

    @Test fun pendingPrivateOfferIsDeclinedWhenTheLastPrivateTabCloses() {
        new(false)
        val private = new(true)
        val before = compose.runOnIdle { app.downloads().items.size }
        offerIn(private, "dlprivatepending")
        compose.runOnIdle { tabs.close(private); owned.remove(private) }
        compose.waitForIdle()
        assertNull("private offer outlived its session", compose.runOnIdle { app.downloads().pending })
        assertEquals(before, compose.runOnIdle { app.downloads().items.size })
        compose.onAllNodesWithText("report.txt", substring = true, useUnmergedTree = true).assertCountEquals(0)
    }
}
