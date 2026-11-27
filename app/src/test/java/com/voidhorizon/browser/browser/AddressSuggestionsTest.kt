package com.voidhorizon.browser.browser

import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.HistoryEntry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class AddressSuggestionsTest {
    private val now = 1_800_000_000_000L
    private val day = 24L * 60 * 60 * 1000
    private fun visit(url: String, daysAgo: Long = 1, title: String = "") =
        HistoryEntry(url, url, title, now - daysAgo * day, 1)
    private fun mark(url: String, title: String = "") = Bookmark(url, url, title, 0)
    private fun urls(input: String, bookmarks: List<Bookmark> = emptyList(), history: List<HistoryEntry> = emptyList()) =
        AddressSuggestions.suggest(input, bookmarks, history, now).map { it.url }

    @Test
    fun siteFirstOffersTheRootOfAVisitedDeepPage() {
        val history = listOf(visit("https://www.youtube.com/watch?v=abc", title = "A video"))
        val rows = AddressSuggestions.suggest("you", emptyList(), history, now)
        assertEquals(listOf("https://www.youtube.com/"), rows.map { it.url })
        assertEquals("www.youtube.com", rows.single().shown)
        // The root was not visited, so the deep page's title is not shown for it.
        assertEquals("", rows.single().title)
        // Past the host, full addresses match and keep their title.
        val deep = AddressSuggestions.suggest("youtube.com/w", emptyList(), history, now)
        assertEquals(listOf("https://www.youtube.com/watch?v=abc"), deep.map { it.url })
        assertEquals("A video", deep.single().title)
    }

    @Test
    fun bookmarksComeFirstThenHistoryNewestFirstWithoutDuplicates() {
        val bookmarks = listOf(mark("https://example.org/long/page"), mark("https://example.net/"))
        val history = listOf(visit("https://example.com/a", 1), visit("https://example.net/x", 2), visit("https://exa.mple/", 3))
        assertEquals(listOf("https://example.net/", "https://example.org/long/page", "https://example.com/", "https://exa.mple/"),
            urls("exa", bookmarks, history))
    }

    @Test
    fun httpsIsPreferredAndHttpShowsItsScheme() {
        val rows = AddressSuggestions.suggest("site", listOf(mark("http://site.test/"), mark("https://site.test/")), emptyList(), now)
        assertEquals(listOf("https://site.test/", "http://site.test/"), rows.map { it.url })
        assertEquals(listOf("site.test", "http://site.test"), rows.map { it.shown })
    }

    @Test
    fun historyOlderThanNinetyDaysIsNotSuggested() {
        assertEquals(listOf("https://recent.test/"), urls("re", history = listOf(visit("https://recent.test/", 89))))
        assertEquals(emptyList<String>(), urls("ol", history = listOf(visit("https://old.test/", 91))))
    }

    @Test
    fun atMostFiveRows() {
        val history = (1..9L).map { visit("https://s$it.example/", it) }
        assertEquals(5, urls("s", history = history).size)
    }

    @Test
    fun hostMatchesWithoutCaseButThePathExactly() {
        val bookmarks = listOf(mark("https://docs.test/Guide"))
        assertEquals(listOf("https://docs.test/Guide"), urls("DOCS.test/G", bookmarks))
        assertEquals(emptyList<String>(), urls("docs.test/g", bookmarks))
    }

    @Test
    fun schemeAloneNeverCompletesButSchemeAndHostDo() {
        val bookmarks = listOf(mark("https://abc.test/"))
        assertEquals(emptyList<String>(), urls("https://", bookmarks))
        assertEquals(listOf("https://abc.test/"), urls("https://a", bookmarks))
    }

    @Test
    fun exactlyTypedAddressesAndUnsafeInputGiveNothing() {
        val history = listOf(visit("https://youtube.com/"))
        assertEquals(emptyList<String>(), urls("youtube.com", history = history))
        assertEquals(emptyList<String>(), urls("you tube", history = history))
        assertEquals(emptyList<String>(), urls("you‮", history = history))
        assertEquals(emptyList<String>(), urls("", history = history))
        assertEquals(emptyList<String>(), urls("y".repeat(AddressSuggestions.MAX_INPUT + 1), history = history))
    }

    @Test
    fun titlesAreNeverMatchedAndAreCleanedForDisplay() {
        val bookmarks = listOf(mark("https://bank.test/", "evil‮knab login"))
        assertEquals(emptyList<String>(), urls("login", bookmarks))
        val row = AddressSuggestions.suggest("bank", bookmarks, emptyList(), now).single()
        assertTrue(row.bookmark)
        assertTrue('‮' !in row.title)
    }

    @Test
    fun separateNetworkCredentialsAndOtherSchemesAreSkipped() {
        val history = listOf(visit("https://abc.onion/"), visit("https://user@abc.test/"), visit("ftp://abc.test/"))
        assertEquals(emptyList<String>(), urls("abc", history = history))
        assertNull(AddressSuggestions.rank("abc", "https://abc.i2p/"))
    }

    @Test
    fun portsAndLocalHostsWork() {
        val history = listOf(visit("http://localhost:8711/history/page.html?run=r1"))
        assertEquals(listOf("http://localhost:8711/"), urls("localhost:87", history = history))
        assertEquals(listOf("http://localhost:8711/history/page.html?run=r1"), urls("localhost:8711/hi", history = history))
    }

    @Test
    fun bug109MobileSitesMatchWithoutTheirMPrefix() {
        val history = listOf(visit("https://m.youtube.com/watch?v=abc", title = "A video"))
        val rows = AddressSuggestions.suggest("you", emptyList(), history, now)
        assertEquals(listOf("https://m.youtube.com/"), rows.map { it.url })
        // The row still shows the real host.
        assertEquals("m.youtube.com", rows.single().shown)
        assertEquals(listOf("https://m.youtube.com/"), urls("m.you", history = history))
        assertEquals(listOf("https://m.youtube.com/watch?v=abc"), urls("youtube.com/w", history = history))
        assertEquals(listOf("https://m.youtube.com/"), urls("you", listOf(mark("https://m.youtube.com/"))))
        // What remains must still be a domain: m.com is not "com", www.org is not "org".
        assertEquals(emptyList<String>(), urls("co", history = listOf(visit("https://m.com/"))))
        assertEquals(emptyList<String>(), urls("or", history = listOf(visit("https://www.org/"))))
        assertNull(AddressSuggestions.trimTrivial("mobile.example.com"))
        assertEquals("example.com:8080/a", AddressSuggestions.trimTrivial("M.example.com:8080/a"))
    }

    @Test
    fun bingSearchesOnlyOnSubmissionWithAnEncodedQuery() {
        assertEquals(AddressResult.Navigate("https://www.bing.com/search?q=void+horizon+%26+tea"),
            AddressInput.resolve("void horizon & tea", SearchProvider.BING))
        assertEquals(AddressResult.Navigate("https://example.com/"), AddressInput.resolve("example.com", SearchProvider.BING))
        assertTrue(AddressInput.resolve("abc.onion search", SearchProvider.BING) is AddressResult.SeparateNetwork)
    }
}
