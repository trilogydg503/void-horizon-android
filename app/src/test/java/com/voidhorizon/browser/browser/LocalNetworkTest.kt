package com.voidhorizon.browser.browser

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.WebRequestError

/** BUG-110: local-network hosts, the HTTP offer for HTTP-only devices, and the Android permission gate. */
class LocalNetworkTest {

    private val refused = WebRequestError.ERROR_CONNECTION_REFUSED

    @Test
    fun localHostsAreRecognised() {
        listOf(
            "192.168.88.1", "192.168.0.1", "10.0.0.138", "172.16.0.1", "172.31.255.254", "127.0.0.1",
            "169.254.10.20", "[::1]", "[fd12:3456:789a::1]", "[fc00::1]", "[fe80::1]", "localhost",
            "router", "tplink.lan", "nas.local", "printer.home", "gw.home.arpa", "box.internal",
            "host.localdomain", "app.localhost", "ROUTER.LAN", "nas.local.",
        ).forEach { assertTrue(it, LocalNetwork.isLocalHost(it)) }
    }

    @Test
    fun publicHostsAreNot() {
        listOf(
            "example.com", "tplinkwifi.net", "8.8.8.8", "172.32.0.1", "172.15.0.1", "192.169.0.1",
            "11.0.0.1", "[2001:db8::1]", "[fc::1]", "[fe00::1]", "lan.example.com", "local.example.com",
            "256.1.1.1", "1.2.3", "", "[]",
        ).forEach { assertFalse(it, LocalNetwork.isLocalHost(it)) }
    }

    @Test
    fun aRefusedHttpsRouterOffersTheSameAddressOverHttp() {
        assertEquals("http://192.168.88.1/", LocalNetwork.httpFallback("https://192.168.88.1/", refused))
        assertEquals("http://192.168.88.1/", LocalNetwork.httpFallback("https://192.168.88.1", refused))
        assertEquals("http://192.168.88.1/", LocalNetwork.httpFallback("https://192.168.88.1:443/", refused))
        assertEquals("http://nas.local:5000/a/b?x=1#f", LocalNetwork.httpFallback("https://nas.local:5000/a/b?x=1#f", refused))
        assertEquals("http://[fe80::1]/", LocalNetwork.httpFallback("https://[fe80::1]/", refused))
        listOf(
            WebRequestError.ERROR_NET_RESET, WebRequestError.ERROR_NET_TIMEOUT,
            WebRequestError.ERROR_NET_INTERRUPT, WebRequestError.ERROR_SECURITY_SSL,
        ).forEach { assertEquals("http://10.0.0.1/", LocalNetwork.httpFallback("https://10.0.0.1/", it)) }
    }

    @Test
    fun noOfferForCertificateErrorsPublicSitesHttpOrOddAddresses() {
        // A forged or broken certificate fails closed, even on a local device.
        assertNull(LocalNetwork.httpFallback("https://192.168.88.1/", WebRequestError.ERROR_SECURITY_BAD_CERT))
        assertNull(LocalNetwork.httpFallback("https://192.168.88.1/", WebRequestError.ERROR_BAD_HSTS_CERT))
        assertNull(LocalNetwork.httpFallback("https://192.168.88.1/", WebRequestError.ERROR_HTTPS_ONLY))
        assertNull(LocalNetwork.httpFallback("https://192.168.88.1/", WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED))
        assertNull(LocalNetwork.httpFallback("https://192.168.88.1/", WebRequestError.ERROR_UNKNOWN_HOST))
        // Public sites never get it.
        assertNull(LocalNetwork.httpFallback("https://example.com/", refused))
        assertNull(LocalNetwork.httpFallback("https://tplinkwifi.net/", refused))
        // A failed HTTP attempt ends with the plain error, so the offer cannot repeat.
        assertNull(LocalNetwork.httpFallback("http://192.168.88.1/", refused))
        assertNull(LocalNetwork.httpFallback("https://admin:pw@192.168.88.1/", refused))
        assertNull(LocalNetwork.httpFallback("https://abc.onion/", refused))
        assertNull(LocalNetwork.httpFallback(null, refused))
        assertNull(LocalNetwork.httpFallback("not a url", refused))
    }

    @Test
    fun androidPermissionMattersFromAndroid17Only() {
        assertTrue(LocalNetwork.permissionMissing(sdk = 37, granted = false))
        assertFalse(LocalNetwork.permissionMissing(sdk = 37, granted = true))
        assertFalse(LocalNetwork.permissionMissing(sdk = 36, granted = false))
        assertFalse(LocalNetwork.permissionMissing(sdk = 26, granted = false))
    }
}
