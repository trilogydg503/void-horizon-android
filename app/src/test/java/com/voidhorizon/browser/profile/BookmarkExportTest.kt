package com.voidhorizon.browser.profile

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class BookmarkExportTest {
    private val news = BookmarkFolder("f1", "News & <Stuff>")
    private val empty = BookmarkFolder("f2", "Empty")

    @Test
    fun netscapeHtmlHasUnfiledFirstThenFoldersOldestFirst() {
        val bookmarks = listOf( // newest first, as the store keeps them
            Bookmark("c", "https://c.example/", "C", 3_000, "f1"),
            Bookmark("b", "https://b.example/", "B", 2_000),
            Bookmark("a", "https://a.example/", "A", 1_000, "f1"),
        )
        val expected = """
            <!DOCTYPE NETSCAPE-Bookmark-file-1>
            <META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">
            <TITLE>VOID HORIZON Bookmarks</TITLE>
            <H1>Bookmarks</H1>
            <DL><p>
              <DT><A HREF="https://b.example/" ADD_DATE="2">B</A>
              <DT><H3>News &amp; &lt;Stuff&gt;</H3>
              <DL><p>
                <DT><A HREF="https://a.example/" ADD_DATE="1">A</A>
                <DT><A HREF="https://c.example/" ADD_DATE="3">C</A>
              </DL><p>
              <DT><H3>Empty</H3>
              <DL><p>
              </DL><p>
            </DL><p>
        """.trimIndent() + "\n"
        assertEquals(expected, BookmarkExport.html(bookmarks, listOf(news, empty)))
    }

    @Test
    fun titlesAndAddressesCannotBreakOutOfTheMarkup() {
        // Stored addresses cannot hold raw quotes or angle brackets (acceptableUrl), but & and ' can.
        val hostile = Bookmark("x", "https://x.example/?q=1&a='b'", "</A><script>alert('t')</script>", 0)
        val html = BookmarkExport.html(listOf(hostile), emptyList())!!
        assertFalse(html.contains("<script>"))
        assertTrue(html.contains("HREF=\"https://x.example/?q=1&amp;a=&#39;b&#39;\""))
        assertTrue(BookmarkExport.escape("\"<>&'") == "&quot;&lt;&gt;&amp;&#39;")
        assertTrue(html.contains("&lt;/A&gt;&lt;script&gt;alert(&#39;t&#39;)&lt;/script&gt;</A>"))
    }

    @Test
    fun unsafeStoredAddressesAndUnknownFoldersAreHandled() {
        val html = BookmarkExport.html(listOf(
            Bookmark("o", "http://abc.onion/", "Onion", 0),
            Bookmark("j", "javascript:alert(1)", "JS", 0),
            Bookmark("m", "https://m.example/", "Missing folder", 0, "gone"),
        ), emptyList())!!
        assertFalse(html.contains("onion"))
        assertFalse(html.contains("javascript"))
        // A bookmark whose folder is missing is exported as Unfiled, never dropped.
        assertTrue(html.contains("<DT><A HREF=\"https://m.example/\""))
    }

    @Test
    fun oversizedExportIsRefused() {
        val title = "t".repeat(300)
        val many = (0 until 5_000).map { Bookmark("$it", "https://e.example/" + "p".repeat(4_000) + it, title, 0) }
        assertNull(BookmarkExport.html(many + many.map { it.copy(id = "x" + it.id) }, emptyList()))
    }

    @Test
    fun folderNamesFollowTheDesktopRule() {
        assertEquals("Work stuff", BookmarkRules.folderName("  Work\n\tstuff "))
        assertEquals("evil txt", BookmarkRules.folderName("evil‮txt"))
        assertNull(BookmarkRules.folderName("   "))
        assertNull(BookmarkRules.folderName("x".repeat(81)))
        assertEquals(80, BookmarkRules.folderName("x".repeat(80))!!.length)
        // Code points, not UTF-16 units: 80 emoji fit.
        assertEquals(160, BookmarkRules.folderName("😀".repeat(80))!!.length)
    }
}
