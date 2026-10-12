package com.voidhorizon.spike.webview

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class SpikeRulesTest {

    @Test
    fun blocksAdsAndTrackOnThirdPartyFixture() {
        assertTrue(SpikeRules.isBlocked("http://127.0.0.1:8712/ads/blocked.js?run=r1&case=x"))
        assertTrue(SpikeRules.isBlocked("http://127.0.0.1:8712/track/beacon"))
        assertTrue(SpikeRules.isBlocked("HTTP://127.0.0.1:8712/ads/pixel.gif"))
        assertTrue(SpikeRules.isBlocked("ws://127.0.0.1:8712/ads/socket"))
    }

    @Test
    fun allowsOkPathsAndFirstParty() {
        assertFalse(SpikeRules.isBlocked("http://127.0.0.1:8712/ok/allowed.js"))
        assertFalse(SpikeRules.isBlocked("http://127.0.0.1:8712/adsx/not-a-prefix"))
        assertFalse(SpikeRules.isBlocked("http://localhost:8711/ads/same-path-first-party"))
        assertFalse(SpikeRules.isBlocked("http://127.0.0.1:8711/ads/other-port"))
    }

    @Test
    fun doesNotMatchLookalikesOrJunk() {
        assertFalse(SpikeRules.isBlocked("http://127.0.0.1.evil.test:8712/ads/x"))
        assertFalse(SpikeRules.isBlocked("http://evil.test/?u=http://127.0.0.1:8712/ads/x"))
        assertFalse(SpikeRules.isBlocked("data:text/html,<p>hi"))
        assertFalse(SpikeRules.isBlocked("not a url at all"))
        assertFalse(SpikeRules.isBlocked(""))
    }

    @Test
    fun casesAndRunIdsAreAllowListed() {
        assertEquals("/cold.html", SpikeRules.casePath("cold"))
        assertNull(SpikeRules.casePath("https://example.com"))
        assertNull(SpikeRules.casePath("../etc"))
        assertTrue(SpikeRules.isValidRunId("r1-cold_2"))
        assertFalse(SpikeRules.isValidRunId(""))
        assertFalse(SpikeRules.isValidRunId("r1&x=y"))
        assertFalse(SpikeRules.isValidRunId("a".repeat(41)))
        assertEquals("http://localhost:8711/cold.html?run=r1", SpikeRules.fixtureUrl("/cold.html", "r1"))
    }
}
