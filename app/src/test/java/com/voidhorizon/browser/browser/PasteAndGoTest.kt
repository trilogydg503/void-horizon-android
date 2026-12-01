package com.voidhorizon.browser.browser

import org.junit.Assert.assertEquals
import org.junit.Test

/** Paste and go: desktop/Chromium clean-up, the 4,096-character limit, and nothing for empty text. */
class PasteAndGoTest {

    private fun go(text: String) = PasteAndGo.Outcome.Go(text)

    @Test
    fun wrappedLinksJoinUpAndSpacesCollapse() {
        assertEquals(go("https://example.com/a/very/long/path?x=1"),
            PasteAndGo.prepare("  https://example.com/a/very/\n    long/path?x=1 \n"))
        assertEquals(go("https://example.com/ab"), PasteAndGo.prepare("https://example.com/a\r\nb"))
        assertEquals(go("https://example.com/ab"), PasteAndGo.prepare("https://example.com/a b"))
        assertEquals(go("two words"), PasteAndGo.prepare("two \t  words"))
        assertEquals(go("two words"), PasteAndGo.prepare(" two  words "))
        // As in Chromium, a line break between words joins them; the result is then searched or opened.
        assertEquals(go("helloworld"), PasteAndGo.prepare("hello\nworld"))
        assertEquals(go("a b"), PasteAndGo.prepare("a　 b﻿"))
    }

    @Test
    fun emptyOrWhitespaceDoesNothing() {
        assertEquals(PasteAndGo.Outcome.Nothing, PasteAndGo.prepare(null))
        assertEquals(PasteAndGo.Outcome.Nothing, PasteAndGo.prepare(""))
        assertEquals(PasteAndGo.Outcome.Nothing, PasteAndGo.prepare(" \n\t \r\n "))
    }

    @Test
    fun textOverTheLimitIsRefusedAfterCleaning() {
        val exact = "a".repeat(PasteAndGo.LIMIT)
        assertEquals(go(exact), PasteAndGo.prepare(exact))
        assertEquals(go(exact), PasteAndGo.prepare("  $exact\n"))
        assertEquals(PasteAndGo.Outcome.TooLong, PasteAndGo.prepare(exact + "b"))
    }

    @Test
    fun cleanedTextStillGoesThroughTheAddressRules() {
        // Paste and go adds no shortcut around AddressInput: separate networks stay refused, words search.
        val onion = (PasteAndGo.prepare("http://abc\n.onion/") as PasteAndGo.Outcome.Go).text
        assertEquals(AddressResult.SeparateNetwork(AddressResult.Network.TOR), AddressInput.resolve(onion))
        val link = (PasteAndGo.prepare("example.com/\npath") as PasteAndGo.Outcome.Go).text
        assertEquals(AddressResult.Navigate("https://example.com/path"), AddressInput.resolve(link))
    }
}
