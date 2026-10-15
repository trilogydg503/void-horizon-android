package com.voidhorizon.browser.browser

import java.net.URLDecoder
import org.junit.Assert.*
import org.junit.Test
import org.mozilla.geckoview.WebRequestError

class HttpErrorPageTest {
    @Test fun onlyHttpsOnlyFailuresOfferTheAction() {
        assertNotNull(HttpErrorPage.forFailure("http://example.com/path", WebRequestError.ERROR_HTTPS_ONLY, false))
        for (code in listOf(WebRequestError.ERROR_SECURITY_BAD_CERT, WebRequestError.ERROR_SECURITY_SSL,
            WebRequestError.ERROR_BAD_HSTS_CERT, WebRequestError.ERROR_CONNECTION_REFUSED)) {
            assertNull(HttpErrorPage.forFailure("https://example.com/", code, false))
        }
    }

    @Test fun hostileAndSeparateNetworkAddressesNeverGetAnAction() {
        for (uri in listOf(null, "data:text/html,x", "https://", "http://user:pass@example.com/",
            "http://x.onion/", "https://x.i2p/", "http://example.com:99999/", "http://%65xample.com/")) {
            assertNull("accepted $uri", HttpErrorPage.forFailure(uri, WebRequestError.ERROR_HTTPS_ONLY, false))
        }
    }

    @Test fun documentContainsOnlyTheOriginAndHasNoNetworkOrNativeBridge() {
        val page = HttpErrorPage.forFailure("http://example.com:8000/%3Cscript%3E?secret=token#private", WebRequestError.ERROR_HTTPS_ONLY, false)!!
        val html = URLDecoder.decode(page.substringAfter(','), "UTF-8")
        assertTrue(html.contains("http://example.com:8000"))
        assertFalse(html.contains("secret"))
        assertFalse(html.contains("token"))
        assertFalse(html.contains("addCertException"))
        assertTrue(html.contains("default-src 'none'"))
        assertTrue(html.contains("if(!e.isTrusted)return"))
        assertTrue(html.contains("other normal tabs"))
        assertNull(HttpErrorPage.forFailure("http://example.com/", WebRequestError.ERROR_HTTPS_ONLY, true))
    }
}
