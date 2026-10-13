package com.voidhorizon.browser.download

import java.net.URI
import java.net.URLDecoder

/**
 * Pure download naming and classification (JVM unit-tested). Everything here
 * comes from the server or the page, so it is treated as hostile input: no path
 * parts, no control or reserved characters, bounded length, never empty.
 */
object DownloadNames {
    const val MAX_NAME = 120
    private const val FALLBACK = "download"

    /** Extensions VOID HORIZON never opens itself and warns about before saving. */
    private val RISKY_EXTENSIONS = setOf(
        "apk", "apks", "xapk", "apkm", "aab", "dex", "jar", "so",
        "exe", "msi", "com", "scr", "bat", "cmd", "ps1", "vbs", "sh", "dll", "app", "deb", "rpm", "dmg", "pkg",
    )
    private val RISKY_MIME = setOf(
        "application/vnd.android.package-archive",
        "application/x-msdownload",
        "application/x-msdos-program",
        "application/x-executable",
        "application/java-archive",
    )

    /** "text/plain; charset=utf-8" → "text/plain"; blank → null. */
    fun mime(contentType: String?): String? =
        contentType?.substringBefore(';')?.trim()?.lowercase()?.takeIf { it.isNotEmpty() && it.contains('/') }

    /**
     * The file name to save: Content-Disposition (RFC 6266 filename* first), else the last
     * URL path segment; then sanitized. [extensionForMime] supplies an extension when none.
     */
    fun fileName(contentDisposition: String?, url: String, mime: String?, extensionForMime: (String) -> String? = { null }): String {
        val raw = fromDisposition(contentDisposition) ?: fromUrl(url) ?: ""
        var name = sanitize(raw)
        if (!name.contains('.') && mime != null) {
            extensionForMime(mime)?.let { ext -> name = sanitize("$name.$ext") }
        }
        return name
    }

    fun sanitize(raw: String): String {
        val lastSegment = raw.substringAfterLast('/').substringAfterLast('\\')
        val cleaned = buildString {
            for (ch in lastSegment) {
                when {
                    ch.isWhitespace() -> append(' ')
                    // Controls, reserved characters, and Unicode format characters (bidi overrides,
                    // zero-width marks) that could disguise the real extension.
                    ch.isISOControl() || ch in "<>:\"|?*" || Character.getType(ch) == Character.FORMAT.toInt() -> Unit
                    else -> append(ch)
                }
            }
        }.replace(Regex(" +"), " ").trim().trim('.', ' ')
        val bounded = if (cleaned.length <= MAX_NAME) {
            cleaned
        } else {
            val ext = cleaned.substringAfterLast('.', "").take(16)
            if (ext.isEmpty()) cleaned.take(MAX_NAME) else cleaned.take(MAX_NAME - ext.length - 1).trimEnd('.', ' ') + "." + ext
        }
        return bounded.ifEmpty { FALLBACK }
    }

    fun extension(name: String): String = name.substringAfterLast('.', "").lowercase()

    /** App packages and executables: saved only after a warning, never opened by the browser. */
    fun risky(name: String, mime: String?): Boolean = extension(name) in RISKY_EXTENSIONS || mime in RISKY_MIME

    private fun fromDisposition(header: String?): String? {
        if (header.isNullOrBlank()) return null
        val parts = header.split(';').map { it.trim() }
        parts.firstOrNull { it.startsWith("filename*=", ignoreCase = true) }?.let { star ->
            val value = star.substringAfter('=').trim().trim('"')
            val encoded = value.substringAfter("''", missingDelimiterValue = value)
            val charset = value.substringBefore("''", missingDelimiterValue = "UTF-8").ifEmpty { "UTF-8" }
            runCatching { URLDecoder.decode(encoded.replace("+", "%2B"), charset) }.getOrNull()?.takeIf { it.isNotBlank() }?.let { return it }
        }
        parts.firstOrNull { it.startsWith("filename=", ignoreCase = true) }?.let { plain ->
            return plain.substringAfter('=').trim().removeSurrounding("\"").takeIf { it.isNotBlank() }
        }
        return null
    }

    private fun fromUrl(url: String): String? = runCatching {
        val path = URI(url).rawPath ?: return null
        URLDecoder.decode(path.substringAfterLast('/').replace("+", "%2B"), "UTF-8").takeIf { it.isNotBlank() }
    }.getOrNull()
}
