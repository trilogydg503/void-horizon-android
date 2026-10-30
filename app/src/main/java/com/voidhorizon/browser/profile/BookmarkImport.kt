package com.voidhorizon.browser.profile

import com.voidhorizon.browser.browser.AddressInput
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.SearchProvider
import java.net.URI
import java.nio.ByteBuffer
import java.nio.charset.CodingErrorAction
import java.util.UUID

/** Inert Netscape HTML tokenizer. It never renders HTML, expands external entities or fetches a URL. */
object BookmarkImport {
    const val MAX_BYTES = BookmarkExport.MAX_BYTES
    private const val MAX_TAGS = 100_000
    private const val MAX_TAG = 16_384
    private const val MAX_DEPTH = 64
    data class Entry(val url: String, val title: String, val folder: String?, val added: Long)
    data class Parsed(val entries: List<Entry>, val folders: List<String>, val unsafe: Int,
                      val separate: Int, val duplicates: Int, val limited: Int)
    data class Plan(val before: List<Bookmark>, val beforeFolders: List<BookmarkFolder>,
                    val bookmarks: List<Bookmark>, val folders: List<BookmarkFolder>,
                    val added: Int, val addedFolders: Int, val duplicates: Int, val limited: Int,
                    val unsafe: Int, val separate: Int)

    private val entity = Regex("&(#(?:[xX][0-9a-fA-F]{1,6}|[0-9]{1,7})|amp|lt|gt|quot|apos|nbsp);", RegexOption.IGNORE_CASE)
    fun decode(text: String): String = entity.replace(text) { match ->
        val value = match.groupValues[1]
        when (value.lowercase()) {
            "amp" -> "&"; "lt" -> "<"; "gt" -> ">"; "quot" -> "\""; "apos" -> "'"; "nbsp" -> " "
            else -> {
                val point = if (value.startsWith("#x", true)) value.drop(2).toIntOrNull(16) else value.drop(1).toIntOrNull()
                if (point == null || point !in 1..0x10ffff || point in 0xd800..0xdfff) "\uFFFD" else String(Character.toChars(point))
            }
        }
    }

    private data class Tag(val name: String, val closing: Boolean, val attrs: Map<String, String>, val repeatedHref: Boolean)
    private fun tag(raw: String): Tag {
        var i = 0
        fun spaces() { while (i < raw.length && raw[i].isWhitespace()) i++ }
        spaces()
        val closing = raw.getOrNull(i) == '/'
        if (closing) i++
        val start = i
        while (i < raw.length && (raw[i].isLetterOrDigit() || raw[i] == '-')) i++
        val name = raw.substring(start, i).lowercase()
        val attrs = mutableMapOf<String, String>()
        var duplicate = false
        while (i < raw.length) {
            spaces()
            val keyStart = i
            while (i < raw.length && !raw[i].isWhitespace() && raw[i] !in "=/>\"'") i++
            if (i == keyStart) { i++; continue }
            val key = raw.substring(keyStart, i).lowercase()
            spaces()
            var value = ""
            if (raw.getOrNull(i) == '=') {
                i++; spaces()
                val quote = raw.getOrNull(i)
                if (quote == '\'' || quote == '"') {
                    i++
                    val from = i
                    while (i < raw.length && raw[i] != quote) i++
                    value = raw.substring(from, i)
                    if (i < raw.length) i++
                } else {
                    val from = i
                    while (i < raw.length && !raw[i].isWhitespace() && raw[i] != '>') i++
                    value = raw.substring(from, i)
                }
            }
            if (key == "href" && attrs.containsKey(key)) duplicate = true
            if (key in setOf("href", "add_date") && !attrs.containsKey(key)) attrs[key] = decode(value)
        }
        return Tag(name, closing, attrs, duplicate)
    }

