package com.voidhorizon.browser.download

import com.voidhorizon.browser.download.ImageRules.Kind
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream

class ImageRulesTest {
    @Test fun httpsAlwaysPlainHttpOnlyLoopbackOrTheSameHttpSite() {
        assertTrue(ImageRules.schemeAllowed("https://cdn.example/p.png", "https://news.example/"))
        assertTrue(ImageRules.schemeAllowed("https://cdn.example/p.png", "http://old.example/"))
        assertFalse(ImageRules.schemeAllowed("http://cdn.example/p.png", "https://news.example/"))
        assertTrue(ImageRules.schemeAllowed("http://old.example/p.png", "http://old.example/page"))
        assertTrue(ImageRules.schemeAllowed("http://OLD.example/p.png", "http://old.example/page"))
        assertFalse(ImageRules.schemeAllowed("http://cdn.old.example/p.png", "http://old.example/page"))
        for (loop in listOf("http://localhost:8724/i.png", "http://127.0.0.1:8724/i.png", "http://[::1]:8724/i.png",
            "http://a.localhost/i.png")) {
            assertTrue(loop, ImageRules.schemeAllowed(loop, "https://news.example/"))
        }
        assertFalse(ImageRules.schemeAllowed("http://127.0.0.1.example/i.png", "https://news.example/"))
    }

    @Test fun onlyPlainWebAddressesWithoutCredentials() {
        for (bad in listOf("ftp://cdn.example/p.png", "data:image/png;base64,AAAA", "blob:https://a.example/1",
            "javascript:alert(1)", "https://user:pw@cdn.example/p.png", "https://cdn.example/a b.png",
            "https://cdn.example/\u0000.png", "https:///p.png", "https://cdn.example/" + "x".repeat(ImageRules.MAX_URL))) {
            assertFalse(bad.take(40), ImageRules.schemeAllowed(bad, "https://news.example/"))
        }
    }

    @Test fun redirectsResolveAgainstTheCurrentAddress() {
        val from = "https://cdn.example/img/a.png?x=1"
        assertEquals("https://cdn.example/img/b.png", ImageRules.redirectTarget(from, 302, "b.png"))
        assertEquals("https://cdn.example/c.png", ImageRules.redirectTarget(from, 301, "/c.png"))
        assertEquals("https://other.example/d.png", ImageRules.redirectTarget(from, 307, " https://other.example/d.png "))
        assertEquals("http://cdn.example/e.png", ImageRules.redirectTarget(from, 308, "http://cdn.example/e.png"))
        for (status in listOf(301, 302, 303, 307, 308)) assertTrue(ImageRules.isRedirect(status))
        assertFalse(ImageRules.isRedirect(200))
        assertFalse(ImageRules.isRedirect(304))
        assertNull(ImageRules.redirectTarget(from, 200, "/c.png"))
        assertNull(ImageRules.redirectTarget(from, 302, null))
        assertNull(ImageRules.redirectTarget(from, 302, ""))
        assertNull(ImageRules.redirectTarget(from, 302, "javascript:alert(1)"))
        assertNull(ImageRules.redirectTarget(from, 302, "data:image/png;base64,AAAA"))
        assertNull(ImageRules.redirectTarget(from, 302, "https://u:p@cdn.example/x.png"))
        assertNull(ImageRules.redirectTarget(from, 302, "/" + "x".repeat(ImageRules.MAX_URL)))
    }

    @Test fun copyTrustsTheFirstBytesNotTheServer() {
        fun bytes(vararg b: Int) = ByteArray(b.size) { b[it].toByte() }
        assertEquals(Kind.PNG, ImageRules.sniff(bytes(0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 0)))
        assertEquals(Kind.JPEG, ImageRules.sniff(bytes(0xFF, 0xD8, 0xFF, 0xE0)))
        assertEquals(Kind.GIF, ImageRules.sniff("GIF89a....".toByteArray()))
        assertEquals(Kind.GIF, ImageRules.sniff("GIF87a....".toByteArray()))
        assertEquals(Kind.WEBP, ImageRules.sniff("RIFF\u0000\u0000\u0000\u0000WEBPVP8 ".toByteArray(Charsets.ISO_8859_1)))
        assertNull(ImageRules.sniff("<svg xmlns='http://www.w3.org/2000/svg'/>".toByteArray()))
        assertNull(ImageRules.sniff("<html><body>not an image".toByteArray()))
        assertNull(ImageRules.sniff("RIFF\u0000\u0000\u0000\u0000WAVEfmt ".toByteArray(Charsets.ISO_8859_1)))
        assertNull(ImageRules.sniff(bytes(0x89, 0x50, 0x4E)))
        assertNull(ImageRules.sniff(ByteArray(0)))
        assertEquals("image/png", Kind.PNG.mime)
        assertEquals("jpg", Kind.JPEG.extension)
    }

    @Test fun boundedReadStopsPastTheLimit() {
        val exact = ImageRules.readBounded(ByteArrayInputStream(ByteArray(200_000) { 7 }), 200_000)
        assertFalse(exact.tooLarge)
        assertArrayEquals(ByteArray(200_000) { 7 }, exact.bytes)
        val over = ImageRules.readBounded(ByteArrayInputStream(ByteArray(200_001)), 200_000)
        assertTrue(over.tooLarge)
        assertNull(over.bytes)
    }
}
