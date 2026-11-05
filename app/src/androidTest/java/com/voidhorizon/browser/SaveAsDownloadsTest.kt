package com.voidhorizon.browser

import android.content.ContentValues
import android.net.Uri
import android.os.Environment
import android.provider.MediaStore
import android.provider.OpenableColumns
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsOff
import androidx.compose.ui.test.assertIsOn
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.SaveChoice
import com.voidhorizon.browser.engine.ShieldStatus
import java.io.ByteArrayInputStream
import org.junit.After
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.WebResponse

/**
 * Slice 10b: Ask where to save each file. Fixture: /download/held.bin (16 MiB, paced ~19 s;
 * shield_fixture_server.py logs how each transfer ended; audit verify_save_as.py).
 * The debug seam takes the picker request; the test answers with a MediaStore Downloads
 * document it created itself (the stand-in for the one Android's picker creates), and deletes
 * every document it created. The real picker round trip is an owner check.
 */
@RunWith(AndroidJUnit4::class)
class SaveAsDownloadsTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val downloads get() = app.downloads()
    private val resolver get() = InstrumentationRegistry.getInstrumentation().targetContext.contentResolver
    private val requests = mutableListOf<SaveChoice>()
    private val documents = mutableListOf<Uri>()
    private val owned = mutableListOf<BrowserTab>()
    private var beforeIds = emptySet<String>()
    private val expected = ByteArray(16 * 1024 * 1024) { (it % 256).toByte() }

    @Before
    fun setUp() {
        compose.runOnIdle {
            beforeIds = downloads.items.map { it.id }.toSet()
            downloads.pickerForTesting = { requests += it }
        }
    }

    @After
    fun cleanUp() {
        compose.runOnIdle {
            downloads.pickerForTesting = null
            downloads.pickerLimitMsForTesting = null
            if (downloads.choosing != null) downloads.chosen(null)
            downloads.settings.enableAskWhere(false)
        }
        DownloadTestCleanup.after(downloads, beforeIds)
        documents.forEach { runCatching { resolver.delete(it, null, null) } }
        compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } }
    }

    /** A Downloads entry this app owns, standing in for the document the picker creates. */
    private fun document(run: String): Uri {
        val values = ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, "vh-$run.bin")
            put(MediaStore.Downloads.MIME_TYPE, "application/octet-stream")
            put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
        }
        return resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values)!!.also { documents += it }
    }

    private fun exists(uri: Uri): Boolean =
        resolver.query(uri, arrayOf(MediaStore.Downloads._ID), null, null, null)?.use { it.moveToFirst() } == true

    private fun displayName(uri: Uri): String =
        resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)!!.use { it.moveToFirst(); it.getString(0) }

    private fun offer(run: String, tab: BrowserTab? = null) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle {
            tab?.let(app.tabs()::select)
            app.tab().submit("localhost:8711/download/held.bin?run=$run")
        }
        compose.waitUntil(timeoutMillis = 20_000) { downloads.pending != null }
    }

    /** Download in the prompt; the seam receives the picker request instead of Android's picker. */
    private fun acceptAndAwaitPicker(): SaveChoice {
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(timeoutMillis = 10_000) { requests.size == 1 }
        return compose.runOnIdle {
            assertTrue("no transfer starts before a place is chosen", downloads.items.none { it.id !in beforeIds })
            assertTrue(downloads.choosing === requests[0])
            requests[0]
        }
    }

    private fun latest(): DownloadItem = compose.runOnIdle { downloads.items.first { it.id !in beforeIds } }

    @Test
    fun switchIsOffByDefaultAndTogglesInDownloads() {
        compose.runOnIdle { assertFalse(downloads.settings.askWhere) }
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_ask_where").assertIsOff().performClick()
        compose.onNodeWithTag("downloads_ask_where").assertIsOn()
        compose.runOnIdle { assertTrue(downloads.settings.askWhere) }
        compose.onNodeWithTag("downloads_ask_where").performClick().assertIsOff()
        compose.runOnIdle { assertFalse(downloads.settings.askWhere) }
        compose.onNodeWithTag("downloads_close").performClick()
    }

    @Test
    fun pickedPlaceReceivesTheExactBytesAndIsListedWithoutFileActions() {
        compose.runOnIdle { downloads.settings.enableAskWhere(true) }
        offer("vhsaveas")
        compose.onNodeWithTag("download_where").assertTextContains("Android asks where", substring = true)
        val request = acceptAndAwaitPicker()
        assertEquals("held.bin", request.name)
        assertEquals("application/octet-stream", request.mime)
        assertFalse(request.isPrivate)
        val target = document("vhsaveas")
        compose.runOnIdle { downloads.chosen(target) }
        compose.waitUntil(timeoutMillis = 60_000) { latest().state != DownloadItem.State.RUNNING }
        val item = latest()
        assertEquals(DownloadItem.State.DONE, item.state)
        assertTrue(item.chosenPlace)
        assertEquals(target, item.uri)
        assertArrayEquals(expected, resolver.openInputStream(target)!!.use { it.readBytes() })
        compose.onNodeWithText("Saved where you chose: held.bin", substring = true).assertIsDisplayed()
        val record = compose.runOnIdle { downloads.ledger.records.first { it.id == item.id } }
        assertEquals(displayName(target), record.name)
        assertEquals(expected.size.toLong(), record.bytes)
        assertNull("no Open/Delete for a picked document", record.fileId)
    }

    @Test
    fun cancelInThePickerSavesNothingAndListsNothing() {
        compose.runOnIdle { downloads.settings.enableAskWhere(true) }
        val records = compose.runOnIdle { downloads.ledger.records.size }
        offer("vhsaveascancel")
        acceptAndAwaitPicker()
        compose.runOnIdle { downloads.chosen(null) }
        compose.runOnIdle {
            assertNull(downloads.choosing)
            assertNull(downloads.pending)
            assertTrue(downloads.items.none { it.id !in beforeIds })
            assertEquals(records, downloads.ledger.records.size)
        }
    }

    @Test
    fun pickerTimeLimitDropsTheDownloadAndALateAnswerLeavesNoDocument() {
        compose.runOnIdle {
            downloads.settings.enableAskWhere(true)
            // Longer than the fixture's 19 s: an unread response must stay held (audit: aborted, < 16 MiB).
            downloads.pickerLimitMsForTesting = 25_000
        }
        offer("vhsaveaslimit")
        acceptAndAwaitPicker()
        compose.waitUntil(timeoutMillis = 40_000) { downloads.choosing == null }
        val item = latest()
        assertEquals(DownloadItem.State.CANCELLED, item.state)
        assertFalse(item.chosenPlace)
        // The user picks a place after the limit: the picker created a document; it is removed.
        val late = document("vhsaveaslate")
        compose.runOnIdle { downloads.chosen(late) }
        compose.waitUntil(timeoutMillis = 10_000) { !exists(late) }
        compose.runOnIdle { assertTrue(downloads.items.count { it.id !in beforeIds } == 1) }
    }

    @Test
    fun bug107TheLimitFiresWhenItsTimerLandsAMillisecondEarly() {
        // Measured on the Pixel 9a: about 1 timer in 22 fired before elapsedRealtime reached its delay.
        compose.runOnIdle {
            downloads.settings.enableAskWhere(true)
            downloads.pickerLimitMsForTesting = 7
        }
        repeat(150) { round ->
            compose.runOnIdle {
                val response = WebResponse.Builder("https://example.com/limit$round.bin").statusCode(200)
                    .body(ByteArrayInputStream(ByteArray(1))).build()
                assertTrue(downloads.offer(response, isPrivate = true))
                downloads.accept()
            }
            compose.waitUntil(timeoutMillis = 2_000) { downloads.choosing == null }
        }
    }

    @Test
    fun privateTabFollowsTheSwitchAndRemembersNothing() {
        compose.runOnIdle { downloads.settings.enableAskWhere(true) }
        val private = compose.runOnIdle { app.tabs().newTab(true)!!.also { owned += it } }
        offer("vhsaveaspriv", private)
        val request = acceptAndAwaitPicker()
        assertTrue(request.isPrivate)
        val target = document("vhsaveaspriv")
        compose.runOnIdle { downloads.chosen(target) }
        compose.waitUntil(timeoutMillis = 60_000) { latest().state != DownloadItem.State.RUNNING }
        val item = latest()
        assertEquals(DownloadItem.State.DONE, item.state)
        assertTrue(item.isPrivate && item.chosenPlace)
        assertArrayEquals(expected, resolver.openInputStream(target)!!.use { it.readBytes() })
        compose.runOnIdle { assertTrue(downloads.ledger.records.none { it.id == item.id }) }
    }

    @Test
    fun closingTheLastPrivateTabEndsAnOpenChoice() {
        compose.runOnIdle { downloads.settings.enableAskWhere(true) }
        val private = compose.runOnIdle { app.tabs().newTab(true)!!.also { owned += it } }
        offer("vhsaveasend", private)
        acceptAndAwaitPicker()
        compose.runOnIdle { app.tabs().close(private); owned.remove(private) }
        compose.runOnIdle {
            assertNull("private save-as choice outlived its session", downloads.choosing)
            assertTrue(downloads.items.none { it.id !in beforeIds })
        }
        val late = document("vhsaveasendlate")
        compose.runOnIdle { downloads.chosen(late) }
        compose.waitUntil(timeoutMillis = 10_000) { !exists(late) }
    }
}
