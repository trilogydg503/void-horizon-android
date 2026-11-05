package com.voidhorizon.browser.download

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test

class SaveAsGateTest {
    private val gate = SaveAsGate<String> { 1_000L }

    @Test
    fun bug107TimeLeftTellsATimerThatLandedEarlyToWait() {
        assertNull(gate.remainingMs(now = 0))
        gate.start("a", now = 0)
        assertEquals(1L, gate.remainingMs(now = 999))
        assertNull(gate.expire(now = 999))
        assertEquals("a", gate.expire(now = 1_000))
        assertNull(gate.remainingMs(now = 1_000))
    }

    @Test
    fun oneChoiceAtATimeAndThePickerOpensOnce() {
        assertTrue(gate.start("a", now = 0))
        assertFalse(gate.start("b", now = 10))
        assertEquals("a", gate.current)
        assertTrue(gate.launch())
        assertFalse(gate.launch())
    }

    @Test
    fun anAnswerBelongsToTheLaunchedChoiceOnly() {
        gate.start("a", now = 0)
        assertNull("not launched yet: the answer belongs to nobody", gate.answer(now = 5))
        assertEquals("a", gate.current)
        gate.launch()
        assertEquals("a", gate.answer(now = 5))
        assertNull(gate.current)
        assertNull("a second answer is an orphan", gate.answer(now = 6))
    }

    @Test
    fun theChoiceExpiresAtItsDeadlineAndALateAnswerIsAnOrphan() {
        gate.start("a", now = 100)
        gate.launch()
        assertNull(gate.expire(now = 1_099))
        assertEquals("a", gate.expire(now = 1_100))
        assertNull(gate.current)
        assertNull(gate.answer(now = 1_200))
    }

    @Test
    fun anAnswerAfterTheDeadlineIsAnOrphanEvenBeforeTheTimerRan() {
        gate.start("a", now = 0)
        gate.launch()
        assertNull(gate.answer(now = 1_000))
        assertNull(gate.current)
    }

    @Test
    fun dropEndsOnlyAMatchingChoice() {
        gate.start("private", now = 0)
        assertNull(gate.drop { it == "normal" })
        assertSame("private", gate.drop { it == "private" })
        assertNull(gate.current)
        assertTrue(gate.start("next", now = 1))
    }

    @Test
    fun theLimitIsReadWhenAChoiceStarts() {
        var limit = 50L
        val g = SaveAsGate<String> { limit }
        g.start("a", now = 0)
        limit = 5_000L
        assertEquals("a", g.expire(now = 50))
    }

    @Test
    fun pickerTypeAndSavedName() {
        assertEquals("application/octet-stream", SaveAsRules.pickerMime(null))
        assertEquals("text/plain", SaveAsRules.pickerMime("text/plain"))
        assertEquals("notes.txt", SaveAsRules.savedName("notes.txt", "report.txt"))
        assertEquals("report.txt", SaveAsRules.savedName(null, "report.txt"))
        assertEquals("report.txt", SaveAsRules.savedName("  ", "report.txt"))
        assertEquals("evil.txt", SaveAsRules.savedName("a/../evil.txt‮", "report.txt"))
        assertEquals(5 * 60_000L, SaveAsRules.PICKER_LIMIT_MS)
    }
}
