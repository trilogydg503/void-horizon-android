package com.voidhorizon.browser.browser

import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.HistoryEntry

/**
 * What the address field holds: [text], the selection [start]..[end] (either order) and the
 * keyboard's composing region [composeStart]..[composeEnd], or -1 when there is none.
 */
data class AddressField(
    val text: String,
    val start: Int,
    val end: Int,
    val composeStart: Int = -1,
    val composeEnd: Int = -1,
) {
    val min get() = minOf(start, end)
    val max get() = maxOf(start, end)
}

/**
 * An inline completion: the field shows [text], of which the first [typedLength] characters
 * were typed and the rest is the highlighted tail. Pressing Go on exactly [text] opens [url].
 */
data class InlineCompletion(val text: String, val typedLength: Int, val url: String)

/**
 * Inline address completion, as in Brave's address bar: typing `yo` fills in `youtube.com` and
 * highlights the added part. Pure and JVM unit-tested; the matches are the first local
 * suggestion ([AddressSuggestions]), so the same privacy rules apply and nothing leaves the
 * phone.
 *
 * It completes only while the user types one character at the end. A paste, a whole word
 * committed at once, a deletion or an edit in the middle never completes. Typing a character
 * replaces the highlighted tail, exactly as typing over any selection does.
 */
object InlineAutocomplete {
    /** The completion for [typed], from the first local suggestion that extends it. */
    fun completion(typed: String, bookmarks: List<Bookmark>, history: List<HistoryEntry>, now: Long): InlineCompletion? {
        for (row in AddressSuggestions.suggest(typed, bookmarks, history, now)) {
            val tail = forms(row).firstNotNullOfOrNull { form -> tailOf(typed, form) } ?: continue
            return InlineCompletion(typed + tail, typed.length, row.url)
        }
        return null
    }

    /**
     * The field after the keyboard turned [previous] into [next], and the completion now on
     * show. [active] is the completion shown in [previous], if any; [lookup] finds one for
     * typed text and returns null when completion is off.
     */
    fun edit(
        previous: AddressField,
        active: InlineCompletion?,
        next: AddressField,
        lookup: (String) -> InlineCompletion?,
    ): Pair<AddressField, InlineCompletion?> {
        if (next.text == previous.text) {
            // Only the selection or composing region moved. Go still takes the completion.
            return next to active?.takeIf { it.text == next.text }
        }
        var edited = next
        val shown = active?.takeIf { it.text == previous.text && previous.min == it.typedLength && previous.max == it.text.length }
        if (shown != null) {
            // Some keyboards (Gboard while composing) rewrite the typed part and leave the tail.
            val tail = shown.text.substring(shown.typedLength)
            val cut = edited.text.length - tail.length
            if (tail.isNotEmpty() && cut >= 0 && edited.text.endsWith(tail) && edited.min == cut) {
                val text = edited.text.substring(0, cut)
                val composing = edited.composeStart in 0 until edited.composeEnd && edited.composeEnd <= cut
                edited = AddressField(text, cut, cut,
                    if (composing) edited.composeStart else -1, if (composing) edited.composeEnd else -1)
            }
        }
        val base = previous.text.substring(0, previous.min)
        val typing = previous.max == previous.text.length &&
            edited.start == edited.end && edited.end == edited.text.length &&
            edited.text.length == base.length + 1 && edited.text.startsWith(base)
        val completion = if (typing) lookup(edited.text) else null
        if (completion == null || completion.typedLength != edited.text.length || !completion.text.startsWith(edited.text)) {
            return edited to null
        }
        return AddressField(completion.text, completion.typedLength, completion.text.length) to completion
    }

    /** The forms the rows match ([AddressSuggestions.rank]), shortest first: no `www.`, bare, with scheme. */
    private fun forms(row: AddressSuggestion): List<String> {
        val https = row.url.startsWith("https://")
        val display = if (https) "https://" + row.shown else row.shown
        val bare = display.substringAfter("://")
        return buildList {
            if (bare.startsWith("www.", ignoreCase = true)) add(bare.substring(4))
            add(bare)
            add(display)
        }
    }

    /**
     * The part of [form] after [typed] when [form] extends it, keeping what the user typed.
     * As in [AddressSuggestions.rank]: the host matches without case, the rest exactly, and a
     * scheme alone never completes.
     */
    private fun tailOf(typed: String, form: String): String? {
        if (form.length <= typed.length) return null
        val schemeEnd = form.indexOf("://").let { if (it < 0) -1 else it + 3 }
        if (schemeEnd > 0 && typed.length <= schemeEnd) return null
        val authorityEnd = form.indexOf('/', maxOf(schemeEnd, 0)).let { if (it < 0) form.length else it }
        val hostLength = minOf(typed.length, authorityEnd)
        if (!form.regionMatches(0, typed, 0, hostLength, ignoreCase = true)) return null
        if (!form.regionMatches(hostLength, typed, hostLength, typed.length - hostLength)) return null
        return form.substring(typed.length)
    }
}
