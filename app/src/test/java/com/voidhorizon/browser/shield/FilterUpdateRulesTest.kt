package com.voidhorizon.browser.shield

import com.voidhorizon.browser.shield.FilterUpdateRules.DAY
import com.voidhorizon.browser.shield.FilterUpdateRules.HOUR
import com.voidhorizon.browser.shield.FilterUpdateRules.MINUTE
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class FilterUpdateRulesTest {
    private val now = 1_800_000_000_000L
    private fun lists(listsTime: Long, expires: Long = 4 * DAY) = FilterLists(
        "bundled", "bundled", listOf(FilterList("EasyList", "202610121919")), 0, listsTime, expires, 1, null,
    )

    @Test
    fun intervalFollowsTheListsExpiryWithinOneToSevenDays() {
        assertEquals(4 * DAY, FilterUpdateRules.interval(4 * DAY))
        assertEquals(DAY, FilterUpdateRules.interval(HOUR))
        assertEquals(7 * DAY, FilterUpdateRules.interval(30 * DAY))
        assertEquals(4 * DAY, FilterUpdateRules.interval(0))
    }

    @Test
    fun freshListsAreNotDueAndOldListsAre() {
        assertFalse(FilterUpdateRules.due(now, lists(now - 3 * DAY), 0, 0, 0))
        assertTrue(FilterUpdateRules.due(now, lists(now - 4 * DAY), 0, 0, 0))
    }

    @Test
    fun aRecentUpToDateCheckDefersTheNextOne() {
        val old = lists(now - 10 * DAY)
        assertFalse(FilterUpdateRules.due(now, old, lastSuccess = now - DAY, lastAttempt = now - DAY, failures = 0))
        assertTrue(FilterUpdateRules.due(now, old, lastSuccess = now - 4 * DAY, lastAttempt = now - 4 * DAY, failures = 0))
    }

    @Test
    fun failuresBackOffFifteenMinutesToADay() {
        val old = lists(now - 10 * DAY)
        assertEquals(listOf(0L, 15 * MINUTE, HOUR, 6 * HOUR, DAY, DAY), (0..5).map { FilterUpdateRules.backoff(it) })
        assertFalse(FilterUpdateRules.due(now, old, 0, lastAttempt = now - 10 * MINUTE, failures = 1))
        assertTrue(FilterUpdateRules.due(now, old, 0, lastAttempt = now - 16 * MINUTE, failures = 1))
        assertFalse(FilterUpdateRules.due(now, old, 0, lastAttempt = now - 5 * HOUR, failures = 3))
        assertTrue(FilterUpdateRules.due(now, old, 0, lastAttempt = now - 25 * HOUR, failures = 9))
    }

    @Test
    fun timesInTheFutureAfterAClockChangeCountAsUnknown() {
        val old = lists(now - 10 * DAY)
        assertTrue(FilterUpdateRules.due(now, old, lastSuccess = now + 30 * DAY, lastAttempt = now + DAY, failures = 4))
    }

    @Test
    fun listsDatedInTheFutureAreNotDue() {
        assertFalse(FilterUpdateRules.due(now, lists(now + DAY), 0, 0, 0))
    }
}