    fun parse(bytes: ByteArray): Parsed {
        require(bytes.size <= MAX_BYTES) { "too-large" }
        val html = Charsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
            .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(bytes)).toString().removePrefix("\uFEFF")
        require(Regex("<!DOCTYPE\\s+NETSCAPE-Bookmark-file-1\\s*>", RegexOption.IGNORE_CASE)
            .containsMatchIn(html.take(4096))) { "not-bookmarks" }
        val entries = mutableListOf<Entry>()
        val folders = linkedSetOf<String>()
        val seen = hashSetOf<String>()
        val stack = mutableListOf<String?>()
        var pendingFolder: String? = null
        var capture: String? = null
        var anchor: Tag? = null
        val label = StringBuilder()
        var unsafe = 0; var separate = 0; var duplicates = 0; var limited = 0
        fun finish() {
            val title = decode(label.toString())
            if (capture == "h3") {
                val parent = stack.lastOrNull()
                val full = listOfNotNull(parent, title).joinToString(" / ")
                // The UI supports one level and 80 code points per folder.
                val clean = full.replace(Regex("[\\p{Cc}\\p{Cf}]"), " ").replace(Regex("\\s+"), " ").trim()
                val bounded = clean.take(clean.offsetByCodePoints(0, minOf(80, clean.codePointCount(0, clean.length))))
                pendingFolder = BookmarkRules.folderName(bounded)
                pendingFolder?.let { folders.add(it) }
                require(folders.size <= 2_000) { "too-many-folders" }
            } else if (capture == "a") {
                val a = anchor!!
                val raw = a.attrs["href"].orEmpty().trim()
                val resolved = AddressInput.resolve(raw, SearchProvider.NONE)
                when {
                    resolved is AddressResult.SeparateNetwork -> separate++
                    a.repeatedHref || !BookmarkRules.acceptableUrl(raw) || resolved !is AddressResult.Navigate ||
                        !BookmarkRules.acceptableUrl(resolved.url) ||
                        runCatching { URI(raw).rawUserInfo != null }.getOrDefault(true) -> unsafe++
                    !seen.add(resolved.url) -> duplicates++
                    entries.size >= BookmarkRules.MAX_BOOKMARKS -> limited++
                    else -> entries += Entry(resolved.url, HistoryRules.cleanTitle(title).ifEmpty { resolved.url.take(BookmarkRules.MAX_TITLE) }, stack.lastOrNull(),
                        a.attrs["add_date"]?.toLongOrNull()?.takeIf { it in 0..Long.MAX_VALUE / 1000 }?.times(1000) ?: 0)
                }
            }
            capture = null; anchor = null; label.clear()
        }
        var i = 0; var tags = 0
        while (i < html.length) {
            if (html[i] != '<') {
                val end = html.indexOf('<', i).let { if (it < 0) html.length else it }
                if (capture != null && label.length < 4096) label.append(html, i, minOf(end, i + 4096 - label.length))
                i = end; continue
            }
            if (html.startsWith("<!--", i)) {
                val end = html.indexOf("-->", i + 4)
                i = if (end < 0) html.length else end + 3
                continue
            }
            require(++tags <= MAX_TAGS) { "too-many-tags" }
            var end = i + 1; var quote: Char? = null
            while (end < html.length && (html[end] != '>' || quote != null)) {
                val c = html[end]
                if (quote != null) { if (c == quote) quote = null } else if (c == '\'' || c == '"') quote = c
                require(end - i <= MAX_TAG) { "tag-too-large" }
                end++
            }
            require(end < html.length) { "incomplete-tag" }
            val t = tag(html.substring(i + 1, end)); i = end + 1
            if (!t.closing && t.name in setOf("script", "style", "textarea", "title")) {
                val close = Regex("</${t.name}\\s*>", RegexOption.IGNORE_CASE).find(html, i)
                i = close?.range?.last?.plus(1) ?: html.length
                continue
            }
            when {
                t.name in setOf("a", "h3") && !t.closing -> {
                    if (capture != null) finish()
                    capture = t.name; anchor = t; label.clear()
                }
                t.closing && t.name == capture -> finish()
                t.name == "dl" && !t.closing -> {
                    if (capture != null) finish()
                    require(stack.size < MAX_DEPTH) { "too-deep" }
                    stack.add(pendingFolder ?: stack.lastOrNull()); pendingFolder = null
                }
                t.name == "dl" && t.closing -> {
                    if (capture != null) finish()
                    if (stack.isNotEmpty()) stack.removeAt(stack.lastIndex)
                    pendingFolder = null
                }
            }
        }
        if (capture != null) finish()
        return Parsed(entries.toList(), folders.toList(), unsafe, separate, duplicates, limited)
    }

    /** Pure merge, leaving all existing IDs, titles and folders unchanged. Revalidated when committed. */
    fun plan(parsed: Parsed, before: List<Bookmark>, beforeFolders: List<BookmarkFolder>, now: Long = System.currentTimeMillis(),
             id: () -> String = { UUID.randomUUID().toString() }): Plan {
        val groups = beforeFolders.toMutableList()
        var limited = parsed.limited
        for (name in parsed.folders) if (groups.none { it.name.equals(name, true) }) {
            if (groups.size < BookmarkRules.MAX_FOLDERS) groups += BookmarkFolder(id(), name) else limited++
        }
        val seen = before.map { (AddressInput.resolve(it.url, SearchProvider.NONE) as? AddressResult.Navigate)?.url ?: it.url }.toHashSet()
        val added = mutableListOf<Bookmark>()
        var duplicates = parsed.duplicates
        for (entry in parsed.entries) {
            val folder = entry.folder?.let { name -> groups.firstOrNull { it.name.equals(name, true) }?.id }
            when {
                !seen.add(entry.url) -> duplicates++
                before.size + added.size >= BookmarkRules.MAX_BOOKMARKS || (entry.folder != null && folder == null) -> limited++
                else -> added += Bookmark(id(), entry.url, entry.title, entry.added.coerceIn(0, maxOf(0, now)), folder)
            }
        }
        return Plan(before.toList(), beforeFolders.toList(), added.asReversed() + before, groups.toList(), added.size,
            groups.size - beforeFolders.size, duplicates, limited, parsed.unsafe, parsed.separate)
    }
}
