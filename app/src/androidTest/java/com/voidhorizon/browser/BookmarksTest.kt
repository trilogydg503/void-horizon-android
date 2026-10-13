package com.voidhorizon.browser

import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.profile.BookmarkStore
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Bookmarks. The UI test uses the real profile store but only adds and removes its
 * own fixture bookmark; storage tests use a project-owned temporary directory.
 * Fixture: shield_fixture_server.py cold.html (8711/8712).
 */
@RunWith(AndroidJUnit4::class)
class BookmarksTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private lateinit var temp: File

    @Before
    fun tempDir() {
        temp = File(context.cacheDir, "bookmarks-test-${System.nanoTime()}").apply { mkdirs() }
    }

    @After
    fun cleanUp() {
        temp.deleteRecursively()
        compose.runOnIdle {
            app.bookmarks().bookmarks.filter { it.url.contains("run=bmui") }.forEach { app.bookmarks().remove(it.id) }
        }
    }

    @Test
    fun starSavesThePageAndTheManagerOpensRenamesAndDeletesIt() {
        val store = app.bookmarks()
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val address = "http://localhost:8711/cold.html?run=bmui"
        compose.runOnIdle { app.tab().submit(address) }
        compose.waitUntil(timeoutMillis = 20_000) {
            app.tab().url == address && !app.tab().loading && app.tab().protection.state?.url == address
        }

        compose.onNodeWithTag("bookmark_toggle").performClick()
        compose.waitForIdle()
        val saved = store.find(address)
        assertNotNull(saved)
        assertEquals(app.tab().title, saved!!.title)
        val starLabel = compose.onNodeWithTag("bookmark_toggle").fetchSemanticsNode().config[SemanticsProperties.ContentDescription]
        assertTrue(starLabel.single().startsWith("Remove"))

        // Leave the page, then reopen it from the manager.
        compose.runOnIdle { app.tab().submit("localhost:8711/cold.html?run=bmother") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().url.contains("run=bmother") && !app.tab().loading }
        compose.onNodeWithTag("bookmarks_open").performClick()
        val index = compose.runOnIdle { store.bookmarks.indexOfFirst { it.id == saved.id } }
        compose.onNodeWithTag("bookmark_rename_$index").performClick()
        compose.onNodeWithTag("bookmark_rename_field").performTextReplacement("Fixture bookmark")
        compose.onNodeWithTag("bookmark_rename_save").performClick()
        compose.waitForIdle()
        assertEquals("Fixture bookmark", store.find(address)!!.title)
        compose.onNodeWithTag("bookmark_row_$index").performClick()
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().url == address && !app.tab().loading }

        compose.onNodeWithTag("bookmark_toggle").performClick()
        compose.waitForIdle()
        assertNull(store.find(address))
    }

    @Test
    fun bookmarksPersistAndUnsafeAddressesAreRefused() {
        val first = BookmarkStore(temp)
        assertNotNull(first.add("https://example.com/a", "  Example\n page "))
        assertNull(first.add("javascript:alert(1)", "x"))
        assertNull(first.add("http://abc.onion/", "x"))
        assertNull(first.add("file:///data/local/tmp/x", "x"))
        first.rename(first.bookmarks.single().id, "Renamed")
        val second = BookmarkStore(temp)
        assertEquals(1, second.bookmarks.size)
        assertEquals("Renamed", second.bookmarks.single().title)
        assertEquals("https://example.com/a", second.bookmarks.single().url)
        assertNull(second.problem)
    }

    @Test
    fun unreadableFileIsKeptAndANewerVersionIsNeverOverwritten() {
        File(temp, BookmarkStore.FILE).writeText("{ not json")
        val recovered = BookmarkStore(temp)
        assertEquals(BookmarkStore.Problem.UNREADABLE_KEPT, recovered.problem)
        assertTrue(recovered.bookmarks.isEmpty())
        val kept = temp.listFiles()!!.single { it.name.startsWith("bookmarks-unreadable-") }
        assertEquals("{ not json", kept.readText())
        assertNotNull(recovered.add("https://example.com/b", "B"))
        assertEquals(1, BookmarkStore(temp).bookmarks.size)

        val newer = """{"version":2,"bookmarks":[{"id":"x","url":"https://example.com/n","title":"N","added":1}]}"""
        File(temp, BookmarkStore.FILE).writeText(newer)
        val readOnly = BookmarkStore(temp)
        assertEquals(BookmarkStore.Problem.NEWER_VERSION, readOnly.problem)
        assertEquals(1, readOnly.bookmarks.size)
        assertNull(readOnly.add("https://example.com/c", "C"))
        readOnly.remove("x")
        assertEquals(newer, File(temp, BookmarkStore.FILE).readText())
    }
}
