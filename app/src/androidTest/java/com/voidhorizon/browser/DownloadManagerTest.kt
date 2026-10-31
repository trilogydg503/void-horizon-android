package com.voidhorizon.browser

import android.content.ContentValues
import android.content.Intent
import android.os.SystemClock
import android.provider.MediaStore
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.DownloadLedger
import com.voidhorizon.browser.download.DownloadNames
import com.voidhorizon.browser.download.SavedDownload
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.WebResponse
import java.io.ByteArrayInputStream
import java.io.File
import java.util.UUID

@RunWith(AndroidJUnit4::class)
class DownloadManagerTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private var beforeIds = emptySet<String>()
    private val extraUris = mutableListOf<android.net.Uri>()
    private val syntheticIds = mutableSetOf<String>()
    // BUG-092: closed in after() even when the test fails before closing them itself.
    private val privateTabs = mutableListOf<com.voidhorizon.browser.browser.BrowserTab>()

    @Before fun before() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet() }
    }

    @After fun after() {
        compose.onNodeWithTag("downloads_close").let { runCatching { it.performClick() } }
        compose.runOnIdle {
            privateTabs.forEach { app.tabs().close(it) }
            // Synthetic RUNNING rows never owned a worker or file.
            app.downloads().items.removeAll { it.id in syntheticIds }
        }
        DownloadTestCleanup.after(app.downloads(), beforeIds)
        extraUris.forEach { context.contentResolver.delete(it, null, null) }
    }

    private fun download(path: String, privateMode: Boolean = false): DownloadItem {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { if (privateMode) app.tabs().newTab(privateMode = true)?.let { privateTabs += it } }
        compose.runOnIdle { app.tab().submit("localhost:8711/download/$path") }
        compose.waitUntil(20_000) { app.downloads().pending != null }
        assertEquals(privateMode, app.downloads().pending!!.isPrivate)
        compose.onNodeWithTag("download_accept").performClick()
        val item = compose.runOnIdle { app.downloads().items.first() }
        compose.waitUntil(20_000) { item.state == DownloadItem.State.DONE }
        extraUris += item.uri!!
        return item
    }

    @Test fun savedListSurvivesReloadAndRemoveKeepsTheFile() {
        val item = download("report.txt?run=managerremove")
        app.downloads().ledger.awaitWrites()
        val restored = DownloadLedger(File(context.filesDir, "profile"))
        val record = restored.records.single { it.id == item.id }
        assertEquals(item.received, record.bytes)
        assertNotNull("MediaStore identity must be journaled", record.fileId)
        assertTrue(record.time > 0)
        val intent = app.downloads().files.openIntent(record)!!
        assertEquals(Intent.ACTION_VIEW, intent.action)
        assertEquals(item.uri, intent.data)
        assertEquals(Intent.FLAG_GRANT_READ_URI_PERMISSION, intent.flags)
        assertNull(intent.component)
        // Inspect the actual Open callback without launching any other app.
        var prepared: Intent? = null
        compose.runOnIdle { app.downloads().open(record) { prepared = it } }
        compose.waitUntil(10_000) { prepared != null }
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_row_${item.id}").assertIsDisplayed()
        FailureCapture.capture("downloads-list", compose, compose.activity)
        compose.onNodeWithTag("downloads_remove_${item.id}").performScrollTo().performClick()
        compose.onNodeWithTag("downloads_row_${item.id}").assertDoesNotExist()
        assertNotNull(context.contentResolver.openInputStream(item.uri!!)?.use { it.read() })
        app.downloads().ledger.awaitWrites()
        assertTrue(DownloadLedger(File(context.filesDir, "profile")).records.none { it.id == item.id })
    }

    @Test fun deleteRequiresConfirmationAndMissingFileIsRecoverable() {
        val item = download("report.txt?run=managerdelete")
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_delete_${item.id}").performScrollTo().performClick()
        assertNotNull(context.contentResolver.openInputStream(item.uri!!)?.use { it.read() })
        compose.onNodeWithTag("downloads_delete_cancel").performClick()
        assertTrue(app.downloads().ledger.records.any { it.id == item.id })
        compose.onNodeWithTag("downloads_delete_${item.id}").performClick()
        compose.onNodeWithTag("downloads_delete_confirm").performClick()
        compose.waitUntil(10_000) { app.downloads().ledger.records.none { it.id == item.id } }
        assertNull(app.downloads().files.openIntent(SavedDownload(item.id, item.name, item.received, item.time,
            "DONE", false)))
        compose.onNodeWithTag("downloads_close").performClick()
        val missing = download("report.txt?run=managermissing")
        val record = app.downloads().ledger.records.single { it.id == missing.id }
        context.contentResolver.delete(missing.uri!!, null, null)
        compose.runOnIdle { app.downloads().open(record) { fail("Missing file must not launch") } }
        compose.waitUntil(10_000) { app.downloads().actionProblem }
        assertTrue(app.downloads().ledger.records.any { it.id == missing.id })
        compose.runOnIdle { app.downloads().dismissActionProblem() }
    }

    @Test fun privateDownloadsAreNotJournaledAndExecutablesCannotOpen() {
        val private = download("report.txt?run=managerprivate", privateMode = true)
        app.downloads().ledger.awaitWrites()
        assertTrue(app.downloads().ledger.records.none { it.id == private.id })
        assertFalse(File(context.filesDir, "profile/${DownloadLedger.FILE}").takeIf { it.exists() }
            ?.readText()?.contains(private.id) ?: false)
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_row_${private.id}").assertDoesNotExist()
        compose.onNodeWithTag("downloads_close").performClick()
        compose.runOnIdle { app.tabs().close(app.tab()) }
        val apk = download("tool.apk?run=managerapk")
        val record = app.downloads().ledger.records.single { it.id == apk.id }
        assertTrue(record.risky)
        assertNull(app.downloads().files.openIntent(record))
        assertNull(app.downloads().files.openIntent(record.copy(risky = false)))
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_view_${apk.id}").assertDoesNotExist()
    }

    @Test fun listCancelsAnActiveDownloadAndRetainsItsOutcome() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711/download/slow.bin?run=managercancel") }
        compose.waitUntil(20_000) { app.downloads().pending != null }
        compose.onNodeWithTag("download_accept").performClick()
        val item = compose.runOnIdle { app.downloads().items.first() }
        compose.waitUntil(10_000) { item.received > 0 }
        compose.openTool("downloads_open")
        compose.onNodeWithTag("downloads_cancel_${item.id}").performScrollTo().performClick()
        compose.waitUntil(15_000) { item.state == DownloadItem.State.CANCELLED }
        compose.onNodeWithTag("downloads_row_${item.id}").assertIsDisplayed()
        val record = app.downloads().ledger.records.single { it.id == item.id }
        assertEquals("CANCELLED", record.outcome)
        assertNull(record.fileId)
        app.downloads().ledger.awaitWrites()
        assertEquals(record, DownloadLedger(File(context.filesDir, "profile")).records.single { it.id == item.id })
    }

    @Test fun bug038ActiveRowsAreNeverEvictedAndNewOffersAreBounded() {
        compose.runOnIdle {
            val downloads = app.downloads()
            // Start with one active row followed by terminal rows: trimming must choose a terminal row.
            val active = DownloadItem("active.bin", null, false)
            syntheticIds += active.id
            downloads.items.add(active)
            repeat(20) { n ->
                val old = DownloadItem("old$n.txt", 1, false).also { it.state = DownloadItem.State.DONE }
                syntheticIds += old.id
                downloads.items.add(0, old)
            }
            val response = WebResponse.Builder("https://example.com/new.txt")
                .statusCode(200).body(ByteArrayInputStream(byteArrayOf(1))).build()
            downloads.offer(response)
            downloads.accept()
            assertTrue(downloads.items.contains(active))
            assertTrue(downloads.items.size <= 20)
        }
        compose.waitUntil(10_000) { app.downloads().items.none { it.id !in syntheticIds && it.id !in beforeIds && it.state == DownloadItem.State.RUNNING } }
        compose.runOnIdle {
            repeat(20) {
                val active = DownloadItem("queued.bin", null, false)
                syntheticIds += active.id
                app.downloads().items.add(active)
            }
            var closed = false
            val body = object : ByteArrayInputStream(byteArrayOf(1)) { override fun close() { closed = true; super.close() } }
            app.downloads().offer(WebResponse.Builder("https://example.com/overflow.txt").statusCode(200).body(body).build())
            assertNull(app.downloads().pending)
            assertTrue(closed)
        }
    }

    @Test fun bug039CleanupPreservesOlderFilesWithTheSamePrefix() {
        val resolver = context.contentResolver
        val protected = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, "report-protected-${UUID.randomUUID()}.txt")
            put(MediaStore.Downloads.MIME_TYPE, "text/plain")
            put(MediaStore.Downloads.RELATIVE_PATH, "Download")
        })!!
        extraUris += protected
        resolver.openOutputStream(protected)!!.use { it.write("keep".toByteArray()) }
        val item = download("report.txt?run=managerpreserve")
        DownloadTestCleanup.after(app.downloads(), beforeIds)
        assertEquals("keep", resolver.openInputStream(protected)!!.use { it.readBytes().toString(Charsets.UTF_8) })
        assertTrue(app.downloads().ledger.records.none { it.id == item.id })
    }

    @Test fun journalRecoveryBoundsAndFileIdentityAreEnforced() {
        val dir = File(context.cacheDir, "download-manager-${UUID.randomUUID()}").apply { mkdirs() }
        try {
            val ledger = DownloadLedger(dir)
            repeat(105) { n ->
                compose.runOnIdle { ledger.add(SavedDownload(UUID.randomUUID().toString(), "item$n.txt", n.toLong(), 1, "FAILED", false)) }
            }
            ledger.awaitWrites()
            assertEquals(100, DownloadLedger(dir).records.size)
            val future = "{\"version\":99,\"downloads\":[]}"
            File(dir, DownloadLedger.FILE).writeText(future)
            val newer = DownloadLedger(dir)
            assertTrue(newer.readOnly)
            assertEquals(future, File(dir, DownloadLedger.FILE).readText())
            File(dir, DownloadLedger.FILE).writeText("broken")
            val recovered = DownloadLedger(dir)
            assertTrue(recovered.problem)
            assertTrue(dir.listFiles()!!.any { it.name.startsWith("downloads-unreadable-") })
            assertTrue(recovered.records.isEmpty())
            val item = download("report.txt?run=manageridentity")
            val record = app.downloads().ledger.records.single { it.id == item.id }
            assertNull(app.downloads().files.openIntent(record.copy(fileAdded = record.fileAdded!! + 1)))
            assertFalse(app.downloads().files.delete(record.copy(mediaVersion = "wrong")))
            assertNotNull(context.contentResolver.openInputStream(item.uri!!)?.use { it.read() })
        } finally { dir.listFiles()?.forEach { it.delete() }; dir.delete() }
    }

    @Test fun bug041RunGuardRestoresAFullJournalAndRejectsLateWrites() {
        val dir = File(context.cacheDir, "download-guard-${UUID.randomUUID()}").apply { mkdirs() }
        try {
            val ledger = DownloadLedger(dir)
            repeat(100) { n -> compose.runOnIdle {
                ledger.add(SavedDownload(UUID.randomUUID().toString(), "owner$n.txt", 1, 1, "DONE", false))
            } }
            ledger.awaitWrites()
            val file = File(dir, DownloadLedger.FILE)
            val before = file.readBytes()
            val backup = File(dir, "guard.bin")
            val guard = DownloadJournalGuard(file, backup)
            guard.snapshot()
            val fixture = SavedDownload(UUID.randomUUID().toString(), "fixture.txt", 1, 1, "DONE", false)
            compose.runOnIdle { ledger.add(fixture) }
            ledger.awaitWrites()
            assertFalse(before.contentEquals(file.readBytes()))
            // A new guard recovers the first snapshot if a previous run never finished.
            val recovered = DownloadJournalGuard(file, backup)
            recovered.snapshot()
            recovered.restore {
                compose.runOnIdle { ledger.stopSaving() }
                ledger.awaitWrites()
            }
            compose.runOnIdle { ledger.add(fixture.copy(id = UUID.randomUUID().toString())) }
            ledger.awaitWrites()
            assertArrayEquals(before, file.readBytes())
            assertFalse(backup.exists())
            assertEquals(100, DownloadLedger(dir).records.size)
            val absent = File(dir, "absent.json")
            val absentGuard = DownloadJournalGuard(absent, backup)
            absentGuard.snapshot()
            absent.writeText("created by test")
            absentGuard.restore {}
            assertFalse(absent.exists())
        } finally { dir.listFiles()?.forEach { it.delete() }; dir.delete() }
    }

    @Test fun aReadFailureIsRecordedWithoutAFileAction() {
        compose.runOnIdle {
            val body = object : java.io.InputStream() { override fun read(): Int = throw java.io.IOException("fixture failure") }
            app.downloads().offer(WebResponse.Builder("https://example.com/failure.txt").statusCode(200).body(body).build())
            app.downloads().accept()
        }
        val item = compose.runOnIdle { app.downloads().items.first() }
        compose.waitUntil(10_000) { item.state == DownloadItem.State.FAILED }
        val record = app.downloads().ledger.records.single { it.id == item.id }
        assertEquals("FAILED", record.outcome)
        assertNull(record.fileId)
        assertNull(app.downloads().files.openIntent(record))
        app.downloads().ledger.awaitWrites()
        assertEquals(record, DownloadLedger(File(context.filesDir, "profile")).records.single { it.id == item.id })
    }
}
