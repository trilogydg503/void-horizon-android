package com.voidhorizon.browser.print

import org.mozilla.geckoview.GeckoSession.SelectionActionDelegate

/**
 * Rules for **Print** in the text selection toolbar. Plain JVM code, so unit tests cover it;
 * [PrintSelectionDelegate] and [TextPrintAdapter] do the Android side.
 *
 * Only the selected plain text is printed: no page markup, script, images, address or title.
 */
object SelectionPrint {
    /** Our own toolbar action id; never sent to Gecko. */
    const val ACTION = "com.voidhorizon.browser.PRINT_SELECTION"

    /** About 30 A4 pages at 11 pt. A longer selection prints its start and says so on the last page. */
    const val MAX_CHARS = 100_000

    /** Half an inch, or the printer's own minimum margin when that is larger. */
    const val MARGIN_MILS = 500

    class Prepared(val text: String, val shortened: Boolean)

    /** The page and its text box in PDF points (1/72 inch). */
    data class PageBox(
        val width: Int,
        val height: Int,
        val left: Float,
        val top: Float,
        val right: Float,
        val bottom: Float,
    ) {
        val textWidth: Float get() = right - left
        val textHeight: Float get() = bottom - top
    }

    /** Print goes right after Select all, so it sits before other apps' text actions. */
    fun withPrint(actions: Array<String>): Array<String> {
        if (ACTION in actions) return actions
        val after = actions.indexOf(SelectionActionDelegate.ACTION_SELECT_ALL)
        val at = if (after < 0) actions.size else after + 1
        return (actions.take(at) + ACTION + actions.drop(at)).toTypedArray()
    }

    /**
     * Offered only where Copy is offered (the page and Gecko allow the text out), never for
     * password fields or an empty caret, and only where other apps' text actions are allowed:
     * printing hands the text to Android's print spooler, so private tabs do not get it
     * (owner decision 2026-10-29 for text actions in private tabs).
     */
    fun offered(text: String?, flags: Int, copyAllowed: Boolean, otherAppsAllowed: Boolean): Boolean =
        otherAppsAllowed &&
            copyAllowed &&
            flags and SelectionActionDelegate.FLAG_IS_PASSWORD == 0 &&
            flags and SelectionActionDelegate.FLAG_IS_COLLAPSED == 0 &&
            !text.isNullOrBlank()

    /**
     * Line breaks become `\n`; control characters other than line breaks and tabs are dropped;
     * blank lines at either end go. Null when nothing printable is left.
     */
    fun prepare(raw: String?): Prepared? {
        if (raw.isNullOrBlank()) return null
        val clean = StringBuilder(minOf(raw.length, MAX_CHARS + 1))
        var i = 0
        while (i < raw.length) {
            val c = raw[i]
            when {
                c == '\r' -> {
                    clean.append('\n')
                    if (i + 1 < raw.length && raw[i + 1] == '\n') i++
                }
                c == '\n' || c == '\t' -> clean.append(c)
                Character.isISOControl(c) -> Unit
                else -> clean.append(c)
            }
            i++
        }
        val text = clean.toString().trim()
        if (text.isEmpty()) return null
        if (text.length <= MAX_CHARS) return Prepared(text, shortened = false)
        var end = MAX_CHARS
        if (Character.isHighSurrogate(text[end - 1])) end--
        return Prepared(text.substring(0, end), shortened = true)
    }

    /** Page size from mils (1/1000 inch), rounded down as Android's PrintedPdfDocument does. */
    fun pageBox(
        widthMils: Int,
        heightMils: Int,
        minLeftMils: Int = 0,
        minTopMils: Int = 0,
        minRightMils: Int = 0,
        minBottomMils: Int = 0,
    ): PageBox {
        fun points(mils: Int) = mils * 72f / 1000f
        val width = (widthMils / 1000f * 72f).toInt()
        val height = (heightMils / 1000f * 72f).toInt()
        return PageBox(
            width = width,
            height = height,
            left = points(maxOf(minLeftMils, MARGIN_MILS)),
            top = points(maxOf(minTopMils, MARGIN_MILS)),
            right = width - points(maxOf(minRightMils, MARGIN_MILS)),
            bottom = height - points(maxOf(minBottomMils, MARGIN_MILS)),
        )
    }

    /**
     * Splits [lineCount] laid-out lines into pages of at most [pageHeight] points. Every page
     * holds at least one line, so a line taller than the page still prints and the loop ends.
     */
    fun paginate(lineCount: Int, lineTop: (Int) -> Int, lineBottom: (Int) -> Int, pageHeight: Float): List<IntRange> {
        val pages = mutableListOf<IntRange>()
        var first = 0
        while (first < lineCount) {
            val top = lineTop(first)
            var last = first
            while (last + 1 < lineCount && lineBottom(last + 1) - top <= pageHeight) last++
            pages += first..last
            first = last + 1
        }
        return pages
    }

    /** The page indices the print dialog asked for, in order, limited to the document. */
    fun requested(pageCount: Int, ranges: List<IntRange>): List<Int> =
        (0 until pageCount).filter { page -> ranges.any { page in it } }

    /** Consecutive page indices joined into ranges, as onWriteFinished expects them. */
    fun collapse(pages: List<Int>): List<IntRange> {
        val ranges = mutableListOf<IntRange>()
        for (page in pages) {
            val last = ranges.lastOrNull()
            if (last != null && last.last + 1 == page) ranges[ranges.size - 1] = last.first..page
            else ranges += page..page
        }
        return ranges
    }
}
