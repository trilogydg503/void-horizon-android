package com.voidhorizon.browser.shield

/**
 * Shield's answer to a CHECK for an app-made image fetch (Slice 10a, `fetch-check.js`).
 * Only Shield's closed vocabulary is accepted; anything else means nothing is fetched.
 */
sealed interface FetchCheck {
    /** Fetch [url]: the asked address, or its private-tab HTTPS upgrade. [off]: the site is Off. */
    data class Allowed(val url: String, val off: Boolean) : FetchCheck
    data object Blocked : FetchCheck
    data object PageChanged : FetchCheck
    data object Invalid : FetchCheck
    data object Unavailable : FetchCheck

    companion object {
        fun parse(decision: String, url: String?, asked: String): FetchCheck = when (decision) {
            "allow", "off" -> if (url != null && (url == asked || url == httpsUpgrade(asked))) {
                Allowed(url, decision == "off")
            } else Unavailable
            "blocked" -> Blocked
            "page-changed" -> PageChanged
            "invalid" -> Invalid
            else -> Unavailable
        }

        private fun httpsUpgrade(url: String): String? =
            if (url.startsWith("http://")) "https://" + url.removePrefix("http://") else null
    }
}
