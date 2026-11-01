package com.voidhorizon.browser.browser

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PdfDocumentStateTest {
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

    @Test fun navigationRejectsAnOldViewerAnswer() {
        val state = PdfDocumentState()
        val old = state.token()
        state.reset()
        state.accept(old, true)
        assertFalse(state.showing)
        state.accept(state.token(), true)
        assertTrue(state.showing)
    }

    @Test fun replacementClearsRecognitionAndRejectsLateAnswers() {
        val state = PdfDocumentState()
        val token = state.token()
        state.accept(token, true)
        state.reset()
        state.accept(token, true)
        assertFalse(state.showing)
    }

    @Test fun falseResultsDoNotInventOrEraseAPdf() {
        val state = PdfDocumentState()
        state.accept(state.token(), false)
        assertFalse(state.showing)
        state.accept(state.token(), true)
        state.accept(state.token(), false)
        assertTrue(state.showing)
    }
}
