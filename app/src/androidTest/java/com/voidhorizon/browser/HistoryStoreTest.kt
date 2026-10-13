package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.HistoryRules
import com.voidhorizon.browser.profile.HistoryStore
import org.json.JSONArray
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.util.UUID

/** The history store on the phone's real filesystem, in a private test directory (never the owner's profile). */
@RunWith(AndroidJUnit4::class)
class HistoryStoreTest {

    private val dir = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir, "history-test-${UUID.randomUUID()}")
        .apply { mkdirs() }
    private var now = 1_000_000L
    private fun store() = HistoryStore(dir) { now }
    private fun saved() = JSONObject(File(dir, HistoryStore.FILE).readText())

    @After
    fun cleanUp() {
        dir.deleteRecursively()
    }

    @Test
    fun visitsAreRecordedTitledAndPersisted() {
        val first = store()
        assertTrue(first.recordVisit("https://example.com/a"))
        now += 1_000
        assertTrue(first.recordVisit("https://example.com/b"))
        now += 1_000
        assertTrue(first.recordVisit("https://example.com/a"))
        first.updateTitle("https://example.com/a", "  A\n page‮ ")
        first.updateTitle("https://example.com/a", "")
        first.updateTitle("https://example.com/never-visited", "Ghost")
        listOf("javascript:alert(1)", "about:blank", "https://abc.onion/", "file:///sdcard/x").forEach {
            assertFalse(it, first.recordVisit(it))
        }
        first.awaitWrites()

        val second = store()
        assertEquals(listOf("https://example.com/a", "https://example.com/b"), second.entries.map { it.url })
        assertEquals("A page", second.entries[0].title)
        assertEquals(2, second.entries[0].visits)
        assertEquals(1_002_000L, second.entries[0].lastVisited)
        assertNull(second.find("https://example.com/never-visited"))
        assertNull(second.problem)
    }

    @Test
    fun deleteRemovesOnlyThatEntry() {
        val store = store()
        listOf("a", "b", "c").forEach { now++; store.recordVisit("https://example.com/$it") }
        store.remove(store.find("https://example.com/b")!!.id)
        store.awaitWrites()
        assertEquals(listOf("https://example.com/c", "https://example.com/a"), store().entries.map { it.url })
    }

    @Test
    fun hostileRecordsAreRefusedAndTheRestKept() {
        val items = JSONArray()
            .put(JSONObject().put("id", "ok").put("url", "https://example.com/ok").put("title", "Fine‮title\n")
                .put("lastVisited", 500).put("visits", 3))
            .put(JSONObject().put("id", "older-dup").put("url", "https://example.com/ok").put("title", "Old").put("lastVisited", 100))
            .put(JSONObject().put("id", "js").put("url", "javascript:alert(1)").put("lastVisited", 1))
            .put(JSONObject().put("id", "onion").put("url", "https://abc.onion/").put("lastVisited", 1))
            .put(JSONObject().put("id", "enc").put("url", "https://abc%2eonion/").put("lastVisited", 1))
            .put(JSONObject().put("id", "").put("url", "https://example.com/noid").put("lastVisited", 1))
            .put(JSONObject().put("id", "x".repeat(65)).put("url", "https://example.com/longid").put("lastVisited", 1))
            .put(JSONObject().put("id", "neg").put("url", "https://example.com/neg").put("lastVisited", -5))
            .put(JSONObject().put("id", "future").put("url", "https://example.com/future").put("lastVisited", Long.MAX_VALUE)
                .put("visits", Int.MAX_VALUE))
            .put("not an object")
            .put(JSONObject().put("id", "nourl").put("lastVisited", 1))
        File(dir, HistoryStore.FILE).writeText(JSONObject().put("version", 1).put("entries", items).toString())

        val store = store()
        assertEquals(listOf("future", "ok"), store.entries.map { it.id })
        assertEquals(now, store.entries[0].lastVisited) // a clock that ran ahead cannot pin an entry on top
        assertEquals(HistoryRules.MAX_VISITS, store.entries[0].visits)
        assertEquals("Fine title", store.entries[1].title)
        assertEquals(3, store.entries[1].visits)
        assertNull(store.problem)
    }

    @Test
    fun oversizedHistoryLoadsBounded() {
        val items = JSONArray()
        repeat(HistoryRules.MAX_ENTRIES + 100) { i ->
            items.put(JSONObject().put("id", "e$i").put("url", "https://example.com/$i").put("lastVisited", i.toLong()))
        }
        File(dir, HistoryStore.FILE).writeText(JSONObject().put("version", 1).put("entries", items).toString())
        val store = store()
        assertEquals(HistoryRules.MAX_ENTRIES, store.entries.size)
        assertEquals("e${HistoryRules.MAX_ENTRIES + 99}", store.entries.first().id) // newest kept
    }

    @Test
    fun damagedFilesAreKeptAsideAndClearRemovesThem() {
        File(dir, HistoryStore.FILE).writeText("{broken")
        val store = store()
        assertEquals(HistoryStore.Problem.UNREADABLE_KEPT, store.problem)
        assertTrue(store.entries.isEmpty())
        val kept = dir.listFiles()!!.filter { it.name.startsWith(HistoryStore.KEPT_PREFIX) }
        assertEquals(1, kept.size)
        assertEquals("{broken", kept.single().readText())

        assertTrue(store.recordVisit("https://example.com/after"))
        store.clear()
        store.awaitWrites()
        assertTrue(store.entries.isEmpty())
        assertNull(store.problem)
        assertEquals(0, saved().getJSONArray("entries").length())
        assertTrue(dir.listFiles()!!.none { it.name.startsWith(HistoryStore.KEPT_PREFIX) })
    }

    @Test
    fun tooLargeFileIsKeptAside() {
        File(dir, HistoryStore.FILE).writeText(" ".repeat((HistoryRules.MAX_BYTES + 1).toInt()))
        val store = store()
        assertEquals(HistoryStore.Problem.UNREADABLE_KEPT, store.problem)
        assertFalse(File(dir, HistoryStore.FILE).exists())
    }

    @Test
    fun newerVersionIsLeftUntouchedAndNothingIsRecorded() {
        val newer = """{"version":2,"entries":[{"id":"n","url":"https://example.com/n","lastVisited":1}]}"""
        File(dir, HistoryStore.FILE).writeText(newer)
        val store = store()
        assertEquals(HistoryStore.Problem.NEWER_VERSION, store.problem)
        assertTrue(store.readOnly)
        assertFalse(store.recordVisit("https://example.com/x"))
        store.clear()
        store.awaitWrites()
        assertEquals(newer, File(dir, HistoryStore.FILE).readText())
    }
}
