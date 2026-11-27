package com.voidhorizon.browser.browser

import com.voidhorizon.browser.profile.Bookmark
import com.voidhorizon.browser.profile.HistoryEntry
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

class InlineAutocompleteTest {
    private val now = 1_800_000_000_000L
    private val day = 24L * 60 * 60 * 1000
    private fun visit(url: String, daysAgo: Long = 1) = HistoryEntry(url, url, "", now - daysAgo * day, 1)
    private fun mark(url: String) = Bookmark(url, url, "", 0)
    private val history = listOf(
        visit("https://www.youtube.com/watch?v=abc", 1),
        visit("http://localhost:8711/history/page.html?run=r1", 2),
    )
    private fun complete(typed: String, bookmarks: List<Bookmark> = emptyList(), visits: List<HistoryEntry> = history) =
        InlineAutocomplete.completion(typed, bookmarks, visits, now)
    private val lookup: (String) -> InlineCompletion? = { complete(it) }

    private fun caret(text: String) = AddressField(text, text.length, text.length)

    /** Types [chars] one at a time from [start], as a keyboard committing characters does. */
    private fun type(start: AddressField, chars: String, lookup: (String) -> InlineCompletion? = this.lookup): Pair<AddressField, InlineCompletion?> {
        var field = start
        var active: InlineCompletion? = null
        for (c in chars) {
            val typed = field.text.substring(0, field.min) + c
            val result = InlineAutocomplete.edit(field, active, caret(typed), lookup)
            field = result.first
            active = result.second
        }
        return field to active
    }

    @Test
    fun completesTheSiteWithoutWwwKeepingWhatWasTyped() {
        assertEquals(InlineCompletion("youtube.com", 2, "https://www.youtube.com/"), complete("yo"))
        assertEquals(InlineCompletion("YOutube.com", 2, "https://www.youtube.com/"), complete("YO"))
        assertEquals(InlineCompletion("www.youtube.com", 6, "https://www.youtube.com/"), complete("www.yo"))
        assertEquals(InlineCompletion("https://www.youtube.com", 14, "https://www.youtube.com/"), complete("https://www.yo"))
        // As with the rows, `www.` is only left out without a scheme.
        assertNull(complete("https://yo"))
        assertEquals("http://localhost:8711", complete("http://lo")?.text)
        assertEquals("localhost:8711", complete("lo")?.text)
        assertEquals("http://localhost:8711/", complete("lo")?.url)
    }

    @Test
    fun pastTheHostItCompletesTheFullAddressAndThePathMatchesExactly() {
        assertEquals("youtube.com/watch?v=abc", complete("youtube.com/w")?.text)
        assertEquals("https://www.youtube.com/watch?v=abc", complete("youtube.com/w")?.url)
        assertNull(complete("youtube.com/W"))
    }

    @Test
    fun bookmarksComeFirstLikeTheRows() {
        val bookmarks = listOf(mark("https://yoga.test/"))
        assertEquals(InlineCompletion("yoga.test", 2, "https://yoga.test/"), complete("yo", bookmarks))
    }

    @Test
    fun nothingForSearchesExactAddressesSchemesOrOldHistory() {
        assertNull(complete("yo tube"))
        assertNull(complete("youtube.com"))
        assertNull(complete("https://"))
        assertNull(complete(""))
        assertNull(complete("ol", visits = listOf(visit("https://old.test/", 91))))
        assertNull(complete("abc", visits = listOf(visit("https://abc.onion/"))))
    }

    @Test
    fun bug109MobileSitesCompleteWithoutTheirMPrefixAndGoOpensThem() {
        val visits = listOf(visit("https://m.youtube.com/watch?v=abc"))
        assertEquals(InlineCompletion("youtube.com", 3, "https://m.youtube.com/"), complete("you", visits = visits))
        assertEquals(InlineCompletion("m.youtube.com", 3, "https://m.youtube.com/"), complete("m.y", visits = visits))
        assertEquals("youtube.com/watch?v=abc", complete("youtube.com/w", visits = visits)?.text)
    }

