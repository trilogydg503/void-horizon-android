package com.voidhorizon.browser.browser

import com.voidhorizon.browser.browser.AddressResult.Navigate
import com.voidhorizon.browser.browser.AddressResult.Network
import org.junit.Assert.assertEquals
import org.junit.Test

class AddressInputTest {

    private fun nav(input: String) = AddressInput.resolve(input)

    @Test
    fun bareDomainsDefaultToHttps() {
        assertEquals(Navigate("https://example.com/"), nav("example.com"))
        assertEquals(Navigate("https://example.com/Path?q=1#top"), nav("  EXAMPLE.com/Path?q=1#top  "))
        assertEquals(Navigate("https://sub.example.co.uk:8443/"), nav("sub.example.co.uk:8443"))
        assertEquals(Navigate("https://192.168.1.1/"), nav("192.168.1.1"))
    }

    @Test
    fun localHostsDefaultToHttp() {
        assertEquals(Navigate("http://localhost:8711/cold.html?run=a1"), nav("localhost:8711/cold.html?run=a1"))
        assertEquals(Navigate("http://localhost/"), nav("localhost"))
        assertEquals(Navigate("http://127.0.0.1:8712/ok/x"), nav("127.0.0.1:8712/ok/x"))
        assertEquals(Navigate("http://[::1]:8080/"), nav("[::1]:8080"))
    }

    @Test
    fun explicitWebSchemesAreKept() {
        assertEquals(Navigate("http://example.com/"), nav("http://example.com"))
        assertEquals(Navigate("https://example.com/a"), nav("HTTPS://Example.COM/a"))
    }

    @Test
    fun userInfoIsDroppedSoTheVisibleHostIsTruthful() {
        assertEquals(Navigate("https://evil.example/"), nav("https://bank.example@evil.example"))
    }

    @Test
    fun internationalisedDomainsBecomeIdnaAscii() {
        assertEquals(Navigate("https://xn--bcher-kva.de/"), nav("bücher.de"))
    }

    @Test
    fun onionAndI2pNeverNavigateOrSearch() {
        assertEquals(AddressResult.SeparateNetwork(Network.TOR), nav("duckduckgogg42xjoc72x3sjasowoarfbgcmvfimaftt6twagswzczad.onion"))
        assertEquals(AddressResult.SeparateNetwork(Network.TOR), nav("http://abc.onion/page"))
        assertEquals(AddressResult.SeparateNetwork(Network.I2P), nav("stats.i2p"))
        assertEquals(AddressResult.SeparateNetwork(Network.I2P), nav("https://forum.i2p:8080"))
        assertEquals(AddressResult.SeparateNetwork(Network.TOR), nav("please open abc.onion now"))
    }

    @Test
    fun unsafeSchemesAreRefused() {
        assertEquals(AddressResult.UnsupportedScheme("javascript"), nav("javascript:alert(1)"))
        assertEquals(AddressResult.UnsupportedScheme("data"), nav("data:text/html,<b>x</b>"))
        assertEquals(AddressResult.UnsupportedScheme("file"), nav("file:///sdcard/x.html"))
        assertEquals(AddressResult.UnsupportedScheme("intent"), nav("intent://scan/#Intent;scheme=zxing;end"))
        assertEquals(AddressResult.UnsupportedScheme("about"), nav("about:config"))
    }

    @Test
    fun disabledSearchSendsNothing() {
        assertEquals(AddressResult.NoSearchProvider, AddressInput.resolve("how to make tea", SearchProvider.NONE))
        assertEquals(AddressResult.NoSearchProvider, AddressInput.resolve("tea", SearchProvider.NONE))
        assertEquals(AddressResult.Empty, nav("   "))
    }
}
