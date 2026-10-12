package com.voidhorizon.spike.gecko

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class SpikeCasesTest {

    @Test
    fun onlyAllowListedCasesResolve() {
        assertEquals("/cold.html", SpikeCases.casePath("cold"))
        assertEquals("/ws.html", SpikeCases.casePath("ws"))
        assertNull(SpikeCases.casePath("https://example.com"))
        assertNull(SpikeCases.casePath("../etc"))
    }

    @Test
    fun runIdsAreStrict() {
        assertTrue(SpikeCases.isValidRunId("gk-cold_1"))
        assertFalse(SpikeCases.isValidRunId(""))
        assertFalse(SpikeCases.isValidRunId("x&y=z"))
        assertFalse(SpikeCases.isValidRunId("a".repeat(41)))
    }

    @Test
    fun gatesAndUrls() {
        assertEquals(setOf("none", "installed", "ready"), SpikeCases.GATES)
        assertEquals("http://localhost:8711/sw.html?run=r1", SpikeCases.fixtureUrl("/sw.html", "r1"))
    }
}
