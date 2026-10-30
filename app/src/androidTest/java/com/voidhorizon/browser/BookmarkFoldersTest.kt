package com.voidhorizon.browser

import android.net.Uri
import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextReplacement
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.BookmarkExport
import com.voidhorizon.browser.profile.BookmarkExportFile
import com.voidhorizon.browser.profile.BookmarkStore
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/**
 * Slice 6a: bookmark folders, the schema 1 -> 2 migration and HTML export. Storage tests use a
 * temporary directory. The UI test uses the real store but only its own fixture bookmark and
 * folder; it removes both and a migration backup it created, so the owner's bookmarks file ends
 * byte-identical (the phone suite hashes it).
 */
@RunWith(AndroidJUnit4::class)
class BookmarkFoldersTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private lateinit var temp: File
    private val fixture = "http://localhost:8711/cold.html?run=bmfolder"
    private val folderName = "VH fixture folder"

    @Before fun tempDir() {
        temp = File(context.cacheDir, "bookmark-folders-test-${System.nanoTime()}").apply { mkdirs() }
    }

    @After fun cleanUp() {
        temp.deleteRecursively()
    }

    @Test
    fun schemaOneMigratesWithABackupAndFoldersPersist() {
        val v1 = """{"version":1,"bookmarks":[{"id":"a","url":"https://a.example/","title":"A","added":1},{"id":"b","url":"https://b.example/","title":"B","added":2}]}"""
        File(temp, BookmarkStore.FILE).writeText(v1)
        val store = BookmarkStore(temp)
        assertEquals(2, store.bookmarks.size)
        // A change without folders keeps schema 1 and makes no backup.
        store.rename("a", "A2")
        assertEquals(1, JSONObject(File(temp, BookmarkStore.FILE).readText()).getInt("version"))
        assertFalse(File(temp, BookmarkStore.BACKUP_V1).exists())

        assertEquals(BookmarkStore.FolderResult.OK, store.createFolder("  Work\nstuff "))
        assertEquals(BookmarkStore.FolderResult.DUPLICATE, store.createFolder("WORK STUFF"))
        assertEquals(BookmarkStore.FolderResult.INVALID, store.createFolder(" ‮ "))
        val work = store.folders.single()
        assertEquals("Work stuff", work.name)
        val backup = File(temp, BookmarkStore.BACKUP_V1)
        assertTrue(backup.exists())
        val schemaOneAfterRename = backup.readText()
        assertEquals(1, JSONObject(schemaOneAfterRename).getInt("version"))
        store.move("b", work.id)

        val reloaded = BookmarkStore(temp)
        assertNull(reloaded.problem)
        assertEquals(listOf("Work stuff"), reloaded.folders.map { it.name })
        assertEquals(work.id, reloaded.bookmarks.single { it.id == "b" }.folderId)
        assertNull(reloaded.bookmarks.single { it.id == "a" }.folderId)
        assertEquals(2, JSONObject(File(temp, BookmarkStore.FILE).readText()).getInt("version"))

        // Later writes never replace the kept schema-1 copy.
        reloaded.rename("a", "A3")
        assertEquals(schemaOneAfterRename, backup.readText())

        // Deleting the folder keeps its bookmark, Unfiled; no folders left -> schema 1 again.
        assertEquals(BookmarkStore.FolderResult.OK, reloaded.renameFolder(work.id, "Renamed"))
        reloaded.removeFolder(work.id)
        assertTrue(reloaded.folders.isEmpty())
        assertEquals(2, reloaded.bookmarks.size)
        assertNull(reloaded.bookmarks.single { it.id == "b" }.folderId)
        assertEquals(1, JSONObject(File(temp, BookmarkStore.FILE).readText()).getInt("version"))
    }

    @Test
    fun damagedFolderRecordsAreDroppedAndTheirBookmarksStayUnfiled() {
        val stored = """{"version":2,"folders":[{"id":"f","name":"Good"},{"id":"g","name":"good"},{"id":"","name":"No id"},{"id":"h","name":" padded "}],"bookmarks":[{"id":"a","url":"https://a.example/","title":"A","added":1,"folder":"f"},{"id":"b","url":"https://b.example/","title":"B","added":2,"folder":"g"}]}"""
        File(temp, BookmarkStore.FILE).writeText(stored)
        val store = BookmarkStore(temp)
        assertEquals(listOf("Good"), store.folders.map { it.name })
        assertEquals("f", store.bookmarks.single { it.id == "a" }.folderId)
        assertNull(store.bookmarks.single { it.id == "b" }.folderId)
        // Loading alone never rewrites the file.
        assertEquals(stored, File(temp, BookmarkStore.FILE).readText())
    }

    @Test
    fun exportWritesTheWholeFileAndReplacesAnOlderOne() {
        val store = BookmarkStore(temp)
        assertNotNull(store.add("https://a.example/", "A & B"))
        assertEquals(BookmarkStore.FolderResult.OK, store.createFolder("Reading"))
        store.move(store.bookmarks.single().id, store.folders.single().id)
        val html = BookmarkExport.html(store.bookmarks, store.folders)!!
        val target = File(temp, "export.html").apply { writeText("x".repeat(100_000)) }
        assertTrue(BookmarkExportFile.write(context.contentResolver, Uri.fromFile(target), html))
        assertEquals(html, target.readText())
        assertTrue(html.contains("<DT><H3>Reading</H3>"))
        assertTrue(html.contains(">A &amp; B</A>"))
        assertFalse(BookmarkExportFile.write(context.contentResolver, Uri.fromFile(File(temp, "missing/dir/x.html")), html))
    }

    @Test
    fun managerCreatesAFolderMovesABookmarkAndDeletingTheFolderKeepsIt() {
        val store = app.bookmarks()
        val backup = File(context.filesDir, "profile/" + BookmarkStore.BACKUP_V1)
        val backupExisted = backup.exists()
        try {
            assertNotNull(compose.runOnIdle { store.add(fixture, "Folder fixture") })
            compose.openTool("bookmarks_open")
            compose.onNodeWithTag("bookmarks_new_folder").performClick()
            compose.onNodeWithTag("folder_name_field").performTextReplacement(folderName)
            compose.onNodeWithTag("folder_name_save").performClick()
            compose.waitForIdle()
            val folder = compose.runOnIdle { store.folders.single { it.name == folderName } }
            val folderIndex = compose.runOnIdle { store.folders.indexOf(folder) }

            // A second folder with the same name (any case) is refused in the dialog.
            compose.onNodeWithTag("bookmarks_new_folder").performClick()
            compose.onNodeWithTag("folder_name_field").performTextReplacement(folderName.uppercase())
            compose.onNodeWithTag("folder_name_save").performClick()
            compose.onNodeWithTag("folder_name_error").assertExists()
            compose.onNodeWithText(context.getString(R.string.bookmark_cancel)).performClick()
            compose.waitForIdle()
            assertEquals(1, store.folders.count { it.name.equals(folderName, ignoreCase = true) })

            // Edit: move the fixture bookmark into the folder.
            val index = compose.runOnIdle { store.bookmarks.indexOfFirst { it.url == fixture } }
            compose.onNodeWithTag("bookmark_rename_$index").performClick()
            compose.onNodeWithTag("bookmark_move_$folderIndex").performClick()
            compose.onNodeWithTag("bookmark_rename_save").performClick()
            compose.waitForIdle()
            assertEquals(folder.id, store.find(fixture)!!.folderId)

            // The folder view shows only its bookmarks.
            compose.onNodeWithTag("bookmark_folder_$folderIndex").performClick()
            compose.waitForIdle()
            compose.onAllNodesWithTag("bookmark_row_0").assertCountEquals(1)
            compose.onAllNodesWithTag("bookmark_row_1").assertCountEquals(0)

            // Delete the folder: the bookmark survives, Unfiled.
            compose.onNodeWithTag("folder_delete").performClick()
            compose.onNodeWithTag("folder_delete_confirm").performClick()
            compose.waitForIdle()
            assertTrue(store.folders.none { it.id == folder.id })
            assertNull(store.find(fixture)!!.folderId)
        } finally {
            compose.runOnIdle {
                store.folders.filter { it.name.equals(folderName, ignoreCase = true) }.forEach { store.removeFolder(it.id) }
                store.bookmarks.filter { it.url == fixture }.forEach { store.remove(it.id) }
            }
            if (!backupExisted) backup.delete()
        }
    }
}
