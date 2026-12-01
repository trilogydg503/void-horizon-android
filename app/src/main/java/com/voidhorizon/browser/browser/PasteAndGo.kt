package com.voidhorizon.browser.browser

/**
 * Address bar **Paste and go** (desktop `76d2d83`, owner-agreed 2026-11-30). The clipboard is read only
 * after a tap on the menu item; the cleaned text is submitted exactly like typing it and pressing Go, so
 * [AddressInput] decides between address, search and the `.onion`/`.i2p` refusal. The text is never shown
 * in the menu and never logged.
 */
object PasteAndGo {
    /** Same limit as desktop's address input. */
    const val LIMIT = 4_096

    sealed interface Outcome {
        data class Go(val text: String) : Outcome
        data object TooLong : Outcome
        /** Nothing usable (empty or whitespace only): nothing happens. */
        data object Nothing : Outcome
    }

    // The JavaScript \s set the desktop uses, spelled out: Android's ICU regex rejects the (?U) flag, and
    // plain \s differs between the JVM (ASCII) and ICU (Unicode).
    private const val WS = "[\\t\\n\\u000B\\f\\r \\u00A0\\u1680\\u2000-\\u200A\\u2028\\u2029\\u202F\\u205F\\u3000\\uFEFF]"
    private val LINE_BREAK_RUN = Regex("$WS*[\\r\\n\\u2028\\u2029]$WS*")
    private val SPACE_RUN = Regex("$WS+")

    /**
     * As Chromium's omnibox and the desktop: whitespace runs that contain a line break are removed (a link
     * wrapped across lines joins up), other runs become one space, and the ends are trimmed.
     */
    fun clean(raw: String): String = raw.replace(LINE_BREAK_RUN, "").replace(SPACE_RUN, " ").trim()

    fun prepare(raw: CharSequence?): Outcome {
        val text = clean(raw?.toString() ?: return Outcome.Nothing)
        return when {
            text.isEmpty() -> Outcome.Nothing
            text.length > LIMIT -> Outcome.TooLong
            else -> Outcome.Go(text)
        }
    }
}
