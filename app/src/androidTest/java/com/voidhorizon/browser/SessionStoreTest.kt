package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.SavedSession
import com.voidhorizon.browser.profile.SavedTab
import com.voidhorizon.browser.profile.SessionStore
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class SessionStoreTest {
    private lateinit var temp: File
    @Before fun setUp() {
        temp = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir,
            "session-store-test-${System.nanoTime()}").apply { mkdirs() }
    }
    @After fun tearDown() { temp.deleteRecursively() }

    @Test fun orderedAtomicWritesKeepLatestSelectionAndCleanTitles() {
        val store = SessionStore(temp)
        repeat(100) { index -> store.save(SavedSession(listOf(SavedTab("https://example.com/$index", "A\n B"), SavedTab("", "")), index % 2)) }
        store.awaitWrites()
        val result = SessionStore(temp).restored!!
        assertEquals("https://example.com/99", result.tabs[0].url)
        assertEquals("A B", result.tabs[0].title)
        assertEquals(1, result.selected)
        assertFalse(File(temp, "session.json.tmp").exists())
        assertNull(store.problem)
    }

    @Test fun corruptUnsafeAndPrivateFilesAreKeptAndNewerFilesProtected() {
        val file = File(temp, SessionStore.FILE)
        listOf("{broken", """{"version":1,"selected":0,"tabs":[{"url":"https://a.onion/","title":"x"}]}""",
            """{"version":1,"selected":0,"tabs":[{"url":"https://example.com/","title":"x","private":true}]}""").forEach { bad ->
            file.writeText(bad)
            val store = SessionStore(temp)
            assertNull(store.restored)
            assertEquals(SessionStore.Problem.UNREADABLE_KEPT, store.problem)
            assertTrue(temp.listFiles()!!.any { it.name.startsWith("session-unreadable-") && it.readText() == bad })
        }
        val newer = """{"version":2,"future":"keep"}"""
        file.writeText(newer)
        val store = SessionStore(temp)
        assertEquals(SessionStore.Problem.NEWER_VERSION, store.problem)
        store.save(SavedSession(listOf(SavedTab("", "")), 0))
        store.awaitWrites()
        assertEquals(newer, file.readText())
    }

    @Test fun failedWriteKeepsLastGoodAndCanRecover() {
        val store = SessionStore(temp)
        val original = SavedSession(listOf(SavedTab("https://example.com/", "Original")), 0)
        store.save(original)
        store.awaitWrites()
        val file = File(temp, SessionStore.FILE)
        val before = file.readText()
        val blocker = File(temp, "session.json.tmp").apply { mkdirs() }
        store.save(SavedSession(listOf(SavedTab("https://example.com/new", "New")), 0))
        store.awaitWrites()
        assertEquals(SessionStore.Problem.WRITE_FAILED, store.problem)
        assertEquals(before, file.readText())
        blocker.delete()
        store.save(original)
        store.awaitWrites()
        assertNull(store.problem)
    }
}
