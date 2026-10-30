package com.voidhorizon.browser.browser

/** URL-only, newest first. No session objects, titles, forms, credentials or private URLs. */
object ClosedTabRules {
    const val LIMIT = 25
    fun push(current: List<String>, address: String, privateMode: Boolean): List<String> {
        if (privateMode) return current
        val safe = PageShare.url(address) ?: return current
        return (listOf(safe) + current).take(LIMIT)
    }
}
