package com.voidhorizon.browser

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.profile.BookmarkStore
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class BookmarkReviewTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp

    @Test fun ownerCollisionBytesAndBackupAreRestoredAfterInterruptedTests() {
        val dir = File(compose.activity.cacheDir, "review-guard-${System.nanoTime()}").apply { mkdirs() }
        try {
            val original = """{"version":1,"bookmarks":[{"id":"owner","url":"http://localhost:8711/cold.html?run=bmfolder","title":"Owner","added":1}]}""".toByteArray()
            File(dir, BookmarkStore.FILE).writeBytes(original)
            val kept = "owner migration backup".toByteArray()
            File(dir, BookmarkStore.BACKUP_V1).writeBytes(kept)
            val copy = File(dir, "guard.bin")
            BookmarkFilesGuard(dir, copy).snapshot()
            assertFalse(File(dir, BookmarkStore.FILE).exists())
            File(dir, BookmarkStore.FILE).writeText("test changed bytes")
            val next = BookmarkFilesGuard(dir, copy)
            next.snapshot("restore") // BUG-091: only on an explicit choice; current bytes are set aside
            next.restore()
            assertArrayEquals(original, File(dir, BookmarkStore.FILE).readBytes())
            assertArrayEquals(kept, File(dir, BookmarkStore.BACKUP_V1).readBytes())
            assertFalse(copy.exists())
        } finally { dir.deleteRecursively() }
    }

    @Test fun corruptRecoveryIsRetainedWithoutTouchingCurrentFiles() {
        val dir = File(compose.activity.cacheDir, "review-corrupt-${System.nanoTime()}").apply { mkdirs() }
        try {
            val file = File(dir, BookmarkStore.FILE).apply { writeText("owner bytes") }
            val copy = File(dir, "guard.bin")
            BookmarkFilesGuard(dir, copy).snapshot()
            val bytes = copy.readBytes(); bytes[bytes.lastIndex] = (bytes.last().toInt() xor 1).toByte(); copy.writeBytes(bytes)
            file.writeText("unchanged current")
            assertThrows(IllegalStateException::class.java) { BookmarkFilesGuard(dir, copy).snapshot() }
            assertEquals("unchanged current", file.readText())
            assertTrue(copy.exists())
        } finally { dir.deleteRecursively() }
    }

    @Test fun manyFoldersDoNotPushTheBookmarkListOutOfTheSheet() {
        val store = app.bookmarks()
        val before = store.folders.map { it.id }.toSet()
        var mark: String? = null
        try {
            compose.runOnIdle {
                repeat(40) { store.createFolder("Review folder $it") }
                mark = store.add("https://review.example/", "Review bookmark")!!.id
            }
            compose.openTool("bookmarks_open")
            compose.onNodeWithTag("bookmark_row_0").assertIsDisplayed()
        } finally {
            compose.runOnIdle {
                store.folders.filter { it.id !in before }.map { it.id }.forEach(store::removeFolder)
                mark?.let(store::remove)
            }
        }
    }
}
