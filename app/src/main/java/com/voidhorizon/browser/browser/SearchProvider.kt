package com.voidhorizon.browser.browser

import java.net.URLEncoder

/** Search only on deliberate submission; never fetch suggestions or remote configuration. */
enum class SearchProvider {
    DUCKDUCKGO,
    NONE;

    fun search(text: String): AddressResult = when (this) {
        DUCKDUCKGO -> AddressResult.Navigate(
            "https://duckduckgo.com/?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        NONE -> AddressResult.NoSearchProvider
    }
}
