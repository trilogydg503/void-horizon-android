package com.voidhorizon.browser.browser

import org.junit.Assert.*
import org.junit.Test

class PrivateTransportTest {
    @Test fun privateConsentCannotBeInheritedFromAnEngineException() {
        for (uri in listOf("http://example.com/", "ws://example.com/", "http://localhost.evil/", "http://127.0.0.1.evil/")) {
            assertTrue(uri, PrivateTransport.blocked(uri, true))
            assertFalse(uri, PrivateTransport.blocked(uri, false))
        }
    }
    @Test fun secureAndLoopbackRequestsAreUnaffected() {
        for (uri in listOf("https://example.com/", "wss://example.com/", "http://localhost:8711/", "http://127.0.0.1:8712/", "http://[::1]/")) {
            assertFalse(uri, PrivateTransport.blocked(uri, true))
        }
    }
}
