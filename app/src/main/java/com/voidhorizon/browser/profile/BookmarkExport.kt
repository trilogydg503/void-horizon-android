package com.voidhorizon.browser.profile

/**
 * Inert UTF-8 Netscape bookmark HTML, the format other browsers import (desktop parity,
 * Slice 6a). Folder names, titles and addresses are escaped; nothing in it runs or loads.
 * Unfiled bookmarks first, then one `<H3>` section per folder; oldest first in each.
 */
object BookmarkExport {
    const val MAX_BYTES = 32 * 1024 * 1024
    const val FILE_NAME = "void-horizon-bookmarks.html"

    fun escape(text: String): String = buildString(text.length) {
        for (c in text) when (c) {
            '&' -> append("&amp;")
            '<' -> append("&lt;")
            '>' -> append("&gt;")
            '"' -> append("&quot;")
            '\'' -> append("&#39;")
            else -> append(c)
        }
    }

    /** [bookmarks] newest first, as the store keeps them. Null when the file would exceed [MAX_BYTES]. */
    fun html(bookmarks: List<Bookmark>, folders: List<BookmarkFolder>): String? {
        val oldestFirst = bookmarks.asReversed().filter { BookmarkRules.acceptableUrl(it.url) }
        val known = folders.map { it.id }.toSet()
        val out = StringBuilder()
        out.append("<!DOCTYPE NETSCAPE-Bookmark-file-1>\n")
            .append("<META HTTP-EQUIV=\"Content-Type\" CONTENT=\"text/html; charset=UTF-8\">\n")
            .append("<TITLE>VOID HORIZON Bookmarks</TITLE>\n")
            .append("<H1>Bookmarks</H1>\n")
            .append("<DL><p>\n")
        fun links(folderId: String?, indent: String) {
            for (b in oldestFirst) {
                val home = b.folderId?.takeIf { it in known }
                if (home != folderId) continue
                out.append(indent).append("<DT><A HREF=\"").append(escape(b.url)).append("\" ADD_DATE=\"")
                    .append(maxOf(b.added, 0L) / 1000).append("\">").append(escape(b.title)).append("</A>\n")
            }
        }
        links(null, "  ")
        for (folder in folders) {
            out.append("  <DT><H3>").append(escape(folder.name)).append("</H3>\n").append("  <DL><p>\n")
            links(folder.id, "    ")
            out.append("  </DL><p>\n")
        }
        out.append("</DL><p>\n")
        val text = out.toString()
        return text.takeIf { it.toByteArray(Charsets.UTF_8).size <= MAX_BYTES }
    }
}
