package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.BookmarkStore
import org.junit.After
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** BUG-091 on synthetic directories only; no Activity, never the owner's profile. */
@RunWith(AndroidJUnit4::class)
class BookmarkGuardLeftoverTest {
    private val root = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir,
        "leftover-test-${System.nanoTime()}").apply { mkdirs() }
    private val profile = File(root, "profile").apply { mkdirs() }
    private val copies = File(root, "no_backup")
    private val copy = File(copies, "guard.bin")
    private val file = File(profile, BookmarkStore.FILE)
    private val owner = """{"version":1,"bookmarks":[]}""".toByteArray()

    @After fun tearDown() { root.deleteRecursively() }

    /** A run that set the owner's file aside and was killed after the tests wrote [later]. */
    private fun interrupted(later: String?) {
        file.writeBytes(owner)
        BookmarkFilesGuard(profile, copy).snapshot()
        assertFalse(file.exists())
        later?.let { file.writeText(it) }
    }

    private fun setAside() = copies.listFiles { f -> f.name.startsWith("vh-bookmarks-set-aside-") }.orEmpty().toList()

    @Test fun absentCurrentFilesReuseTheCopy() {
        interrupted(null)
        BookmarkFilesGuard(profile, copy).also { it.snapshot() }.restore()
        assertArrayEquals(owner, file.readBytes())
        assertFalse(copy.exists())
        assertTrue(setAside().isEmpty())
    }

    @Test fun changedCurrentFilesRefuseAndChangeNothing() {
        interrupted("added later")
        val before = copy.readBytes()
        assertThrows(BookmarkLeftoverException::class.java) { BookmarkFilesGuard(profile, copy).snapshot() }
        assertThrows(BookmarkLeftoverException::class.java) { BookmarkFilesGuard(profile, copy).snapshot("unknown") }
        assertEquals("added later", file.readText())
        assertArrayEquals(before, copy.readBytes())
        assertTrue(setAside().isEmpty())
    }

    @Test fun restoreUsesTheCopyAndSetsTheCurrentFilesAside() {
        interrupted("added later")
        BookmarkFilesGuard(profile, copy).also { it.snapshot("restore") }.restore()
        assertArrayEquals(owner, file.readBytes())
        assertEquals("added later", File(setAside().single(), BookmarkStore.FILE).readText())
        assertFalse(copy.exists())
    }

    @Test fun keepCurrentUsesTheCurrentFilesAndSetsTheCopyAside() {
        interrupted("added later")
        BookmarkFilesGuard(profile, copy).also { it.snapshot("keep-current") }.restore()
        assertEquals("added later", file.readText())
        assertArrayEquals(owner, File(setAside().single(), BookmarkStore.FILE).readBytes())
        assertFalse(copy.exists())
    }

    @Test fun legacyCacheCopiesMoveToNoBackupAndBothPlacesRefuse() {
        val cache = File(root, "cache").apply { mkdirs() }
        File(cache, "a.bin").writeText("copy a")
        OwnerCopies.migrateLegacy(cache, copies, listOf("a.bin", "b.bin"))
        assertFalse(File(cache, "a.bin").exists())
        assertEquals("copy a", File(copies, "a.bin").readText())
        File(cache, "a.bin").writeText("second copy")
        assertThrows(IllegalStateException::class.java) { OwnerCopies.migrateLegacy(cache, copies, listOf("a.bin")) }
        assertEquals("second copy", File(cache, "a.bin").readText())
        assertEquals("copy a", File(copies, "a.bin").readText())
    }
}
