package com.voidhorizon.browser.browser

import com.voidhorizon.browser.prompts.PromptValues
import java.net.URI
import java.net.URLDecoder
import java.util.Locale

/** Local, conservative sharing rules; cleaning never navigates or fetches the result. */
object PageShare {
    private val tracking = setOf("fbclid", "gclid", "gclsrc", "dclid", "gbraid", "wbraid", "msclkid", "yclid", "twclid", "ttclid", "li_fat_id", "mc_cid", "mc_eid", "igshid", "igsh", "_hsenc", "_hsmkt", "mkt_tok")
    private val youtubeKeys = setOf("si", "pp", "feature")
    private val amazon = Regex("(?:^|\\.)amazon\\.(?:com|ca|co\\.uk|de|fr|it|es|nl|se|pl|com\\.be|com\\.tr|ae|sa|eg|in|co\\.jp|com\\.au|sg|com\\.mx|com\\.br)$")
    private val product = Regex("/(?:dp|gp/product)/([A-Z0-9]{10})(?:/|$)")

    fun title(raw: String): String = raw.map {
        if (it.isISOControl() || Character.getType(it) == Character.FORMAT.toInt()) ' ' else it
    }.joinToString("").replace(Regex("\\s+"), " ").trim().take(200)

    /** Refuse credentials, local/generated schemes, malformed URLs and separate networks. */
    fun url(raw: String): String? = runCatching {
        if (raw.isEmpty() || raw.length > 8192 || raw.any { it.isWhitespace() || it.isISOControl() || it == '\\' || Character.getType(it) == Character.FORMAT.toInt() }) return null
        val uri = URI(raw)
        if (uri.scheme?.lowercase(Locale.ROOT) !in setOf("http", "https") || uri.rawUserInfo != null) return null
        val normalized = (AddressInput.resolve(raw, SearchProvider.NONE) as? AddressResult.Navigate)?.url ?: return null
        val checked = URI(normalized)
        if (checked.host == null || checked.port !in -1..65535 || checked.port == 0) return null
        normalized
    }.getOrNull()

    /** Only reviewed keys are removed. Retained query bytes/order/duplicates stay exact. */
    fun clean(raw: String): String? {
        val href = url(raw) ?: return null
        val uri = URI(href)
        val host = uri.host.lowercase(Locale.ROOT)
        if (amazon.containsMatchIn(host)) {
            product.find(uri.rawPath)?.let {
                val result = "${uri.scheme}://${uri.rawAuthority}/dp/${it.groupValues[1]}"
                return result.takeIf { result != href }
            }
        }
        val query = uri.rawQuery ?: return null
        val youtube = host == "youtu.be" || host == "youtube.com" || host.endsWith(".youtube.com")
        val parts = query.split('&')
        val retained = parts.filterNot { part ->
            val key = runCatching { URLDecoder.decode(part.substringBefore('='), "UTF-8").lowercase(Locale.ROOT) }.getOrDefault("")
            key.startsWith("utm_") || key in tracking || (youtube && key in youtubeKeys)
        }
        if (retained.size == parts.size) return null
        return href.substringBefore('?') + (if (retained.isEmpty()) "" else "?" + retained.joinToString("&")) + (uri.rawFragment?.let { "#$it" } ?: "")
    }

    /**
     * BUG-123: the plain text a page's own share request hands over, its link kept as the page gave it.
     * Null when there is nothing to share or the link fails the same rules as [url].
     */
    fun fromPage(title: String?, text: String?, link: String?): String? {
        val words = PromptValues.text(text, PromptValues.MAX_ANSWER)
        if (link.isNullOrEmpty()) return words.ifEmpty { title(title.orEmpty()) }.ifEmpty { null }
        val safe = url(link) ?: return null
        return if (words.isEmpty()) safe else if (safe in words) words else "$words\n$safe"
    }

    fun titleAndLink(title: String, url: String): String = title(title).let { if (it.isEmpty()) url else "$it\n$url" }
}
