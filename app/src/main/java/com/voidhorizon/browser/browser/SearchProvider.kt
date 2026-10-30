package com.voidhorizon.browser.browser

import java.net.URLEncoder

/** Search only on deliberate submission; never fetch suggestions or remote configuration. */
enum class SearchProvider {
    DUCKDUCKGO,
    /** Owner decision 2026-10-30: an opt-in choice; bing.com sees the query only after Go. */
    BING,
    NONE;

    fun search(text: String): AddressResult = when (this) {
        DUCKDUCKGO -> AddressResult.Navigate(
            "https://duckduckgo.com/?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        BING -> AddressResult.Navigate(
            "https://www.bing.com/search?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        NONE -> AddressResult.NoSearchProvider
    }
}
