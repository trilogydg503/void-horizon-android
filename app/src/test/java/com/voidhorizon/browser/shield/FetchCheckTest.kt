package com.voidhorizon.browser.shield

import org.junit.Assert.assertEquals
import org.junit.Test

class FetchCheckTest {
    private val asked = "http://cdn.example/p.png?x=1"

    @Test fun allowedOnlyForTheAskedAddressOrItsHttpsUpgrade() {
        assertEquals(FetchCheck.Allowed(asked, off = false), FetchCheck.parse("allow", asked, asked))
        assertEquals(FetchCheck.Allowed("https://cdn.example/p.png?x=1", off = false),
            FetchCheck.parse("allow", "https://cdn.example/p.png?x=1", asked))
        assertEquals(FetchCheck.Allowed(asked, off = true), FetchCheck.parse("off", asked, asked))
        for (other in listOf(null, "", "https://evil.example/p.png", "http://cdn.example/p.png", "https://cdn.example/p.png?x=2")) {
            assertEquals(other.toString(), FetchCheck.Unavailable, FetchCheck.parse("allow", other, asked))
        }
        // An HTTPS address is never "upgraded" to something else.
        val secure = "https://cdn.example/p.png"
        assertEquals(FetchCheck.Unavailable, FetchCheck.parse("allow", "https://cdn.example/q.png", secure))
    }

    @Test fun closedVocabulary() {
        assertEquals(FetchCheck.Blocked, FetchCheck.parse("blocked", null, asked))
        assertEquals(FetchCheck.Blocked, FetchCheck.parse("blocked", asked, asked))
        assertEquals(FetchCheck.PageChanged, FetchCheck.parse("page-changed", null, asked))
        assertEquals(FetchCheck.Invalid, FetchCheck.parse("invalid", null, asked))
        assertEquals(FetchCheck.Unavailable, FetchCheck.parse("unavailable", null, asked))
        for (odd in listOf("", "ALLOW", "allowed", "maybe", "<script>")) {
            assertEquals(odd, FetchCheck.Unavailable, FetchCheck.parse(odd, asked, asked))
        }
    }
}
