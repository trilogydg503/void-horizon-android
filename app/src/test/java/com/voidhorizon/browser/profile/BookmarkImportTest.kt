package com.voidhorizon.browser.profile

import org.junit.Assert.*
import org.junit.Test

class BookmarkImportTest {
    private fun parse(body: String) = BookmarkImport.parse(("<!DOCTYPE NETSCAPE-Bookmark-file-1>\n" + body).toByteArray())
    @Test fun exportedBookmarksRoundTripWithEscapedTextAndEmptyFolders() {
        val folders = listOf(BookmarkFolder("f", "Work & <Fun>"), BookmarkFolder("e", "Empty"))
        val marks = listOf(Bookmark("a", "https://a.example/?x=1&y=2", "A <&> 'x'", 1_000, "f"))
        val parsed = BookmarkImport.parse(BookmarkExport.html(marks, folders)!!.toByteArray())
        assertEquals("A <&> 'x'", parsed.entries.single().title)
        assertEquals("https://a.example/?x=1&y=2", parsed.entries.single().url)
        assertEquals(listOf("Work & <Fun>", "Empty"), parsed.folders)
        assertEquals("Work & <Fun>", parsed.entries.single().folder)
    }
    @Test fun nestedFoldersFlattenAndMixedAttributeSyntaxIsAccepted() {
        val parsed = parse("<DL><DT><H3>Top</H3><DL><H3>Child</H3><DL><A HREF='https://b.example/' ADD_DATE=2>B <b>bold</b></A></DL></DL></DL>")
        assertEquals("Top / Child", parsed.entries.single().folder)
        assertEquals("B bold", parsed.entries.single().title)
        assertEquals(2000L, parsed.entries.single().added)
    }
    @Test fun unsafeAndSeparateNetworksAreCountedWithoutExecutingOrIncludingThem() {
        val parsed = parse("""<DL><SCRIPT><A HREF="https://hidden.example/">hidden</A></SCRIPT>
            <!-- <A HREF="https://comment.example/">hidden</A> -->
            <A HREF="javascript:alert(1)">bad</A><A HREF="data:text/html,x">bad</A>
            <A HREF="https://abc.onion/">Tor</A><A HREF="https://abc.i2p/">I2P</A>
            <A HREF="https://user:pass@site.example/">credentials</A>
            <A HREF="https://ok.example/" HREF="javascript:x">duplicate attribute</A>
            <A HREF="https://good.example/">&lt;img src=x&gt;</A></DL>""")
        assertEquals(listOf("https://good.example/"), parsed.entries.map { it.url })
        assertEquals(4, parsed.unsafe)
        assertEquals(2, parsed.separate)
        assertEquals("<img src=x>", parsed.entries.single().title)
    }
    @Test fun duplicateAddressesDoNotReplaceExistingTitlesOrFolders() {
        val parsed = parse("<DL><A HREF='https://a.example/'>new</A><A HREF='https://a.example/'>dup</A><A HREF='https://b.example/'>B</A></DL>")
        val old = Bookmark("owner", "https://a.example/", "Owner title", 5)
        val plan = BookmarkImport.plan(parsed, listOf(old), emptyList())
        assertEquals(1, plan.added)
        assertEquals(2, plan.duplicates)
        assertEquals(old, plan.bookmarks.last())
    }
    @Test fun existingFolderNamesMergeIgnoringCaseAndLimitsNeverDropExistingData() {
        val parsed = parse("<DL><H3>WORK</H3><DL><A HREF='https://b.example/'>B</A></DL></DL>")
        val group = BookmarkFolder("f", "Work")
        val plan = BookmarkImport.plan(parsed, emptyList(), listOf(group))
        assertEquals(0, plan.addedFolders)
        assertEquals("f", plan.bookmarks.single().folderId)
        val full = (1..BookmarkRules.MAX_BOOKMARKS).map { Bookmark("$it", "https://s.example/$it", "old", 0) }
        val limited = BookmarkImport.plan(parsed, full, listOf(group))
        assertEquals(full, limited.bookmarks)
        assertEquals(1, limited.limited)
    }
    @Test fun malformedEncodingMarkupAndExcessNestingAreRejected() {
        assertThrows(Exception::class.java) { BookmarkImport.parse(byteArrayOf(0xff.toByte())) }
        assertThrows(IllegalArgumentException::class.java) { BookmarkImport.parse("<html>random page</html>".toByteArray()) }
        assertThrows(IllegalArgumentException::class.java) { parse("<A HREF='unterminated") }
        assertThrows(IllegalArgumentException::class.java) { parse("<DL>".repeat(65)) }
        assertThrows(IllegalArgumentException::class.java) { parse("<A HREF='" + "x".repeat(17000) + "'>x</A>") }
    }
    @Test fun numericEntitiesAreDecodedOnceAndInvalidScalarsAreSafe() {
        assertEquals("😀 &lt; �", BookmarkImport.decode("&#x1f600; &amp;lt; &#xD800;"))
        assertEquals("\"' ", BookmarkImport.decode("&quot;&apos;&nbsp;"))
    }
    @Test fun titlesCannotCarryBidiOverridesOrControlCharacters() {
        val parsed = parse("<A HREF='https://safe.example/'>Safe&#x202e;spoof&#10;title</A>")
        assertEquals("Safe spoof title", parsed.entries.single().title)
    }
    @Test fun idnNormalizationCannotProduceAnAddressTooLongToReload() {
        val prefix = "https://é.example/"
        val url = prefix + "a".repeat(BookmarkRules.MAX_URL - prefix.length)
        val parsed = parse("<A HREF='$url'>Oversized after normalization</A><A HREF='https://ok.example/'>OK</A>")
        assertEquals(listOf("https://ok.example/"), parsed.entries.map { it.url })
        assertEquals(1, parsed.unsafe)
    }
}
