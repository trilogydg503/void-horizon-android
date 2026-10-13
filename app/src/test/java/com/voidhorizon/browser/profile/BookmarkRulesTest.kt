package com.voidhorizon.browser.profile

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class BookmarkRulesTest {

    @Test
    fun onlyOrdinaryWebAddressesAreKept() {
        assertTrue(BookmarkRules.acceptableUrl("https://example.com/a?b=1"))
        assertTrue(BookmarkRules.acceptableUrl("http://localhost:8711/cold.html"))
        assertFalse(BookmarkRules.acceptableUrl(""))
        assertFalse(BookmarkRules.acceptableUrl("javascript:alert(1)"))
        assertFalse(BookmarkRules.acceptableUrl("file:///data/data/x"))
        assertFalse(BookmarkRules.acceptableUrl("intent://x#Intent;end"))
        assertFalse(BookmarkRules.acceptableUrl("about:blank"))
        assertFalse(BookmarkRules.acceptableUrl("http://abc.onion/"))
        assertFalse(BookmarkRules.acceptableUrl("https://x.i2p/"))
        assertFalse(BookmarkRules.acceptableUrl("https://example.com/" + "a".repeat(BookmarkRules.MAX_URL)))
    }

    @Test
    fun titlesAreOneBoundedLineWithTheAddressAsFallback() {
        assertEquals("Hello world", BookmarkRules.cleanTitle("  Hello\n\t world ", "https://e.com/"))
        assertEquals("https://e.com/", BookmarkRules.cleanTitle("   ", "https://e.com/"))
        assertEquals("https://e.com/", BookmarkRules.cleanTitle(null, "https://e.com/"))
        assertEquals(BookmarkRules.MAX_TITLE, BookmarkRules.cleanTitle("x".repeat(1000), "https://e.com/").length)
    }
}
