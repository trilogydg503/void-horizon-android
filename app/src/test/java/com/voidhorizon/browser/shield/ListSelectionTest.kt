package com.voidhorizon.browser.shield

import org.junit.Assert.*
import org.junit.Test

class ListSelectionTest {
    @Test fun atLeastOneAdsOrTrackerListMustStayOn() {
        assertTrue(ListSelection().valid)
        assertTrue(ListSelection(easylist = false).valid)
        assertTrue(ListSelection(easyprivacy = false).valid)
        assertFalse(ListSelection(false, false, true).valid)
        assertFalse(ListSelection(false, false, false).valid)
    }
}
