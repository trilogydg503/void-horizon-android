package com.voidhorizon.browser.profile

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class BookmarkValidationTest {
    @Test fun malformedAndEncodedSeparateNetworkRecordsAreRefused() {
        listOf("https://bad host/", "https://abc%2eonion/", "http://abc.i2p./",
            "https://abc。onion/", "https://abc%2ei2p/", "https:///missing-host").forEach {
            assertFalse(it, BookmarkRules.acceptableUrl(it))
        }
    }
    @Test fun ordinaryStoredAddressesStillWork() {
        listOf("https://example.com", "https://example.com/a?q=1", "http://localhost:8711/cold.html").forEach {
            assertTrue(it, BookmarkRules.acceptableUrl(it))
        }
    }
}
