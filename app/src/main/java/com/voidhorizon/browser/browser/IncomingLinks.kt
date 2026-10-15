package com.voidhorizon.browser.browser

import android.content.Intent

/** What another app asked VOID HORIZON to open. Everything here came from outside and is hostile input. */
sealed interface Incoming {
    /** A tapped http(s) link (VIEW): opened in a new normal tab through the address rules. */
    data class Open(val url: String) : Incoming

    /** Shared text (SEND): shown in a new tab and sent nowhere until the user taps Open/Search. */
    data class Shared(val text: String, val isLink: Boolean) : Incoming
}

/**
 * Parses incoming VIEW/SEND intents. Explicit intents can reach the exported activity without
 * matching its intent filters, so the scheme, type and sizes are checked here again. Only the
 * data URI (VIEW) or EXTRA_TEXT (SEND) is read; every other extra, the component, selector,
 * clip data and flags (except "launched from Recents") are ignored.
 */
object IncomingLinks {
    const val MAX_URL = 16 * 1024
    const val MAX_SHARED = 4 * 1024
    const val MAX_SHOWN = 2 * 1024

    private val WEB = Regex("^https?:", RegexOption.IGNORE_CASE)
    private val LINK = Regex("https?://\\S+", RegexOption.IGNORE_CASE)
    private const val TRAILING = ".,;:!?)]}'\"»>"

    /** A VIEW data string: http(s) only, bounded, no whitespace or control characters. */
    fun view(data: String?): Incoming? {
        if (data == null || data.isEmpty() || data.length > MAX_URL) return null
        if (data.any { it.isWhitespace() || it.isISOControl() || isBidiControl(it) }) return null
        if (!WEB.containsMatchIn(data)) return null
        return Incoming.Open(data)
    }

    /** SEND text/plain: the first http(s) link if there is one, otherwise the cleaned text. */
    fun send(type: String?, text: CharSequence?): Incoming? {
        if (type == null || !type.trim().equals("text/plain", ignoreCase = true)) return null
        if (text == null || text.length > MAX_SHARED) return null
        val cleaned = text.toString()
            .filterNot { isBidiControl(it) || (it.isISOControl() && !it.isWhitespace()) }
            .replace(Regex("\\s+"), " ")
            .trim()
        if (cleaned.isEmpty()) return null
        val link = LINK.find(cleaned)?.value?.trimEnd { it in TRAILING }
        return if (link != null && link.length <= MAX_URL && view(link) != null) Incoming.Shared(link, true)
        else Incoming.Shared(cleaned.take(MAX_SHOWN), false)
    }

    /** Android adapter. A relaunch from Recents repeats the original intent and is ignored. */
    fun from(intent: Intent?): Incoming? {
        if (intent == null || intent.flags and Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY != 0) return null
        return runCatching {
            when (intent.action) {
                Intent.ACTION_VIEW -> view(intent.dataString)
                Intent.ACTION_SEND -> send(intent.type, intent.getCharSequenceExtra(Intent.EXTRA_TEXT))
                else -> null
            }
        }.getOrNull() // A hostile Bundle can throw while unparcelling.
    }

    /** Explicit direction marks and embeddings can disguise an address; they never pass through. */
    private fun isBidiControl(c: Char): Boolean =
        c in '‪'..'‮' || c in '⁦'..'⁩' || c == '‎' || c == '‏' || c == '؜'
}
