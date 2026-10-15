package com.voidhorizon.browser.browser

import java.net.URI

/** Gecko's HTTPS exception deliberately spans normal/private contexts (BUG-050), so private
 * tabs offer no HTTP exception and never send plaintext HTTP/WS to a non-loopback host.
 * BUG-052: while Horizon Shield is active, its runtime-wide transport guard redirects such
 * private http:// requests to https:// (HTTPS-only without exceptions) and cancels ws://, so
 * native navigation lets http:// reach it instead of refusing upgradable links. Without an
 * active Shield, native navigation still denies them.
 */
object PrivateTransport {
    fun blocked(uri: String, privateMode: Boolean, shieldActive: Boolean): Boolean {
        if (!insecure(uri, privateMode)) return false
        return !shieldActive || runCatching { URI(uri).scheme?.lowercase() }.getOrNull() != "http"
    }

    /** Host and port; an HTTPS upgrade keeps both, so this identifies the upgraded request. */
    fun endpoint(uri: String?): String? = runCatching { URI(uri) }.getOrNull()
        ?.takeIf { it.host != null }?.let { "${it.host.lowercase()}:${it.port}" }

    /** A private plaintext (or unparsable) request to a non-loopback host. */
    fun insecure(uri: String, privateMode: Boolean): Boolean {
        if (!privateMode) return false
        val parsed = runCatching { URI(uri) }.getOrNull() ?: return true
        if (parsed.scheme?.lowercase() !in setOf("http", "ws")) return false
        val host = parsed.host?.lowercase() ?: return true
        val loopback = host == "localhost" || host.endsWith(".localhost") || host == "[::1]" ||
            (host.startsWith("127.") && host.split('.').let { parts ->
                parts.size == 4 && parts.all { it.toIntOrNull() in 0..255 }
            })
        return !loopback
    }
}
