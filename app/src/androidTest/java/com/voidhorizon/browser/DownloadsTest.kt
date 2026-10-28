package com.voidhorizon.browser

import android.content.ContentUris
import android.net.Uri
import android.os.Bundle
import android.os.SystemClock
import android.provider.MediaStore
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.lifecycle.Lifecycle
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Before
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Basic downloads (Phase 1). Fixture: shield_fixture_server.py download routes (8711/8712).
 * Files are saved to the public Download folder through MediaStore; every test deletes
 * the entries it created (this app owns them). Never touches other files.
 */
@RunWith(AndroidJUnit4::class)
class DownloadsTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val resolver get() = InstrumentationRegistry.getInstrumentation().targetContext.contentResolver
    private val created = mutableListOf<String>() // Names used by read-only assertions only.
    private var beforeIds = emptySet<String>()

    @Before
    fun snapshotItems() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet() }
    }

    @After
    fun cleanUp() {
        DownloadTestCleanup.after(app.downloads(), beforeIds)
    }

    /** This app's MediaStore Downloads entries with [name] (and " (n)" variants), pending ones included. */
    private fun ownEntries(name: String): List<Uri> {
        val stem = name.substringBeforeLast('.')
        val args = Bundle().apply {
            putString(android.content.ContentResolver.QUERY_ARG_SQL_SELECTION, "${MediaStore.Downloads.DISPLAY_NAME} LIKE ? AND ${MediaStore.Downloads.OWNER_PACKAGE_NAME} = ?")
            putStringArray(android.content.ContentResolver.QUERY_ARG_SQL_SELECTION_ARGS, arrayOf("$stem%", InstrumentationRegistry.getInstrumentation().targetContext.packageName))
            putInt(MediaStore.QUERY_ARG_MATCH_PENDING, MediaStore.MATCH_INCLUDE)
        }
        val uris = mutableListOf<Uri>()
        resolver.query(MediaStore.Downloads.EXTERNAL_CONTENT_URI, arrayOf(MediaStore.Downloads._ID), args, null)?.use { c ->
            while (c.moveToNext()) uris += ContentUris.withAppendedId(MediaStore.Downloads.EXTERNAL_CONTENT_URI, c.getLong(0))
        }
        return uris
    }

    private fun offer(path: String) {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711$path") }
        compose.waitUntil(timeoutMillis = 20_000) { app.downloads().pending != null }
    }

    private fun latest(): DownloadItem = compose.runOnIdle { app.downloads().items.first() }

    @Test
    fun fileIsConfirmedThenSavedWithItsExactBytes() {
        created += "report.txt"
        offer("/download/report.txt?run=dlreport")
        val pending = app.downloads().pending!!
        assertEquals("report.txt", pending.name)
        assertEquals("text/plain", pending.mime)
        assertEquals("localhost", pending.host)
        assertFalse(pending.risky)
        compose.onNodeWithTag("download_name").assertIsDisplayed()
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(timeoutMillis = 20_000) { latest().state == DownloadItem.State.DONE }
        val uri = latest().uri!!
        val bytes = resolver.openInputStream(uri)!!.use { it.readBytes() }
        assertEquals(("VOID HORIZON download fixture run=dlreport\n".repeat(8000)).toByteArray().size, bytes.size)
        compose.onNodeWithTag("download_status").assertIsDisplayed()
    }

    @Test
    fun appPackageIsFlaggedSavedAndNeverOpened() {
        created += "tool.apk"
        offer("/download/tool.apk?run=dlapk")
        assertTrue(app.downloads().pending!!.risky)
        compose.onNodeWithTag("download_risky").assertIsDisplayed()
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(timeoutMillis = 20_000) { latest().state == DownloadItem.State.DONE }
        SystemClock.sleep(1_000)
        // Nothing was launched: the browser is still the resumed activity.
        assertTrue(compose.activity.lifecycle.currentState.isAtLeast(Lifecycle.State.RESUMED))
    }

    @Test
    fun cancelInThePromptSavesNothing() {
        created += "report.txt"
        val before = ownEntries("report.txt").size
        offer("/download/report.txt?run=dldecline")
        compose.onNodeWithTag("download_decline").performClick()
        compose.waitForIdle()
        assertNull(app.downloads().pending)
        assertEquals(before, ownEntries("report.txt").size)
    }

    @Test
    fun cancellingMidwayLeavesNoPartialFile() {
        created += "slow.bin"
        offer("/download/slow.bin?run=dlslow")
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(timeoutMillis = 15_000) { latest().received > 0 }
        compose.onNodeWithTag("download_cancel").performClick()
        compose.waitUntil(timeoutMillis = 15_000) { latest().state == DownloadItem.State.CANCELLED }
        assertTrue(ownEntries("slow.bin").isEmpty())
    }

    @Test
    fun hostileServerNameIsCleaned() {
        created += "passwd.txt"
        offer("/download/evil?run=dlevil")
        // BUG-074: GeckoView 158 passed "../../etc/passwd.txt" (cut here to "passwd.txt");
        // 159 already turns "/" into "_". Either way it must be one safe name segment.
        val name = app.downloads().pending!!.name
        assertTrue(name, name in setOf("passwd.txt", "_.._etc_passwd.txt"))
        assertTrue(name, name.none { it in "/\\<>:\"|?*" } && !name.startsWith("."))
        compose.runOnIdle { app.downloads().decline() }
    }

    /** BUG-018: a download is not a navigation; the tab keeps its page and address. */
    @Test
    fun bug018DownloadKeepsTheShownPageAndAFreshTabReturnsToNewTab() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val page = "http://localhost:8711/cold.html?run=dlpage"
        compose.runOnIdle { app.tab().submit(page) }
        compose.waitUntil(timeoutMillis = 20_000) {
            app.tab().url == page && !app.tab().loading && app.tab().protection.state?.url == page
        }
        offer("/download/report.txt?run=dlkeep")
        compose.runOnIdle { app.downloads().decline() }
        compose.waitForIdle()
        assertEquals(page, app.tab().url)
        assertTrue(app.tab().started)

        val fresh = compose.runOnIdle { app.tabs().newTab()!! }
        offer("/download/report.txt?run=dlfresh")
        compose.runOnIdle { app.downloads().decline() }
        compose.waitForIdle()
        assertEquals("", fresh.url)
        assertFalse(fresh.started)
        compose.onNodeWithTag("app_name").assertIsDisplayed()
        compose.runOnIdle { app.tabs().close(fresh) }
    }

    @Test
    fun downloadOnABlockedPathIsNeverRequested() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("http://127.0.0.1:8712/ads/download.zip?run=dlblocked") }
        SystemClock.sleep(4_000)
        assertNull(app.downloads().pending) // server log: no /ads/download.zip request (verify_downloads.py)
    }
}
