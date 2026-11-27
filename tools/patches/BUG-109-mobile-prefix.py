"""BUG-109: `you` must find m.youtube.com. Address matching skipped only a leading `www.`; like
Brave/Chromium, the mobile `m.` is trivial too, for the suggestion rows and inline completion."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/AddressSuggestions.kt", [
        ('''    const val HISTORY_DAYS = 90
''', '''    const val HISTORY_DAYS = 90
    /** Host prefixes that matching may skip, as Brave/Chromium do (BUG-109: m.youtube.com). */
    val TRIVIAL_PREFIXES = listOf("www.", "m.")
'''),
        ('''            add(parts.bare)
            if (parts.host.startsWith("www.")) add(parts.bare.removePrefix("www."))
        }''', '''            add(parts.bare)
            trimTrivial(parts.bare)?.let(::add)
        }'''),
        ('''    /** A stored http(s) address split by plain string rules; null for anything else. */''',
         '''    /**
     * [bare] (an address without its scheme) without a leading `www.` or `m.`, or null when it has
     * none or what remains would not be a domain (`m.com` is not `com`).
     */
    fun trimTrivial(bare: String): String? {
        val host = bare.substringBefore('/').lowercase()
        val prefix = TRIVIAL_PREFIXES.firstOrNull { host.startsWith(it) && host.indexOf('.', it.length) > it.length }
            ?: return null
        return bare.substring(prefix.length)
    }

    /** A stored http(s) address split by plain string rules; null for anything else. */'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/InlineAutocomplete.kt", [
        ('''    /** The forms the rows match ([AddressSuggestions.rank]), shortest first: no `www.`, bare, with scheme. */''',
         '''    /** The forms the rows match ([AddressSuggestions.rank]), shortest first: no `www.`/`m.`, bare, with scheme. */'''),
        ('''            if (bare.startsWith("www.", ignoreCase = true)) add(bare.substring(4))
            add(bare)''', '''            AddressSuggestions.trimTrivial(bare)?.let(::add)
            add(bare)'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/AddressSuggestionsTest.kt", [
        ('''    @Test
    fun bingSearchesOnlyOnSubmissionWithAnEncodedQuery() {''', '''    @Test
    fun bug109MobileSitesMatchWithoutTheirMPrefix() {
        val history = listOf(visit("https://m.youtube.com/watch?v=abc", title = "A video"))
        val rows = AddressSuggestions.suggest("you", emptyList(), history, now)
        assertEquals(listOf("https://m.youtube.com/"), rows.map { it.url })
        // The row still shows the real host.
        assertEquals("m.youtube.com", rows.single().shown)
        assertEquals(listOf("https://m.youtube.com/"), urls("m.you", history = history))
        assertEquals(listOf("https://m.youtube.com/watch?v=abc"), urls("youtube.com/w", history = history))
        assertEquals(listOf("https://m.youtube.com/"), urls("you", listOf(mark("https://m.youtube.com/"))))
        // What remains must still be a domain: m.com is not "com", www.org is not "org".
        assertEquals(emptyList<String>(), urls("co", history = listOf(visit("https://m.com/"))))
        assertEquals(emptyList<String>(), urls("or", history = listOf(visit("https://www.org/"))))
        assertNull(AddressSuggestions.trimTrivial("mobile.example.com"))
        assertEquals("example.com:8080/a", AddressSuggestions.trimTrivial("M.example.com:8080/a"))
    }

    @Test
    fun bingSearchesOnlyOnSubmissionWithAnEncodedQuery() {'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/InlineAutocompleteTest.kt", [
        ('''    @Test
    fun typingCompletesAndHighlightsTheAddedPart() {''', '''    @Test
    fun bug109MobileSitesCompleteWithoutTheirMPrefixAndGoOpensThem() {
        val visits = listOf(visit("https://m.youtube.com/watch?v=abc"))
        assertEquals(InlineCompletion("youtube.com", 3, "https://m.youtube.com/"), complete("you", visits = visits))
        assertEquals(InlineCompletion("m.youtube.com", 3, "https://m.youtube.com/"), complete("m.y", visits = visits))
        assertEquals("youtube.com/watch?v=abc", complete("youtube.com/w", visits = visits)?.text)
    }

    @Test
    fun typingCompletesAndHighlightsTheAddedPart() {'''),
    ]),
])
