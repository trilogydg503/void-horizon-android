package com.voidhorizon.browser.engine

import org.junit.Assert.*
import org.junit.Test

class PageTextSizeTest {
    @Test fun absentUnknownAndWrongTypesFollowAndroid() {
        listOf(null, "", "500%", "largest", 200, true).forEach { assertEquals(PageTextSize.SYSTEM, PageTextSize.read(it)) }
    }
    @Test fun everyStoredChoiceRoundTrips() {
        PageTextSize.entries.forEach { assertEquals(it, PageTextSize.read(it.name)) }
    }
    @Test fun fixedSizesHavePositiveBoundedFactors() {
        val fixed = PageTextSize.entries.filter { it.percent != null }
        assertEquals(listOf(75, 100, 125, 150, 175, 200), fixed.map { it.percent })
        fixed.forEach { assertEquals(it.percent!! / 100f, it.factor, 0f); assertTrue(it.factor in 0.75f..2f) }
    }
}
