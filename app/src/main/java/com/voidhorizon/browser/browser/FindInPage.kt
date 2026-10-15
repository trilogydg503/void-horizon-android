package com.voidhorizon.browser.browser

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.mozilla.geckoview.GeckoSession

/**
 * Find in page for one tab, using Gecko's local finder: the query never leaves the phone and is
 * never stored. Closing (navigation, tab switch, tab close, crash) clears the highlights; a
 * result that arrives after a newer search, a close or a session change is ignored.
 */
class FindInPage(private val current: () -> GeckoSession?) {
    data class Matches(val current: Int, val total: Int, val wrapped: Boolean)

    var open by mutableStateOf(false)
        private set
    var query by mutableStateOf("")
        private set
    var matchCase by mutableStateOf(false)
        private set

    /** Null until a search for the current query answered. total 0 = no matches. */
    var matches by mutableStateOf<Matches?>(null)
        private set

    private var generation = 0
    private var searched: GeckoSession? = null

    fun show() {
        if (current() != null) open = true
    }

    /** As-you-type search for [text] (bounded), starting from the current match. */
    fun search(text: String) {
        if (!open) return
        query = text.take(MAX_QUERY)
        find(backwards = false)
    }

    fun next() = find(backwards = false)

    fun previous() = find(backwards = true)

    fun toggleMatchCase() {
        if (!open) return
        matchCase = !matchCase
        find(backwards = false)
    }

    fun close() {
        generation++
        searched?.finder?.clear()
        searched = null
        open = false
        query = ""
        matches = null
    }

    private fun find(backwards: Boolean) {
        val session = current()
        if (!open || session == null) return
        val token = ++generation
        matches = null
        if (query.isEmpty()) {
            session.finder.clear()
            return
        }
        searched = session
        val finder = session.finder
        finder.displayFlags = GeckoSession.FINDER_DISPLAY_HIGHLIGHT_ALL or GeckoSession.FINDER_DISPLAY_DRAW_LINK_OUTLINE
        val flags = (if (backwards) GeckoSession.FINDER_FIND_BACKWARDS else GeckoSession.FINDER_FIND_FORWARD) or
            (if (matchCase) GeckoSession.FINDER_FIND_MATCH_CASE else 0)
        // The same string again moves to the next/previous match; a new string searches from here.
        finder.find(query, flags).accept({ result ->
            if (token == generation && open && current() === session) {
                matches = if (result == null || !result.found) Matches(0, 0, false)
                else Matches(result.current, result.total, result.wrapped)
            }
        }, {
            if (token == generation && open && current() === session) matches = Matches(0, 0, false)
        })
    }

    companion object {
        const val MAX_QUERY = 256
    }
}
