"""Keep native recognition bounded even when hostile HTML changes its title repeatedly."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/PdfDocumentState.kt", [
        ('    private var generation = 0\n', '    private var generation = 0\n    private var probes = 0\n'),
        ('    fun token(): Int = generation\n', '''    fun token(): Int = generation

    /** At most four event-driven checks per document; no timer or permanent polling. */
    fun beginProbe(): Int? = if (showing || probes >= 4) null else generation.also { probes++ }
'''),
        ('        generation++\n        showing = false\n', '        generation++\n        probes = 0\n        showing = false\n'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('        val token = pdf.token()\n', '        val token = pdf.beginProbe() ?: return\n'),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/PdfDocumentStateTest.kt", [
        ('class PdfDocumentStateTest {\n', '''class PdfDocumentStateTest {
    @Test fun repeatedTitleEventsHaveABoundedProbeBudget() {
        val state = PdfDocumentState()
        repeat(4) { org.junit.Assert.assertNotNull(state.beginProbe()) }
        repeat(100) { org.junit.Assert.assertNull(state.beginProbe()) }
        state.reset()
        org.junit.Assert.assertNotNull(state.beginProbe())
    }

    @Test fun recognitionStopsFurtherQueriesUntilNavigation() {
        val state = PdfDocumentState()
        state.accept(state.beginProbe()!!, true)
        org.junit.Assert.assertNull(state.beginProbe())
        state.reset()
        org.junit.Assert.assertNotNull(state.beginProbe())
    }

'''),
    ]),
])
