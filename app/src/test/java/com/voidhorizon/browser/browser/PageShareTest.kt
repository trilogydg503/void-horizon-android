package com.voidhorizon.browser.browser

import org.junit.Assert.*
import org.junit.Test

class PageShareTest {
    @Test fun unsafeAddressesNeverShare() {
        listOf("", "about:blank", "file:///test", "javascript:alert(1)", "https://user:pw@example.com/", "https://hidden.onion/", "https://hidden.i2p/", "https://example.com:99999/", "https://example.com/a\n", "https://example.com/%zz").forEach { assertNull(it, PageShare.url(it)) }
        assertNull(PageShare.url("https://example.com/" + "x".repeat(8200)))
    }
    @Test fun titlesAreBoundedPlainText() {
        assertEquals("A B C", PageShare.title(" A\u0007\u202eB \n\t C "))
        assertEquals(200, PageShare.title("a".repeat(500)).length)
        assertEquals("https://example.com/", PageShare.titleAndLink("", "https://example.com/"))
    }
    @Test fun aPagesOwnShareKeepsItsTextAndLinkOnce() {
        val link = "https://youtu.be/abc?si=x"
        assertEquals(link, PageShare.fromPage("Video", null, link))
        assertEquals("Look\n$link", PageShare.fromPage("Video", " Look ", link))
        assertEquals("Look $link", PageShare.fromPage(null, "Look $link", link))
        assertEquals("Only words", PageShare.fromPage("Video", "Only words", ""))
        assertEquals("Video", PageShare.fromPage("Video", null, null))
        assertNull(PageShare.fromPage(null, "", null))
    }
    @Test fun aPagesOwnShareNeverHandsOverAnUnsafeLinkOrHiddenCharacters() {
        listOf("https://user:pw@example.com/", "file:///sdcard/x", "javascript:alert(1)", "https://hidden.onion/")
            .forEach { assertNull(it, PageShare.fromPage("t", "words", it)) }
        assertEquals("AB", PageShare.fromPage(null, "A\u202e\u0007B", null))
        assertTrue(PageShare.fromPage(null, "a".repeat(50_000), null)!!.length <= 10_001)
    }
    @Test fun desktopAmazonAndYoutubeCases() {
        assertEquals("https://www.amazon.com/dp/B0ABCDEF12", PageShare.clean("https://www.amazon.com/name/dp/B0ABCDEF12/ref=x?th=1"))
        assertEquals("https://www.amazon.co.uk/dp/B0ABCDEF12", PageShare.clean("https://www.amazon.co.uk/gp/product/B0ABCDEF12?psc=1"))
        assertNull(PageShare.clean("https://evil-amazon.com/dp/B0ABCDEF12?x=1"))
        assertEquals("https://www.youtube.com/watch?v=abc&t=42", PageShare.clean("https://www.youtube.com/watch?v=abc&si=x&pp=y&t=42&feature=share"))
        assertEquals("https://youtu.be/abc?t=42&list=PL1&index=2", PageShare.clean("https://youtu.be/abc?t=42&list=PL1&index=2&si=x"))
    }
    @Test fun retainedQueryBytesAndFragmentsNeverChange() {
        val raw = "https://www.youtube.com/redirect?q=https%3A%2F%2Fexample.com%2F%3Fx%3D1%26si%3Dkeep&si=x#part"
        assertEquals(raw.replace("&si=x", ""), PageShare.clean(raw))
        assertEquals("https://news.example/story?id=7&unknown=one&unknown=two&empty=#part", PageShare.clean("https://news.example/story?id=7&utm_source=x&unknown=one&unknown=two&empty=&fbclid=z#part"))
        assertEquals("https://example.com/?q=a%20b+z", PageShare.clean("https://example.com/?q=a%20b+z&%75tm_source=x"))
        assertNull(PageShare.clean("https://shop.example/?si=keep&ref=keep"))
        assertNull(PageShare.clean("https://youtube.com.attacker.test/?si=keep&pp=keep"))
    }
}
