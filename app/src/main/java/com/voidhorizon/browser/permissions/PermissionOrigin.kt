package com.voidhorizon.browser.permissions

import java.net.URI
import java.util.Locale

/** Exact origin, not a registrable-domain exception. Never display paths or credentials. */
object PermissionOrigin {
    fun parse(value: String): String? = runCatching {
        if (value.length > 8192 || value.any { it.code <= 32 || it == '\\' }) return null
        val uri = URI(value)
        val scheme = uri.scheme?.lowercase(Locale.ROOT) ?: return null
        val host = uri.host?.lowercase(Locale.ROOT) ?: return null
        if (uri.rawUserInfo != null || host.endsWith('.') || host.contains('%') ||
            host == "onion" || host == "i2p" || host.endsWith(".onion") || host.endsWith(".i2p")) return null
        // Secure contexts only. Loopback HTTP is a secure-context exception for local fixtures.
        if (scheme != "https" && !(scheme == "http" && host in setOf("localhost", "127.0.0.1", "[::1]"))) return null
        if (uri.port < -1 || uri.port == 0 || uri.port > 65535) return null
        val port = uri.port.takeUnless { it == -1 || (scheme == "https" && it == 443) || (scheme == "http" && it == 80) }
        "$scheme://$host" + (port?.let { ":$it" } ?: "")
    }.getOrNull()
}
