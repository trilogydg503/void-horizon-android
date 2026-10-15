package com.voidhorizon.browser.browser

import org.junit.Assert.*
import org.junit.Test

class PrivateTransportTest {
    @Test fun privateConsentCannotBeInheritedFromAnEngineException() {
        for (uri in listOf("http://example.com/", "ws://example.com/", "http://localhost.evil/", "http://127.0.0.1.evil/")) {
            assertTrue(uri, PrivateTransport.insecure(uri, true))
            assertTrue(uri, PrivateTransport.blocked(uri, true, shieldActive = false))
            assertFalse(uri, PrivateTransport.blocked(uri, false, shieldActive = false))
        }
    }
    @Test fun activeShieldUpgradesPrivateHttpInsteadOfRefusingIt() {
        for (uri in listOf("http://example.com/", "http://one.vh-http.invalid:8716/page")) {
            assertFalse(uri, PrivateTransport.blocked(uri, true, shieldActive = true))
        }
        for (uri in listOf("ws://example.com/", "http://bad host/")) {
            assertTrue(uri, PrivateTransport.blocked(uri, true, shieldActive = true))
        }
    }
    @Test fun upgradedRequestKeepsItsEndpoint() {
        assertEquals(PrivateTransport.endpoint("http://Example.com/a"), PrivateTransport.endpoint("https://example.com/b"))
        assertEquals("one.vh-http.invalid:8716", PrivateTransport.endpoint("https://one.vh-http.invalid:8716/page"))
        assertNotEquals(PrivateTransport.endpoint("http://example.com/"), PrivateTransport.endpoint("https://example.com:8443/"))
        assertNull(PrivateTransport.endpoint(null))
    }
    @Test fun secureAndLoopbackRequestsAreUnaffected() {
        for (uri in listOf("https://example.com/", "wss://example.com/", "http://localhost:8711/", "http://127.0.0.1:8712/", "http://[::1]/")) {
            assertFalse(uri, PrivateTransport.insecure(uri, true))
            assertFalse(uri, PrivateTransport.blocked(uri, true, shieldActive = false))
        }
    }
}
