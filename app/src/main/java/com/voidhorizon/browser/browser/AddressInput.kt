package com.voidhorizon.browser.browser

import java.net.IDN
import java.net.URI
import java.net.URLDecoder
import java.net.URISyntaxException

/** What the address bar should do with the text the user submitted. */
sealed interface AddressResult {
    /** Load this http(s) URL. */
    data class Navigate(val url: String) : AddressResult

    /** `.onion` / `.i2p`: needs a separate network and browser; never searched. */
    data class SeparateNetwork(val network: Network) : AddressResult

    /** Search was disabled by the user. Nothing is sent. */
    data object NoSearchProvider : AddressResult

    /** A scheme VOID HORIZON does not open from the address bar. */
    data class UnsupportedScheme(val scheme: String) : AddressResult

    data object Empty : AddressResult

    /** Malformed explicit URL: never disclose it to a search provider. */
    data object InvalidAddress : AddressResult

    enum class Network { TOR, I2P }
}

/**
 * Resolves address-bar input. Pure and side-effect free: typed text never
 * leaves the device unless this returns [AddressResult.Navigate] and the user
 * submitted it. HTTPS is the default; local hosts default to http because
 * Gecko's HTTPS-only mode does not upgrade local addresses.
 */
object AddressInput {
    private val WEB_SCHEMES = setOf("http", "https")
    private val SCHEME = Regex("^([a-zA-Z][a-zA-Z0-9+.-]*):")
    private val IPV4 = Regex("^\\d{1,3}(\\.\\d{1,3}){3}$")

    fun resolve(raw: String, provider: SearchProvider = SearchProvider.DUCKDUCKGO): AddressResult {
        val text = raw.trim()
        if (text.isEmpty()) return AddressResult.Empty
        // BUG-006: detect even malformed/encoded separate-network input before any search fallback.
        separateNetworkInText(text)?.let { return it }

        val scheme = SCHEME.find(text)?.groupValues?.get(1)?.lowercase()
        if (scheme != null && !looksLikeHostPort(text)) {
            if (scheme !in WEB_SCHEMES) return AddressResult.UnsupportedScheme(scheme)
            val uri = parse(text) ?: return AddressResult.InvalidAddress
            val host = uri.host?.lowercase() ?: return AddressResult.InvalidAddress
            separateNetwork(host)?.let { return it }
            return AddressResult.Navigate(normalize(uri, scheme))
        }

        if (text.any { it.isWhitespace() }) return provider.search(text)

        val candidate = parse("https://$text") ?: return provider.search(text)
        val host = candidate.host?.lowercase() ?: return provider.search(text)
        separateNetwork(host)?.let { return it }
        if (!looksLikeHost(host)) return provider.search(text)
        val chosen = if (isLocal(host)) "http" else "https"
        return AddressResult.Navigate(normalize(parse("$chosen://$text") ?: candidate, chosen))
    }

    /** "localhost:8711/x" parses as scheme "localhost"; treat host:port as an address. */
    private fun looksLikeHostPort(text: String): Boolean {
        val m = Regex("^([^:/\\s]+):(\\d{1,5})(/.*)?$").find(text) ?: return false
        return looksLikeHost(m.groupValues[1].lowercase())
    }

    private fun looksLikeHost(host: String): Boolean =
        host == "localhost" || IPV4.matches(host) || host.startsWith("[") ||
            (host.contains('.') && !host.startsWith('.') && !host.endsWith('.') &&
                host.split('.').all { it.isNotEmpty() && it.all { c -> c.isLetterOrDigit() || c == '-' } })

    private fun isLocal(host: String): Boolean =
        host == "localhost" || host.endsWith(".localhost") || host.startsWith("127.") || host == "[::1]"

    private fun separateNetwork(host: String): AddressResult? = when {
        host == "onion" || host.endsWith(".onion") -> AddressResult.SeparateNetwork(AddressResult.Network.TOR)
        host == "i2p" || host.endsWith(".i2p") -> AddressResult.SeparateNetwork(AddressResult.Network.I2P)
        else -> null
    }

    /** Even inside "search-like" text, an .onion/.i2p address is never sent to a search engine. */
    private fun separateNetworkInText(text: String): AddressResult? {
        // Escape malformed percent signs so one invalid escape cannot hide a valid encoded marker.
        val escaped = text.replace(Regex("%(?![0-9a-fA-F]{2})"), "%25")
        val decoded = URLDecoder.decode(escaped, "UTF-8")
        val lower = decoded.lowercase().replace('。', '.').replace('．', '.').replace('｡', '.')
        return when {
            Regex("\\.onion\\b").containsMatchIn(lower) -> AddressResult.SeparateNetwork(AddressResult.Network.TOR)
            Regex("\\.i2p\\b").containsMatchIn(lower) -> AddressResult.SeparateNetwork(AddressResult.Network.I2P)
            else -> null
        }
    }

    private fun parse(text: String): URI? = try {
        URI(toAsciiHost(text))
    } catch (e: URISyntaxException) {
        null
    }

    /** java.net.URI has no host for internationalised domains; convert the host to IDNA ASCII first. */
    private fun toAsciiHost(url: String): String {
        val start = url.indexOf("://").let { if (it < 0) 0 else it + 3 }
        val end = (start until url.length).firstOrNull { url[it] == '/' || url[it] == '?' || url[it] == '#' } ?: url.length
        val authority = url.substring(start, end)
        if (authority.all { it.code < 128 }) return url
        val at = authority.lastIndexOf('@')
        val userInfo = authority.substring(0, at + 1)
        val hostPort = authority.substring(at + 1)
        val colon = hostPort.lastIndexOf(':')
        val hasPort = colon > 0 && colon < hostPort.length - 1 && hostPort.substring(colon + 1).all { it.isDigit() }
        val host = if (hasPort) hostPort.substring(0, colon) else hostPort
        val port = if (hasPort) hostPort.substring(colon) else ""
        val ascii = try {
            IDN.toASCII(host)
        } catch (e: IllegalArgumentException) {
            return url
        }
        return url.substring(0, start) + userInfo + ascii + port + url.substring(end)
    }

    private fun normalize(uri: URI, scheme: String): String {
        val host = uri.host?.lowercase() ?: return uri.toString()
        val port = if (uri.port == -1) "" else ":${uri.port}"
        val path = uri.rawPath?.takeIf { it.isNotEmpty() } ?: "/"
        val query = uri.rawQuery?.let { "?$it" } ?: ""
        val fragment = uri.rawFragment?.let { "#$it" } ?: ""
        return "$scheme://$host$port$path$query$fragment"
    }
}
