package com.voidhorizon.browser.browser

import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.HistoryEntry
import com.voidhorizon.browser.profile.HistoryRules

/** One local suggestion under the address bar: [shown] is the address as displayed, [url] what opens. */
data class AddressSuggestion(val url: String, val shown: String, val title: String, val bookmark: Boolean)

/**
 * Local address-bar suggestions (desktop-parity Slice 5). Pure and JVM unit-tested.
 *
 * Only the addresses of normal-tab bookmarks and history are matched, never titles, and
 * nothing leaves the phone. Bookmarks first (HTTPS, then the shorter address), then
 * history, newest first, from the last [HISTORY_DAYS] days. Until the input reaches past
 * the host, history offers site roots only (`you` → `youtube.com`), as on the desktop.
 * The host part matches without case; the rest of the address matches exactly.
 */
object AddressSuggestions {
    const val MAX_RESULTS = 5
    const val MAX_INPUT = 2_048
    const val HISTORY_DAYS = 90
    /** Host prefixes that matching may skip, as Brave/Chromium do (BUG-109: m.youtube.com). */
    val TRIVIAL_PREFIXES = listOf("www.", "m.")
    private const val DAY_MS = 24L * 60 * 60 * 1000
    private val unsafeInput = Regex("[\\s\\p{Cc}\\p{Cf}]")
    private val schemePrefix = Regex("^[a-zA-Z][a-zA-Z0-9+.-]*://")

    fun suggest(input: String, bookmarks: List<Bookmark>, history: List<HistoryEntry>, now: Long): List<AddressSuggestion> {
        if (input.isEmpty() || input.length > MAX_INPUT || unsafeInput.containsMatchIn(input)) return emptyList()
        val results = LinkedHashMap<String, AddressSuggestion>()
        bookmarks.mapNotNull { b -> rank(input, b.url)?.let { it to b } }
            .sortedBy { it.first }
            .forEach { (_, b) -> add(results, b.url, b.title, bookmark = true) }
        // Site first: until the input reaches past the host, only site roots come from history.
        val site = !Regex("/.").containsMatchIn(input.replace(schemePrefix, ""))
        val oldest = now - HISTORY_DAYS * DAY_MS
        for (entry in history) {
            if (results.size >= MAX_RESULTS) break
            if (entry.lastVisited < oldest) continue
            val parts = Parts.of(entry.url) ?: continue
            val candidate = if (site) parts.origin + "/" else entry.url
            if (rank(input, candidate) == null) continue
            add(results, candidate, if (candidate == entry.url) entry.title else "", bookmark = false)
        }
        return results.values.take(MAX_RESULTS)
    }

    private fun add(results: LinkedHashMap<String, AddressSuggestion>, url: String, title: String, bookmark: Boolean) {
        if (results.size >= MAX_RESULTS || url in results) return
        val parts = Parts.of(url) ?: return
        results[url] = AddressSuggestion(url, if (parts.https) parts.bare else parts.display,
            HistoryRules.cleanTitle(title), bookmark)
    }

    /**
     * Sort key when [url] completes [input], else null. Desktop rule: candidates are the full
     * address, the address without its scheme and, for `www.` hosts, without `www.`; a
     * candidate must be longer than the input; a scheme alone never completes.
     */
    fun rank(input: String, url: String): String? {
        val parts = Parts.of(url) ?: return null
        val candidates = buildList {
            add(parts.display)
            add(parts.bare)
            trimTrivial(parts.bare)?.let(::add)
        }
        var best: String? = null
        for (candidate in candidates) {
            if (candidate.length <= input.length) continue
            val schemeEnd = candidate.indexOf("://").let { if (it < 0) -1 else it + 3 }
            if (schemeEnd > 0 && input.length <= schemeEnd) continue
            val authorityEnd = candidate.indexOf('/', maxOf(schemeEnd, 0)).let { if (it < 0) candidate.length else it }
            val hostLength = minOf(input.length, authorityEnd)
            if (!candidate.regionMatches(0, input, 0, hostLength, ignoreCase = true)) continue
            if (!candidate.regionMatches(hostLength, input, hostLength, input.length - hostLength)) continue
            val key = (if (parts.https) "0" else "1") + candidate.length.toString().padStart(4, '0') + url
            if (best == null || key < best) best = key
        }
        return best
    }

    /**
     * [bare] (an address without its scheme) without a leading `www.` or `m.`, or null when it has
     * none or what remains would not be a domain (`m.com` is not `com`).
     */
    fun trimTrivial(bare: String): String? {
        val host = bare.substringBefore('/').lowercase()
        val prefix = TRIVIAL_PREFIXES.firstOrNull { host.startsWith(it) && host.indexOf('.', it.length) > it.length }
            ?: return null
        return bare.substring(prefix.length)
    }

    /** A stored http(s) address split by plain string rules; null for anything else. */
    private class Parts(val https: Boolean, val host: String, val origin: String, val display: String, val bare: String) {
        companion object {
            fun of(url: String): Parts? {
                if (url.length > MAX_INPUT * 2) return null
                val https = url.startsWith("https://")
                if (!https && !url.startsWith("http://")) return null
                val start = if (https) 8 else 7
                val pathStart = url.indexOf('/', start).let { if (it < 0) url.length else it }
                val authority = url.substring(start, pathStart)
                if (authority.isEmpty() || '@' in authority || '?' in authority || '#' in authority) return null
                val host = authority.substringBefore(':').lowercase()
                if (host.endsWith(".onion") || host.endsWith(".i2p")) return null
                val origin = url.substring(0, pathStart)
                val rest = url.substring(pathStart)
                // Bare roots need no slash; paths, queries and fragments stay exactly as saved.
                val display = if (rest == "/" || rest.isEmpty()) origin else url
                return Parts(https, host, origin, display, display.substring(start))
            }
        }
    }
}
