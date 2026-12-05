package com.voidhorizon.browser.print

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.GeckoSession.SelectionActionDelegate as Gecko

class SelectionPrintTest {
    private val geckoFloating = arrayOf(
        Gecko.ACTION_CUT, Gecko.ACTION_COPY, Gecko.ACTION_PASTE, Gecko.ACTION_SELECT_ALL,
        Gecko.ACTION_PASTE_AS_PLAIN_TEXT, "android.intent.action.PROCESS_TEXT",
    )

    @Test fun printSitsRightAfterSelectAllAndBeforeOtherAppsActions() {
        val actions = SelectionPrint.withPrint(geckoFloating)
        assertEquals(Gecko.ACTION_SELECT_ALL, actions[3])
        assertEquals(SelectionPrint.ACTION, actions[4])
        assertEquals(geckoFloating.size + 1, actions.size)
        assertEquals("android.intent.action.PROCESS_TEXT", actions.last())
    }

    @Test fun printIsAddedOnceAndAppendedWithoutSelectAll() {
        val once = SelectionPrint.withPrint(geckoFloating)
        assertSame(once, SelectionPrint.withPrint(once))
        assertArrayEquals(arrayOf(Gecko.ACTION_COPY, SelectionPrint.ACTION), SelectionPrint.withPrint(arrayOf(Gecko.ACTION_COPY)))
    }

    @Test fun offeredOnlyForCopyableVisibleTextOutsidePrivateTabs() {
        assertTrue(SelectionPrint.offered("words", 0, copyAllowed = true, otherAppsAllowed = true))
        assertTrue("Selected text in a field", SelectionPrint.offered("words", Gecko.FLAG_IS_EDITABLE, true, true))
        assertFalse("Private tab", SelectionPrint.offered("words", 0, true, otherAppsAllowed = false))
        assertFalse("Copy not allowed", SelectionPrint.offered("words", 0, copyAllowed = false, otherAppsAllowed = true))
        assertFalse("Password field", SelectionPrint.offered("secret", Gecko.FLAG_IS_PASSWORD or Gecko.FLAG_IS_EDITABLE, true, true))
        assertFalse("Caret only", SelectionPrint.offered("", Gecko.FLAG_IS_COLLAPSED, true, true))
        assertFalse("Blank", SelectionPrint.offered(" \n\t", 0, true, true))
        assertFalse("No text", SelectionPrint.offered(null, 0, true, true))
    }

    @Test fun prepareNormalisesLineBreaksAndDropsControlCharacters() {
        val prepared = SelectionPrint.prepare("\r\n\n  first\r\nsecond\rthird\u0000\u001b[0m\tend \u0085\n\n")!!
        assertEquals("first\nsecond\nthird[0m\tend", prepared.text)
        assertFalse(prepared.shortened)
        assertNull(SelectionPrint.prepare(" \r\n\t "))
        assertNull(SelectionPrint.prepare("\u0000\u0007"))
        assertNull(SelectionPrint.prepare(null))
        assertEquals("Ünïcødé 漢字 😀", SelectionPrint.prepare("Ünïcødé 漢字 😀")!!.text)
    }

    @Test fun aLongSelectionIsShortenedWithoutSplittingACharacter() {
        val exact = "a".repeat(SelectionPrint.MAX_CHARS)
        assertFalse(SelectionPrint.prepare(exact)!!.shortened)
        val long = SelectionPrint.prepare("b".repeat(SelectionPrint.MAX_CHARS + 50))!!
        assertTrue(long.shortened)
        assertEquals(SelectionPrint.MAX_CHARS, long.text.length)
        // An emoji (two UTF-16 units) straddling the limit is left out whole.
        val straddle = SelectionPrint.prepare("c".repeat(SelectionPrint.MAX_CHARS - 1) + "😀" + "d")!!
        assertTrue(straddle.shortened)
        assertEquals(SelectionPrint.MAX_CHARS - 1, straddle.text.length)
        assertFalse(Character.isHighSurrogate(straddle.text.last()))
    }

    @Test fun pageBoxUsesHalfInchMarginsOrThePrintersLargerOnes() {
        // A4 = 8.27 x 11.69 in.
        val a4 = SelectionPrint.pageBox(8268, 11692)
        assertEquals(595, a4.width)
        assertEquals(841, a4.height)
        assertEquals(36f, a4.left, 0.001f)
        assertEquals(36f, a4.top, 0.001f)
        assertEquals(595 - 36f, a4.right, 0.001f)
        assertEquals(841 - 36f, a4.bottom, 0.001f)
        val wide = SelectionPrint.pageBox(8500, 11000, minLeftMils = 1000, minBottomMils = 250)
        assertEquals(72f, wide.left, 0.001f)
        assertEquals(792 - 36f, wide.bottom, 0.001f)
        assertEquals(612 - 72f - 36f, wide.textWidth, 0.001f)
    }

    @Test fun paginateFillsPagesWithWholeLines() {
        // 10 lines, 15 points each; 40 points per page fits 2 lines.
        val pages = SelectionPrint.paginate(10, { it * 15 }, { (it + 1) * 15 }, 40f)
        assertEquals(listOf(0..1, 2..3, 4..5, 6..7, 8..9), pages)
        assertEquals(listOf(0..9), SelectionPrint.paginate(10, { it * 15 }, { (it + 1) * 15 }, 150f))
        assertEquals(emptyList<IntRange>(), SelectionPrint.paginate(0, { 0 }, { 0 }, 40f))
    }

    @Test fun aLineTallerThanThePageStillGetsAPageAndTheLoopEnds() {
        val pages = SelectionPrint.paginate(3, { it * 100 }, { (it + 1) * 100 }, 40f)
        assertEquals(listOf(0..0, 1..1, 2..2), pages)
    }

    @Test fun requestedPagesStayInsideTheDocumentAndCollapseIntoRanges() {
        val all = SelectionPrint.requested(5, listOf(0..Int.MAX_VALUE))
        assertEquals(listOf(0, 1, 2, 3, 4), all)
        assertEquals(listOf(0..4), SelectionPrint.collapse(all))
        val some = SelectionPrint.requested(6, listOf(0..0, 2..3, 5..9))
        assertEquals(listOf(0, 2, 3, 5), some)
        assertEquals(listOf(0..0, 2..3, 5..5), SelectionPrint.collapse(some))
        assertEquals(emptyList<Int>(), SelectionPrint.requested(2, listOf(4..7)))
    }
}
