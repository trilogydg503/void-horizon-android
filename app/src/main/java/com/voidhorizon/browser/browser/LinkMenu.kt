package com.voidhorizon.browser.browser

import com.voidhorizon.browser.prompts.PromptValues
import java.net.URLDecoder
import java.util.Locale

/**
 * What a long-press on a page link or image offers (desktop-parity Slice 2). Everything here
 * comes from the page, so it is untrusted: only ordinary web addresses can be opened, and they
 * go through the same address rules as the address bar (`.onion`/`.i2p` never open here).
 * Labels are the app's own; page text is shown as bounded plain text.
 */
data class LinkMenu(
    /** The link as it may be copied (web, `mailto:` or `tel:`), or null. */
    val link: String?,
    /** The normalized web address a new tab may open, or null. */
    val openLink: String?,
    /** The link's visible text, cleaned; empty when there is none. */
    val linkText: String,
    /** A web image address that may be opened or copied, or null. */
    val image: String?,
    /** Set when the link needs a separate network: it is never opened here. */
    val separateNetwork: AddressResult.Network?,
) {
    /** COPY_IMAGE copies the picture (Slice 10a); COPY_IMAGE_ADDRESS its address (Slice 2). */
    enum class Action {
        OPEN_TAB, OPEN_PRIVATE_TAB, COPY_LINK, COPY_LINK_TEXT, OPEN_IMAGE, DOWNLOAD_IMAGE, COPY_IMAGE, COPY_IMAGE_ADDRESS,
    }

    /** The trusted heading: the link's host, or what kind of address it is. */
    val heading: String
        get() = when {
            link == null -> image?.let { site(it) } ?: "Image"
            scheme(link) == "mailto" -> "Email address"
            scheme(link) == "tel" -> "Phone number"
            else -> site(link) ?: "Link"
        }

    /** Menu entries in order. A private tab opens only private tabs (nothing leaves the private session). */
    fun actions(inPrivateTab: Boolean): List<Action> = buildList {
        if (openLink != null) {
            if (!inPrivateTab) add(Action.OPEN_TAB)
            add(Action.OPEN_PRIVATE_TAB)
        }
        if (link != null) add(Action.COPY_LINK)
        if (link != null && linkText.isNotEmpty()) add(Action.COPY_LINK_TEXT)
        if (image != null) {
            add(Action.OPEN_IMAGE)
            add(Action.DOWNLOAD_IMAGE)
            add(Action.COPY_IMAGE)
            add(Action.COPY_IMAGE_ADDRESS)
        }
    }

    companion object {
        /** Longer page addresses are neither opened nor copied (same bound as the site label). */
        const val MAX_URL = 8_192
        private const val MAX_LINK_TEXT = 300
        private val WEB = setOf("http", "https")
        private val COPY_ONLY = setOf("mailto", "tel")
        private val SCHEME = Regex("^([a-zA-Z][a-zA-Z0-9+.-]*):")

        /** Builds the menu for a long-pressed element; null when there is nothing safe to offer. */
        fun from(linkUri: String?, linkText: String?, imageUri: String?): LinkMenu? {
            val link = linkUri?.trim()?.takeIf { copyable(it) }
            val resolved = link?.takeIf { scheme(it) in WEB }?.let { AddressInput.resolve(it) }
            val image = imageUri?.trim()?.takeIf { scheme(it) in WEB && it.length <= MAX_URL }
                ?.let { AddressInput.resolve(it) as? AddressResult.Navigate }?.url
            if (link == null && image == null) return null
            return LinkMenu(
                link = link,
                openLink = (resolved as? AddressResult.Navigate)?.url,
                linkText = if (link == null) "" else oneLine(linkText),
                image = image,
                separateNetwork = (resolved as? AddressResult.SeparateNetwork)?.network,
            )
        }

        fun copyable(uri: String): Boolean {
            if (uri.isEmpty() || uri.length > MAX_URL || uri.any { it.isISOControl() || it.isWhitespace() }) return false
            val scheme = scheme(uri) ?: return false
            return when (scheme) {
                in WEB -> site(uri) != null
                in COPY_ONLY -> uri.length > scheme.length + 1
                else -> false
            }
        }

        /** `host[:port]` from the scheme and authority alone, so a long path never hides the host. */
        fun site(url: String): String? {
            val start = url.indexOf("://").takeIf { it > 0 } ?: return null
            val end = (start + 3 until url.length).firstOrNull { url[it] == '/' || url[it] == '?' || url[it] == '#' } ?: url.length
            return PromptValues.site(url.substring(0, end) + "/")
        }

        fun scheme(uri: String): String? = SCHEME.find(uri)?.groupValues?.get(1)?.lowercase(Locale.ROOT)

        /** What Copy puts on the clipboard: web links as they are, email/phone links as the bare address. */
        fun copyText(link: String): String = when (scheme(link)) {
            "mailto", "tel" -> runCatching {
                URLDecoder.decode(link.substringAfter(':').substringBefore('?').replace("+", "%2B"), "UTF-8")
            }.getOrDefault(link.substringAfter(':').substringBefore('?')).let { PromptValues.label(it) }
            else -> link
        }

        private fun oneLine(raw: String?): String =
            PromptValues.text(raw?.replace(Regex("\\s+"), " "), MAX_LINK_TEXT)
    }
}