    @Test
    fun typingCompletesAndHighlightsTheAddedPart() {
        val (field, active) = type(caret(""), "yo")
        assertEquals(AddressField("youtube.com", 2, 11), field)
        assertEquals("https://www.youtube.com/", active?.url)
    }

    @Test
    fun typingOverTheWholeSelectedAddressCompletes() {
        val current = "https://example.org/page"
        val (field, active) = type(AddressField(current, 0, current.length), "y")
        assertEquals(AddressField("youtube.com", 1, 11), field)
        assertEquals("youtube.com", active?.text)
    }

    @Test
    fun typingTheNextCharacterKeepsTheCompletionAndAMismatchDropsIt() {
        val (field, active) = type(caret(""), "you")
        assertEquals(AddressField("youtube.com", 3, 11), field)
        val (mismatch, gone) = InlineAutocomplete.edit(field, active, caret("youx"), lookup)
        assertEquals(caret("youx"), mismatch)
        assertNull(gone)
    }

    @Test
    fun deletingRemovesTheCompletionAndDoesNotBringItBack() {
        val (field, active) = type(caret(""), "you")
        // Backspace over the highlight removes only the highlight.
        val (deleted, none) = InlineAutocomplete.edit(field, active, caret("you"), lookup)
        assertEquals(caret("you"), deleted)
        assertNull(none)
        // A second backspace deletes a typed character, still without completing.
        val (shorter, stillNone) = InlineAutocomplete.edit(deleted, null, caret("yo"), lookup)
        assertEquals(caret("yo"), shorter)
        assertNull(stillNone)
    }

    @Test
    fun pastesWholeWordsAndEditsInTheMiddleNeverComplete() {
        assertEquals(caret("youtube.com/w") to null, InlineAutocomplete.edit(caret(""), null, caret("youtube.com/w"), lookup))
        assertEquals(caret("you") to null, InlineAutocomplete.edit(caret("y"), null, caret("you"), lookup))
        // The caret is not at the end: typing in the middle of "lcalhost" never completes.
        val middle = AddressField("localhost", 2, 2)
        assertEquals(middle to null, InlineAutocomplete.edit(AddressField("lcalhost", 1, 1), null, middle, lookup))
    }

    @Test
    fun aKeyboardThatRewritesItsComposingWordDropsTheStaleTail() {
        val (field, active) = type(caret(""), "yo")
        // Gboard re-composes "yo" -> "you" and leaves the tail after the caret.
        val stale = AddressField("you" + "utube.com", 3, 3, composeStart = 0, composeEnd = 3)
        val (next, kept) = InlineAutocomplete.edit(field, active, stale, lookup)
        assertEquals(AddressField("youtube.com", 3, 11), next)
        assertEquals("youtube.com", kept?.text)
        // Composing "yo" -> "yox" with the tail left behind: only what was typed stays.
        val mismatch = AddressField("yox" + "utube.com", 3, 3, composeStart = 0, composeEnd = 3)
        assertEquals(AddressField("yox", 3, 3, 0, 3) to null, InlineAutocomplete.edit(field, active, mismatch, lookup))
    }

    @Test
    fun aComposingCharacterThatReplacesTheHighlightCompletes() {
        val (field, active) = type(caret(""), "yo")
        val composed = AddressField("you", 3, 3, composeStart = 2, composeEnd = 3)
        assertEquals(AddressField("youtube.com", 3, 11), InlineAutocomplete.edit(field, active, composed, lookup).first)
    }

    @Test
    fun movingTheCaretKeepsTheCompletionForGoAndOffMeansNever() {
        val (field, active) = type(caret(""), "yo")
        val moved = AddressField("youtube.com", 11, 11)
        assertEquals(moved to active, InlineAutocomplete.edit(field, active, moved, lookup))
        assertEquals(caret("yo") to null, type(caret(""), "yo") { null })
    }
}
