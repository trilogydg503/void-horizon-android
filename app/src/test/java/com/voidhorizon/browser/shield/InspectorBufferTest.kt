package com.voidhorizon.browser.shield

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test

class InspectorBufferTest {
    private fun request(i: Int) = InspectedRequest(1_000L + i, "blocked", "script", "https://example.com", "third")

    @Test
    fun keepsTheNewest200FirstAndCountsDiscarded() {
        val buffer = InspectorBuffer()
        repeat(205) { buffer.add(request(it)) }
        assertEquals(200, buffer.entries.size)
        assertEquals(5, buffer.discarded)
        assertEquals(1_204L, buffer.entries.first().time)
        assertEquals(1_005L, buffer.entries.last().time)
        buffer.clear()
        assertEquals(0, buffer.entries.size)
        assertEquals(0, buffer.discarded)
    }

    @Test
    fun acceptsShieldsRedactedVocabulary() {
        for (target in listOf("https://example.co.uk", "wss://example.org", "http · IP address", "http · local name",
                "https · separate network", "https · unlisted site", "data", "blob", "other scheme", "unreadable address")) {
            assertNotNull(target, InspectorBuffer.parse(1, "allowed", "image", target, "unknown"))
        }
        for (action in InspectorBuffer.ACTIONS) assertNotNull(action, InspectorBuffer.parse(1, action, "other", "data", "first"))
    }

    @Test
    fun dropsAnythingThatCouldCarryAPathQueryOrMarkup() {
        for (target in listOf("https://example.com/path", "https://example.com?q=1", "https://user@example.com",
                "https://example.com:8443", "https://EXAMPLE.com", "javascript:alert(1)", "", "x".repeat(300),
                "https · IP address 1.2.3.4", "<b>https://example.com</b>")) {
            assertNull(target, InspectorBuffer.parse(1, "blocked", "script", target, "third"))
        }
        assertNull(InspectorBuffer.parse(1, "maybe", "script", "data", "third"))
        assertNull(InspectorBuffer.parse(1, "blocked", "<script>", "data", "third"))
        assertNull(InspectorBuffer.parse(1, "blocked", "script", "data", "second"))
        assertNull(InspectorBuffer.parse(0, "blocked", "script", "data", "third"))
    }
}
