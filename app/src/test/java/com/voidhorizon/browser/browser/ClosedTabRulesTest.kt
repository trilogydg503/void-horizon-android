package com.voidhorizon.browser.browser

import org.junit.Assert.*
import org.junit.Test

class ClosedTabRulesTest {
    @Test fun refusesPrivateUnsafeAndCredentialAddresses() {
        val before = listOf("https://example.com/")
        assertSame(before, ClosedTabRules.push(before, "https://private.example/", true))
        listOf("", "about:blank", "data:text/plain,test", "file:///test", "https://user:pw@example.com/", "https://hidden.onion/", "https://hidden.i2p/").forEach {
            assertSame(it, before, ClosedTabRules.push(before, it, false))
        }
    }
    @Test fun keepsExactly25InCloseOrderIncludingDuplicates() {
        var entries = emptyList<String>()
        repeat(30) { entries = ClosedTabRules.push(entries, "https://example.com/$it", false) }
        assertEquals(25, entries.size)
        assertEquals("https://example.com/29", entries.first())
        assertEquals("https://example.com/5", entries.last())
        assertEquals(2, ClosedTabRules.push(entries, entries.first(), false).count { it == entries.first() })
    }
}
