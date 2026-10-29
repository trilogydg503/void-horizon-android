package com.voidhorizon.browser.prompts

import com.voidhorizon.browser.prompts.PromptValues.DateKind
import org.junit.Assert.*
import org.junit.Test
import java.time.LocalDate
import java.time.LocalTime

class PromptValuesTest {
    @Test fun pageTextIsBoundedPlainTextWithoutControlsOrBidiOverrides() {
        assertEquals("Hello\nworld", PromptValues.text("Hello\r\nworld"))
        assertEquals("abcRTLend", PromptValues.text("abc‮RTL‬\u0007end​"))
        assertEquals("a\n\n\nb", PromptValues.text("a\n\n\n\n\n\nb"))
        val long = PromptValues.text("x".repeat(10_000))
        assertEquals(PromptValues.MAX_MESSAGE + 1, long.length)
        assertTrue(long.endsWith("…"))
        assertEquals("", PromptValues.text(null))
        assertEquals("One line label", PromptValues.label("One\nline\tlabel"))
    }

    @Test fun siteLabelIsHostAndPortOnly() {
        assertEquals("example.com", PromptValues.site("https://user:pw@Example.com:443/path?q=1#f"))
        assertEquals("localhost:8723", PromptValues.site("http://localhost:8723/confirm.html?run=r"))
        assertEquals("example.com:8443", PromptValues.site("https://example.com:8443/"))
        listOf("", "about:blank", "data:text/html,x", "file:///sdcard/x", "javascript:alert(1)", "moz-extension://abc/x").forEach {
            assertNull(it, PromptValues.site(it))
        }
        assertTrue(PromptValues.insecure("http://example.com/login"))
        assertFalse(PromptValues.insecure("https://example.com/login"))
        assertFalse(PromptValues.insecure("http://localhost:8723/auth.html"))
    }

    @Test fun dateKindsFollowGeckoConstants() {
        assertEquals(listOf(DateKind.DATE, DateKind.MONTH, DateKind.WEEK, DateKind.TIME, DateKind.DATETIME_LOCAL),
            (1..5).map { PromptValues.dateKind(it) })
        assertNull(PromptValues.dateKind(0))
        assertNull(PromptValues.dateKind(6))
    }

    @Test fun parsesAndFormatsEveryInputType() {
        val d = LocalDate.of(2026, 10, 28)
        assertEquals(d, PromptValues.parseDate(DateKind.DATE, "2026-10-28"))
        assertEquals("2026-10-28", PromptValues.format(DateKind.DATE, d, null))
        assertEquals(LocalDate.of(2026, 10, 1), PromptValues.parseDate(DateKind.MONTH, "2026-10"))
        assertEquals("2026-10", PromptValues.format(DateKind.MONTH, d, null))
        // ISO week 44 of 2026 starts on Monday 26 October.
        assertEquals(LocalDate.of(2026, 10, 26), PromptValues.parseDate(DateKind.WEEK, "2026-W44"))
        assertEquals("2026-W44", PromptValues.format(DateKind.WEEK, d, null))
        // A date in early January can belong to the previous ISO week-based year.
        assertEquals("2026-W53", PromptValues.format(DateKind.WEEK, LocalDate.of(2027, 1, 1), null))
        assertEquals(LocalTime.of(9, 30), PromptValues.parseTime(DateKind.TIME, "09:30"))
        assertEquals(LocalTime.of(9, 30, 15), PromptValues.parseTime(DateKind.TIME, "09:30:15"))
        assertEquals("09:05", PromptValues.format(DateKind.TIME, null, LocalTime.of(9, 5)))
        assertEquals(d, PromptValues.parseDate(DateKind.DATETIME_LOCAL, "2026-10-28T09:30"))
        assertEquals(LocalTime.of(9, 30), PromptValues.parseTime(DateKind.DATETIME_LOCAL, "2026-10-28T09:30"))
        assertEquals("2026-10-28T21:45", PromptValues.format(DateKind.DATETIME_LOCAL, d, LocalTime.of(21, 45)))
        assertNull(PromptValues.format(DateKind.DATETIME_LOCAL, d, null))
    }

    @Test fun rejectsMalformedValuesAndBoundsRanges() {
        listOf("", "2026-13-01", "2026-02-30", "x", "2026/10/28").forEach { assertNull(it, PromptValues.parseDate(DateKind.DATE, it)) }
        listOf("2026-W00", "2026-W54", "2026W44").forEach { assertNull(it, PromptValues.parseDate(DateKind.WEEK, it)) }
        assertNull(PromptValues.parseDate(DateKind.MONTH, "2026-1"))
        assertNull(PromptValues.parseTime(DateKind.TIME, "25:00"))
        assertEquals(LocalDate.of(2026, 2, 28), PromptValues.lastDay(DateKind.MONTH, "2026-02"))
        assertEquals(LocalDate.of(2026, 11, 1), PromptValues.lastDay(DateKind.WEEK, "2026-W44"))
        assertEquals(LocalDate.of(2026, 12, 31), PromptValues.lastDay(DateKind.DATE, "2026-12-31"))
    }

    @Test fun utcMillisRoundTrips() {
        val d = LocalDate.of(2026, 3, 29) // a DST change day in Europe; UTC must not shift it
        assertEquals(d, PromptValues.dateOfUtcMillis(PromptValues.utcMillis(d)))
        assertEquals(0L, PromptValues.utcMillis(LocalDate.of(1970, 1, 1)))
    }

    @Test fun colorsAreExactSixDigitHex() {
        assertEquals("#0ff09e", PromptValues.color("#0FF09E"))
        assertEquals("#0ff09e", PromptValues.color("0ff09e"))
        listOf("#fff", "#12345g", "red", "", "#1234567", null).forEach { assertNull(it.toString(), PromptValues.color(it)) }
    }

    @Test fun pickerMimeTypesAreFilteredWithAnEverythingFallback() {
        assertArrayEquals(arrayOf("image/*", "application/pdf"), PromptValues.mimeTypes(arrayOf("IMAGE/*", "application/pdf", "image/*")))
        assertArrayEquals(arrayOf("*/*"), PromptValues.mimeTypes(arrayOf(".pdf", "", "text/plain;evil=1")))
        assertArrayEquals(arrayOf("*/*"), PromptValues.mimeTypes(null))
    }
}
