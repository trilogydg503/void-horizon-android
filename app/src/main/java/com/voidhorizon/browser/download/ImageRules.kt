package com.voidhorizon.browser.download

import java.io.InputStream
import java.net.URL
import java.util.Locale

/**
 * Rules for the long-press Download image / Copy image fetch (Slice 10a). The address comes
 * from the page, so it is untrusted: only plain web addresses, no credentials, no downgrade to
 * plain HTTP, at most [MAX_REDIRECTS] hops, each one checked by Shield again.
 */
object ImageRules {
    const val MAX_URL = 8_192
    const val MAX_REDIRECTS = 5
    /** Copy image keeps the picture in memory once; larger images can still be downloaded. */
    const val MAX_COPY_BYTES = 10 * 1024 * 1024
    private val REDIRECTS = setOf(301, 302, 303, 307, 308)
    private val IPV4_LOOPBACK = Regex("^127\\.\\d{1,3}\\.\\d{1,3}\\.\\d{1,3}$")

    /** The image kinds Copy image puts on the clipboard, recognized by their first bytes. */
    enum class Kind(val mime: String, val extension: String) {
        PNG("image/png", "png"), JPEG("image/jpeg", "jpg"), GIF("image/gif", "gif"), WEBP("image/webp", "webp"),
    }

    private fun parse(url: String): URL? {
        if (url.length > MAX_URL || url.any { it.isISOControl() || it.isWhitespace() }) return null
        val parsed = runCatching { URL(url) }.getOrNull() ?: return null
        val scheme = parsed.protocol.lowercase(Locale.ROOT)
        if (scheme != "http" && scheme != "https") return null
        if (parsed.host.isNullOrEmpty() || parsed.userInfo != null) return null
        return parsed
    }

    fun loopback(host: String): Boolean {
        val h = host.lowercase(Locale.ROOT).removeSuffix(".")
        return h == "localhost" || h.endsWith(".localhost") || h == "[::1]" || h == "::1" || IPV4_LOOPBACK.matches(h)
    }

    /**
     * HTTPS always. Plain HTTP only to this device (loopback), or when the page itself is plain
     * HTTP on the same host (an HTTP exception the user already accepted for that site).
     */
    fun schemeAllowed(url: String, pageUrl: String): Boolean {
        val target = parse(url) ?: return false
        if (target.protocol.equals("https", ignoreCase = true)) return true
        if (loopback(target.host)) return true
        val page = parse(pageUrl) ?: return false
        return page.protocol.equals("http", ignoreCase = true) && page.host.equals(target.host, ignoreCase = true)
    }

    fun isRedirect(status: Int): Boolean = status in REDIRECTS

    /** The next address of a redirect answer, resolved against [current]; null when unusable. */
    fun redirectTarget(current: String, status: Int, location: String?): String? {
        if (!isRedirect(status) || location.isNullOrBlank() || location.length > MAX_URL) return null
        val base = parse(current) ?: return null
        val next = runCatching { URL(base, location.trim()).toString() }.getOrNull() ?: return null
        return next.takeIf { parse(it) != null }
    }

    /** What the first bytes say; the server's Content-Type is not trusted for Copy image. */
    fun sniff(bytes: ByteArray): Kind? {
        fun at(offset: Int, vararg expected: Int) =
            bytes.size >= offset + expected.size && expected.indices.all { bytes[offset + it].toInt() and 0xFF == expected[it] }
        fun ascii(offset: Int, text: String) = at(offset, *text.map { it.code }.toIntArray())
        return when {
            at(0, 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A) -> Kind.PNG
            at(0, 0xFF, 0xD8, 0xFF) -> Kind.JPEG
            ascii(0, "GIF87a") || ascii(0, "GIF89a") -> Kind.GIF
            ascii(0, "RIFF") && ascii(8, "WEBP") -> Kind.WEBP
            else -> null
        }
    }

    /** The whole stream, or [tooLarge] once it passes [limit]. Exceptions propagate. */
    class Bounded(val bytes: ByteArray?, val tooLarge: Boolean)

    fun readBounded(input: InputStream, limit: Int): Bounded {
        val out = java.io.ByteArrayOutputStream()
        val buffer = ByteArray(64 * 1024)
        while (true) {
            val read = input.read(buffer)
            if (read < 0) return Bounded(out.toByteArray(), false)
            if (out.size() + read > limit) return Bounded(null, true)
            out.write(buffer, 0, read)
        }
    }
}
