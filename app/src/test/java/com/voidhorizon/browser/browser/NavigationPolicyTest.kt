package com.voidhorizon.browser.browser

import com.voidhorizon.browser.browser.NavigationPolicy.Decision
import org.junit.Assert.assertEquals
import org.junit.Test

class NavigationPolicyTest {

    @Test
    fun webAndEngineInternalNavigationsAreAllowed() {
        assertEquals(Decision.Allow, NavigationPolicy.decide("https://example.com/"))
        assertEquals(Decision.Allow, NavigationPolicy.decide("http://localhost:8711/x"))
        assertEquals(Decision.Allow, NavigationPolicy.decide("about:blank"))
    }

    @Test
    fun externalSchemesAreNeverAutoLaunched() {
        assertEquals(Decision.DenyExternalScheme("intent"), NavigationPolicy.decide("intent://x#Intent;package=com.evil;end"))
        assertEquals(Decision.DenyExternalScheme("market"), NavigationPolicy.decide("market://details?id=x"))
        assertEquals(Decision.DenyExternalScheme("tel"), NavigationPolicy.decide("tel:123"))
        assertEquals(Decision.DenyExternalScheme("file"), NavigationPolicy.decide("file:///data/data/x"))
        assertEquals(Decision.DenyExternalScheme("unknown"), NavigationPolicy.decide("no-scheme-here"))
    }

    @Test
    fun linksToOnionAndI2pAreStopped() {
        assertEquals(
            Decision.DenySeparateNetwork(AddressResult.Network.TOR),
            NavigationPolicy.decide("http://abc.onion/"),
        )
        assertEquals(
            Decision.DenySeparateNetwork(AddressResult.Network.I2P),
            NavigationPolicy.decide("https://x.i2p/page"),
        )
    }
}
