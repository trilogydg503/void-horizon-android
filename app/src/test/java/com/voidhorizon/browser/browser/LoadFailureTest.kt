package com.voidhorizon.browser.browser

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.WebRequestError

/** BUG-015: engine load errors become truthful, bypass-free notices. */
class LoadFailureTest {

    private fun kind(code: Int, category: Int) = LoadFailure.from(code, category)

    @Test
    fun networkErrorsMapToUserTerms() {
        assertEquals(LoadFailure.OFFLINE, kind(WebRequestError.ERROR_OFFLINE, WebRequestError.ERROR_CATEGORY_NETWORK))
        assertEquals(LoadFailure.UNKNOWN_HOST, kind(WebRequestError.ERROR_UNKNOWN_HOST, WebRequestError.ERROR_CATEGORY_URI))
        assertEquals(LoadFailure.CONNECTION, kind(WebRequestError.ERROR_CONNECTION_REFUSED, WebRequestError.ERROR_CATEGORY_NETWORK))
        assertEquals(LoadFailure.CONNECTION, kind(WebRequestError.ERROR_NET_TIMEOUT, WebRequestError.ERROR_CATEGORY_NETWORK))
        assertEquals(LoadFailure.CONNECTION, kind(WebRequestError.ERROR_UNKNOWN_PROXY_HOST, WebRequestError.ERROR_CATEGORY_PROXY))
        assertEquals(LoadFailure.REDIRECT_LOOP, kind(WebRequestError.ERROR_REDIRECT_LOOP, WebRequestError.ERROR_CATEGORY_NETWORK))
    }

    @Test
    fun securityErrorsAreInsecureAndHttpsOnlyIsSeparate() {
        assertEquals(LoadFailure.INSECURE_CONNECTION, kind(WebRequestError.ERROR_SECURITY_BAD_CERT, WebRequestError.ERROR_CATEGORY_SECURITY))
        assertEquals(LoadFailure.INSECURE_CONNECTION, kind(WebRequestError.ERROR_SECURITY_SSL, WebRequestError.ERROR_CATEGORY_SECURITY))
        assertEquals(LoadFailure.INSECURE_CONNECTION, kind(WebRequestError.ERROR_BAD_HSTS_CERT, WebRequestError.ERROR_CATEGORY_SECURITY))
        assertEquals(LoadFailure.NO_SECURE_VERSION, kind(WebRequestError.ERROR_HTTPS_ONLY, WebRequestError.ERROR_CATEGORY_SECURITY))
    }

    @Test
    fun unknownErrorsStayGeneric() {
        assertEquals(LoadFailure.OTHER, kind(WebRequestError.ERROR_UNKNOWN, WebRequestError.ERROR_CATEGORY_UNKNOWN))
        assertEquals(LoadFailure.OTHER, kind(WebRequestError.ERROR_PORT_BLOCKED, WebRequestError.ERROR_CATEGORY_NETWORK))
    }

    @Test
    fun bug110LocalNetworkDenialIsItsOwnKind() {
        assertEquals(195, WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED)
        assertEquals(LoadFailure.LOCAL_NETWORK,
            kind(WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED, WebRequestError.ERROR_CATEGORY_NETWORK))
    }

    @Test
    fun retryOnlyReloadsAllowedWebAddresses() {
        assertTrue(LoadFailure.retryable("https://example.com/a"))
        assertTrue(LoadFailure.retryable("http://localhost:8719/x"))
        assertFalse(LoadFailure.retryable(null))
        assertFalse(LoadFailure.retryable("about:blank"))
        assertFalse(LoadFailure.retryable("data:text/html,x"))
        assertFalse(LoadFailure.retryable("intent://x#Intent;end"))
        assertFalse(LoadFailure.retryable("http://abc.onion/"))
    }
}
