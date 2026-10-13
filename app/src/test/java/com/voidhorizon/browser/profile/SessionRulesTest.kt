package com.voidhorizon.browser.profile

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class SessionRulesTest {
    @Test fun savedAddressesCannotBecomeSearchesOrPrivilegedNavigations() {
        listOf("", "https://example.com/a?q=1", "http://localhost:8711/cold.html").forEach {
            assertTrue(it, SessionRules.acceptableUrl(it))
        }
        listOf("search words", "javascript:alert(1)", "file:///data/x", "about:blank",
            "https://a.onion/", "https://a%2eonion/", "https://a.i2p/", "https://bad host/",
            "https://example.com/" + "x".repeat(4096)).forEach {
            assertFalse(it, SessionRules.acceptableUrl(it))
        }
    }

    @Test fun orderAndSelectionMustFitTheBoundedSession() {
        val tab = SavedTab("https://example.com/", "Example")
        assertTrue(SessionRules.acceptable(SavedSession(listOf(tab, SavedTab("", "")), 1)))
        assertFalse(SessionRules.acceptable(SavedSession(emptyList(), 0)))
        assertFalse(SessionRules.acceptable(SavedSession(List(33) { tab }, 0)))
        assertFalse(SessionRules.acceptable(SavedSession(listOf(tab), -1)))
        assertFalse(SessionRules.acceptable(SavedSession(listOf(tab), 1)))
    }
}
