package com.voidhorizon.browser.engine

import org.junit.Assert.assertEquals
import org.junit.Test
import org.mozilla.geckoview.ContentBlocking

class CookiePolicyTest {
    @Test
    fun offKeepsGeckoIsolationExplicitly() {
        assertEquals(ContentBlocking.CookieBehavior.ACCEPT_FIRST_PARTY_AND_ISOLATE_OTHERS, CookiePolicy.behavior(false))
        assertEquals(5, CookiePolicy.behavior(false))
    }

    @Test
    fun onAcceptsOnlyFirstPartyCookies() {
        assertEquals(ContentBlocking.CookieBehavior.ACCEPT_FIRST_PARTY, CookiePolicy.behavior(true))
        assertEquals(1, CookiePolicy.behavior(true))
    }
}
