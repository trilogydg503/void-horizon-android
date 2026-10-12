package com.voidhorizon.spike.webview

import java.net.URI
import java.net.URISyntaxException

/**
 * Hard-coded spike rule set. NOT Horizon Shield: it exists only to measure
 * which requests the engine lets an app intercept. Blocks
 * http://127.0.0.1:8712/ads/... and /track/... from the fixture servers.
 */
object SpikeRules {
    const val FIRST_PARTY = "http://localhost:8711"
    private const val THIRD_PARTY_HOST = "127.0.0.1"
    private const val THIRD_PARTY_PORT = 8712
    private val BLOCKED_PREFIXES = listOf("/ads/", "/track/")
    private val INTERCEPTABLE_SCHEMES = setOf("http", "https", "ws", "wss")

    private val CASES = mapOf(
        "index" to "/",
        "cold" to "/cold.html",
        "popup" to "/popup.html",
        "popup-auto" to "/popup-auto.html",
        "redirect" to "/redirect.html",
        "redirect-nav" to "/redirect-nav-auto.html",
        "ws" to "/ws.html",
        "media" to "/media.html",
        "sw" to "/sw.html",
    )

    fun casePath(case: String): String? = CASES[case]

    fun isValidRunId(run: String): Boolean =
        run.length in 1..40 && run.all { it in 'a'..'z' || it in 'A'..'Z' || it in '0'..'9' || it == '-' || it == '_' }

    fun fixtureUrl(path: String, run: String): String = "$FIRST_PARTY$path?run=$run"

    fun isBlocked(url: String): Boolean {
        val uri = try {
            URI(url)
        } catch (e: URISyntaxException) {
            return false
        }
        val scheme = uri.scheme?.lowercase() ?: return false
        if (scheme !in INTERCEPTABLE_SCHEMES) return false
        if (uri.host != THIRD_PARTY_HOST || uri.port != THIRD_PARTY_PORT) return false
        val path = uri.rawPath ?: return false
        return BLOCKED_PREFIXES.any { path.startsWith(it) }
    }
}
