package com.voidhorizon.browser.permissions

import org.junit.Assert.*
import org.junit.Test

class PermissionOriginTest {
    @Test fun canonicalizesOnlyExactSecureOrigins() {
        assertEquals("https://example.com", PermissionOrigin.parse("https://EXAMPLE.com:443/path?secret=1"))
        assertEquals("https://example.com:444", PermissionOrigin.parse("https://example.com:444/"))
        assertEquals("http://localhost:8715", PermissionOrigin.parse("http://localhost:8715/page"))
        assertNotEquals(PermissionOrigin.parse("https://example.com"), PermissionOrigin.parse("https://example.com.evil.test"))
        assertNotEquals(PermissionOrigin.parse("http://localhost:8715"), PermissionOrigin.parse("http://localhost:8716"))
    }
    @Test fun rejectsHostileOrInsecureOrigins() {
        listOf("http://example.com", "https://user:pass@example.com", "https://example.com.", "https://a.onion", "https://a.i2p", "file:///test", "data:text/html,hi", "https://example.com:99999", "https://ex%61mple.com", "https://example.com\\evil", "https://example.com\n", "https://example.com:0").forEach {
            assertNull(it, PermissionOrigin.parse(it))
        }
    }
}
