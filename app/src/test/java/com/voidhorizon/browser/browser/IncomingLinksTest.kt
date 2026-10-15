package com.voidhorizon.browser.browser

import com.voidhorizon.browser.browser.AddressResult.Navigate
import com.voidhorizon.browser.browser.AddressResult.Network
import com.voidhorizon.browser.browser.Incoming.Open
import com.voidhorizon.browser.browser.Incoming.Shared
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class IncomingLinksTest {

    @Test
    fun viewAcceptsOnlyHttpAndHttps() {
        assertEquals(Open("https://example.com/a?b=1#c"), IncomingLinks.view("https://example.com/a?b=1#c"))
        assertEquals(Open("HTTP://localhost:8711/cold.html"), IncomingLinks.view("HTTP://localhost:8711/cold.html"))
        for (hostile in listOf(
            "javascript:alert(1)", "file:///sdcard/Download/x.html", "content://com.example/x",
            "intent://x#Intent;component=com.example/.A;end", "data:text/html,<b>x</b>", "ftp://example.com/",
            "about:config", "chrome://x", "resource://android/assets/shield/", "moz-extension://x",
            "view-source:https://example.com/", "jar:file:///x!/y", " https://example.com/",
            "https://exa mple.com/", "https://example.com/‮gpj.exe", "https://example.com/\n",
            "", "https:",
        )) {
            val parsed = IncomingLinks.view(hostile)
            if (hostile == "https:") {
                // Passes the scheme gate; AddressInput then refuses it locally (InvalidAddress).
                assertEquals(AddressResult.InvalidAddress, AddressInput.resolve((parsed as Open).url))
            } else {
                assertNull(hostile, parsed)
            }
        }
        assertNull(IncomingLinks.view(null))
        assertNull(IncomingLinks.view("https://example.com/" + "a".repeat(IncomingLinks.MAX_URL)))
    }

    @Test
    fun viewedLinksStillGoThroughTheAddressRules() {
        fun resolved(data: String) = AddressInput.resolve((IncomingLinks.view(data) as Open).url)
        assertEquals(Navigate("https://example.com/"), resolved("https://EXAMPLE.com"))
        assertEquals(AddressResult.SeparateNetwork(Network.TOR), resolved("http://abcdefghij.onion/"))
        assertEquals(AddressResult.SeparateNetwork(Network.I2P), resolved("https://example.i2p/x"))
        // Credentials are dropped by normalization; the visible address is the real host.
        assertEquals(Navigate("https://evil.example/"), resolved("https://bank.example@evil.example/"))
    }

    @Test
    fun sendExtractsTheFirstLinkAndNeverSearchesByItself() {
        assertEquals(Shared("https://example.com/a", true), IncomingLinks.send("text/plain", "Look: https://example.com/a."))
        assertEquals(Shared("https://example.com/(x", true), IncomingLinks.send("text/plain", "(https://example.com/(x)"))
        assertEquals(Shared("http://localhost:8711/cold.html?run=r", true), IncomingLinks.send("TEXT/PLAIN", "http://localhost:8711/cold.html?run=r"))
        assertEquals(Shared("a quick note", false), IncomingLinks.send("text/plain", "  a\n quick\tnote "))
        assertEquals(Shared("visit example.onion now", false), IncomingLinks.send("text/plain", "visit example.onion now"))
        // Shared text that mentions .onion is refused locally even when the user taps Search.
        assertEquals(AddressResult.SeparateNetwork(Network.TOR), AddressInput.resolve("visit example.onion now"))
    }

    @Test
    fun sendRefusesOtherTypesEmptyOversizedAndStripsDirectionControls() {
        assertNull(IncomingLinks.send("text/html", "https://example.com/"))
        assertNull(IncomingLinks.send("image/png", "https://example.com/"))
        assertNull(IncomingLinks.send(null, "https://example.com/"))
        assertNull(IncomingLinks.send("text/plain", null))
        assertNull(IncomingLinks.send("text/plain", " \n\t "))
        assertNull(IncomingLinks.send("text/plain", "x".repeat(IncomingLinks.MAX_SHARED + 1)))
        // A right-to-left override would display "txt.exe" for this text; the marks are removed.
        assertEquals(Shared("abc exe.txt", false), IncomingLinks.send("text/plain", "abc ‮exe.txt‬"))
        assertEquals(Shared("plain text", false), IncomingLinks.send("text/plain", "plain\u0000 \u0007text"))
    }
}
