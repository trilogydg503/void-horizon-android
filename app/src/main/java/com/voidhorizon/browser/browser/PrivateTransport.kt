package com.voidhorizon.browser.browser

import java.net.URI

/** Gecko's HTTPS exception deliberately spans normal/private contexts (BUG-050).
 * Private tabs therefore offer no HTTP exception. Native navigation and the runtime-wide
 * blocking extension enforce this independently of site filter exceptions.
 */
object PrivateTransport {
    fun blocked(uri: String, privateMode: Boolean): Boolean {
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
