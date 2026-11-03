"""BUG-104 follow-up: "Use previous lists" chosen after an app update keeps the normal schedule."""
from patch_support import apply

UPDATES = "app/src/main/java/com/voidhorizon/browser/shield/FilterUpdates.kt"
TESTS = "app/src/test/java/com/voidhorizon/browser/shield/FilterUpdateRulesTest.kt"

apply([
    (UPDATES, [
        (
            """        return attempt == 0L || now - attempt >= backoff(failures)
    }
}
""",
            """        return attempt == 0L || now - attempt >= backoff(failures)
    }

    /**
     * The app update [due] should take into account. "Use previous lists" chosen since that update
     * made the older lists the owner's own choice, so the normal schedule applies to them.
     */
    fun appUpdateToApply(appUpdatedAt: Long, lastPreviousChoice: Long): Long =
        if (lastPreviousChoice >= appUpdatedAt) 0 else appUpdatedAt
}
""",
        ),
        (
            """            prefs.getLong(KEY_ATTEMPT, 0), prefs.getInt(KEY_FAILURES, 0), appUpdatedAt)
""",
            """            prefs.getLong(KEY_ATTEMPT, 0), prefs.getInt(KEY_FAILURES, 0),
            FilterUpdateRules.appUpdateToApply(appUpdatedAt, prefs.getLong(KEY_PREVIOUS_CHOICE, 0)))
""",
        ),
        (
            """                val ok = json.optString("outcome") == "reverted"
""",
            """                val ok = json.optString("outcome") == "reverted"
                if (ok) prefs.edit { putLong(KEY_PREVIOUS_CHOICE, clock()) }
""",
        ),
        (
            """        private const val KEY_FAILURES = "failures"
""",
            """        private const val KEY_FAILURES = "failures"
        private const val KEY_PREVIOUS_CHOICE = "lastPreviousChoice"
""",
        ),
    ]),
    (TESTS, [
        (
            """    @Test
    fun anAppUpdateTimeInTheFutureIsIgnored() {
""",
            """    @Test
    fun usePreviousAfterAnAppUpdateKeepsTheNormalSchedule() {
        val previous = lists(now - 10 * DAY)
        val updatedAt = now - HOUR
        val applied = FilterUpdateRules.appUpdateToApply(updatedAt, lastPreviousChoice = now - MINUTE)
        assertEquals(0L, applied)
        assertFalse(FilterUpdateRules.due(now, previous, lastSuccess = now - DAY, lastAttempt = now - DAY, failures = 0,
            appUpdatedAt = applied))
    }

    @Test
    fun usePreviousFromBeforeAnAppUpdateDoesNotHoldBackACheck() {
        val previous = lists(now - 10 * DAY)
        val updatedAt = now - HOUR
        val applied = FilterUpdateRules.appUpdateToApply(updatedAt, lastPreviousChoice = now - DAY)
        assertEquals(updatedAt, applied)
        assertTrue(FilterUpdateRules.due(now, previous, lastSuccess = now - DAY, lastAttempt = now - DAY, failures = 0,
            appUpdatedAt = applied))
    }

    @Test
    fun anAppUpdateTimeInTheFutureIsIgnored() {
""",
        ),
    ]),
])
