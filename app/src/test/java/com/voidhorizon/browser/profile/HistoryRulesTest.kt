package com.voidhorizon.browser.profile

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.GeckoSession.HistoryDelegate

class HistoryRulesTest {

    private fun entry(n: Int, time: Long = n.toLong(), url: String = "https://example.com/$n") =
        HistoryEntry("id$n", url, "", time, 1)

    @Test
    fun onlyCommittedTopLevelVisitsAreRecordable() {
        val top = HistoryDelegate.VISIT_TOP_LEVEL
        assertTrue(HistoryRules.recordable(top))
        assertTrue(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_TEMPORARY))
        assertTrue(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_PERMANENT))
        assertFalse(HistoryRules.recordable(0)) // subframe
        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_SOURCE))
        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_SOURCE_PERMANENT))
        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_UNRECOVERABLE_ERROR))
    }

    @Test
    fun onlyOrdinaryWebAddresses() {
        assertTrue(HistoryRules.acceptableUrl("https://example.com/a?b=c#d"))
        listOf("", "about:blank", "javascript:alert(1)", "file:///sdcard/x", "https://abc.onion/",
            "https://abc%2ei2p/", "https://bad host/", "https://example.com/" + "a".repeat(5_000),
        ).forEach { assertFalse(it, HistoryRules.acceptableUrl(it)) }
    }

    @Test
    fun titlesAreOneSafeBoundedLine() {
        assertEquals("A title", HistoryRules.cleanTitle("  A\n\t title "))
        assertEquals("evil txt", HistoryRules.cleanTitle("evil‮txt"))
        assertEquals("a b", HistoryRules.cleanTitle("a⁦\u0007b"))
        assertEquals(BookmarkRules.MAX_TITLE, HistoryRules.cleanTitle("x".repeat(1_000)).length)
        assertEquals("", HistoryRules.cleanTitle(null))
    }

    @Test
    fun aVisitMovesTheAddressToTheTopAndCountsIt() {
        var ids = 0
        val newId = { "new${ids++}" }
        var list = HistoryRules.afterVisit(emptyList(), "https://a.test/", 10, newId)
        list = HistoryRules.afterVisit(list, "https://b.test/", 20, newId)
        list = HistoryRules.afterVisit(list, "https://a.test/", 30, newId)
        assertEquals(listOf("https://a.test/", "https://b.test/"), list.map { it.url })
        assertEquals(2, list[0].visits)
        assertEquals(30L, list[0].lastVisited)
        assertEquals("new0", list[0].id) // same entry, not a duplicate
    }

    @Test
    fun historyStaysBoundedByCountAndSize() {
        val many = (0 until HistoryRules.MAX_ENTRIES + 50).map { entry(it) }
        val trimmed = HistoryRules.trim(many)
        assertEquals(HistoryRules.MAX_ENTRIES, trimmed.size)
        assertEquals(many.first(), trimmed.first()) // newest kept, oldest dropped

        val big = (0 until 2_000).map { entry(it, url = "https://example.com/$it/" + "p".repeat(3_000)) }
        val fitted = HistoryRules.trim(big)
        assertTrue(fitted.size < big.size)
        assertTrue(fitted.sumOf { HistoryRules.estimatedBytes(it) } <= HistoryRules.MAX_BYTES)
    }

    @Test
    fun loadedRecordsKeepTheNewestPerAddressAndId() {
        val normalized = HistoryRules.normalize(listOf(
            entry(1, time = 5, url = "https://dup.test/"),
            entry(2, time = 9, url = "https://dup.test/"),
            entry(3, time = 7),
            HistoryEntry("id3", "https://other.test/", "", 1, 1),
        ))
        assertEquals(listOf("id2", "id3"), normalized.map { it.id })
        assertEquals(listOf(9L, 7L), normalized.map { it.lastVisited })
    }
}
