package com.voidhorizon.browser.browser

import org.mozilla.geckoview.WebRequestError

/**
 * Why a top-level page load failed, in the user's terms (BUG-015). Mapped from
 * GeckoView's WebRequestError; the page itself never supplies this text.
 * Certificates never offer a bypass. HTTPS-only errors may show a trusted local HTTP warning.
 */
enum class LoadFailure {
    OFFLINE,
    UNKNOWN_HOST,
    CONNECTION,
    INSECURE_CONNECTION,
    NO_SECURE_VERSION,
    REDIRECT_LOOP,
    /** BUG-110: Android or the engine blocked a local-network address (router, NAS). */
    LOCAL_NETWORK,
    OTHER,
    ;

    companion object {
        fun from(code: Int, category: Int): LoadFailure = when (code) {
            WebRequestError.ERROR_OFFLINE -> OFFLINE
            WebRequestError.ERROR_UNKNOWN_HOST -> UNKNOWN_HOST
            WebRequestError.ERROR_CONNECTION_REFUSED,
            WebRequestError.ERROR_NET_TIMEOUT,
            WebRequestError.ERROR_NET_RESET,
            WebRequestError.ERROR_NET_INTERRUPT,
            -> CONNECTION
            WebRequestError.ERROR_HTTPS_ONLY -> NO_SECURE_VERSION
            WebRequestError.ERROR_REDIRECT_LOOP -> REDIRECT_LOOP
            WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED -> LOCAL_NETWORK
            else -> when (category) {
                WebRequestError.ERROR_CATEGORY_SECURITY -> INSECURE_CONNECTION
                WebRequestError.ERROR_CATEGORY_PROXY -> CONNECTION
                else -> OTHER
            }
        }

        /** Retry re-requests only ordinary web addresses that the navigation policy allows. */
        fun retryable(uri: String?): Boolean {
            if (uri == null) return false
            val scheme = uri.substringBefore(':', missingDelimiterValue = "").lowercase()
            return (scheme == "http" || scheme == "https") && NavigationPolicy.decide(uri) == NavigationPolicy.Decision.Allow
        }
    }
}
