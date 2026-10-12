package com.voidhorizon.browser.browser

import java.net.URI
import java.net.URLDecoder
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

class SearchPrivacyTest {
    @Test
    fun duckDuckGoEncodesTheEntireQueryWithoutExtraParameters() {
        for (query in listOf("how to make tea", "tea", "猫 & dogs + 50% #?", "https tips")) {
            val result = AddressInput.resolve(query) as AddressResult.Navigate
            val uri = URI(result.url)
            assertEquals("https", uri.scheme)
            assertEquals("duckduckgo.com", uri.host)
            assertEquals("/", uri.path)
            assertTrue(uri.rawQuery.startsWith("q="))
            assertEquals(query, URLDecoder.decode(uri.rawQuery.removePrefix("q="), "UTF-8"))
            assertEquals(null, uri.fragment)
        }
    }

    @Test
    fun malformedExplicitUrlsStayLocal() {
        for (input in listOf("https://example.com/a b", "https://", "http://example.com/%XX")) {
            assertEquals(AddressResult.InvalidAddress, AddressInput.resolve(input))
        }
    }

    @Test
    fun separateNetworkInputNeverBecomesDuckDuckGoQuery() {
        val tor = AddressResult.SeparateNetwork(AddressResult.Network.TOR)
        val i2p = AddressResult.SeparateNetwork(AddressResult.Network.I2P)
        for (input in listOf("https://abc.onion/a b", "abc.onion.", "https://abc%2eonion/", "open abc。onion now", "你好.onion guide", "abc%2eonion bad%XX")) {
            assertEquals(tor, AddressInput.resolve(input))
        }
        for (input in listOf("https://abc.i2p/a b", "abc.i2p.", "https://abc%2ei2p/", "open abc．i2p now", "你好.i2p guide", "abc%2ei2p bad%XX")) {
            assertEquals(i2p, AddressInput.resolve(input))
        }
    }
}
