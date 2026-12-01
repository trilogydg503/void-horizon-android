package com.voidhorizon.browser.browser

import java.net.URI
import org.mozilla.geckoview.WebRequestError

/** BUG-110: Android's local-network permission behind an [LoadFailure.LOCAL_NETWORK] failure. */
enum class LocalNetworkAccess {
    /** Android 17+ blocks the app and the user has not answered yet: the notice offers Allow. */
    MISSING,
    /** The user tapped Allow and Android did not grant it (denied now or earlier). */
    REFUSED,
    /** Android allows it (or does not enforce it); the engine itself blocked the address. */
    GRANTED,
}

/**
 * BUG-110: routers and other devices on the local network (desktop BUG-136 brought to Android).
 *
 * 1. Android 17 blocks an app's local-network traffic until the user grants Nearby devices
 *    ([PERMISSION]). Gecko then reports [WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED]. The app
 *    asks only after such a failure and only when the user taps Allow.
 * 2. Many local devices serve HTTP only. A typed bare address opens as HTTPS; when a local address
 *    refuses TLS, the failure notice offers HTTP. Nothing is sent in plaintext before that tap.
 *    Certificate errors and public sites never get the offer.
 */
object LocalNetwork {
    /** Android 17's runtime permission (group Nearby devices); unknown to older Android. */
    const val PERMISSION = "android.permission.ACCESS_LOCAL_NETWORK"

    /** Android enforces local network protection from API 37 for apps that target it. */
    const val ENFORCED_FROM_SDK = 37

    private val LOCAL_SUFFIXES = listOf(".localhost", ".local", ".lan", ".home", ".home.arpa", ".internal", ".localdomain")

    /** Errors meaning nothing answered over TLS. Certificate errors stay excluded and fail closed. */
    private val NO_TLS = setOf(
        WebRequestError.ERROR_CONNECTION_REFUSED,
        WebRequestError.ERROR_NET_RESET,
        WebRequestError.ERROR_NET_TIMEOUT,
        WebRequestError.ERROR_NET_INTERRUPT,
        WebRequestError.ERROR_SECURITY_SSL,
    )

    /**
     * A host on the local network: RFC 1918 IPv4, loopback, link-local, IPv6 loopback/ULA/link-local,
     * `localhost`, a single-label name, or a local-only suffix such as `.lan` or `.home.arpa`.
     */
    fun isLocalHost(rawHost: String): Boolean {
        val host = rawHost.lowercase().removePrefix("[").removeSuffix("]").removeSuffix(".")
        if (host.isEmpty()) return false
        ipv4(host)?.let { (a, b) ->
            return a == 10 || a == 127 || (a == 172 && b in 16..31) || (a == 192 && b == 168) || (a == 169 && b == 254)
        }
        if (host.contains(':')) {
            if (host == "::1") return true
            val first = host.substringBefore(':')
            if (first.length != 4) return false
            return first.startsWith("fc") || first.startsWith("fd") || first.substring(0, 3) in setOf("fe8", "fe9", "fea", "feb")
        }
        if (host.all { it.isDigit() || it == '.' }) return false // A malformed numeric address is not a name.
        return host == "localhost" || !host.contains('.') || LOCAL_SUFFIXES.any { host.endsWith(it) }
    }

    /**
     * The `http:` address to offer after a failed top-level `https:` load, or null. Only a local host
     * whose error means it does not speak TLS qualifies. Path, query and a non-default port are kept.
     */
    fun httpFallback(uri: String?, code: Int): String? {
        if (uri == null || code !in NO_TLS) return null
        val parsed = runCatching { URI(uri) }.getOrNull() ?: return null
        if (parsed.scheme?.lowercase() != "https" || parsed.rawUserInfo != null) return null
        val host = parsed.host ?: return null
        val authority = parsed.rawAuthority ?: return null
        if (!isLocalHost(host)) return null
        val target = buildString {
            append("http://")
            append(if (parsed.port == 443) authority.removeSuffix(":443") else authority)
            append(parsed.rawPath.orEmpty().ifEmpty { "/" })
            parsed.rawQuery?.let { append('?').append(it) }
            parsed.rawFragment?.let { append('#').append(it) }
        }
        return target.takeIf { NavigationPolicy.decide(it) == NavigationPolicy.Decision.Allow }
    }

    /** True when Android would block local traffic and the user has not granted access yet. */
    fun permissionMissing(sdk: Int, granted: Boolean): Boolean = sdk >= ENFORCED_FROM_SDK && !granted

    private fun ipv4(host: String): Pair<Int, Int>? {
        val parts = host.split('.')
        if (parts.size != 4) return null
        val octets = parts.map { part ->
            if (part.isEmpty() || part.length > 3 || !part.all { it.isDigit() }) return null
            part.toInt().takeIf { it in 0..255 } ?: return null
        }
        return octets[0] to octets[1]
    }
}
