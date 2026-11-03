"""BUG-104: a list check made before the app was updated no longer defers the next automatic check."""
from patch_support import apply

UPDATES = "app/src/main/java/com/voidhorizon/browser/shield/FilterUpdates.kt"
TESTS = "app/src/test/java/com/voidhorizon/browser/shield/FilterUpdateRulesTest.kt"

apply([
    (UPDATES, [
        (
            """     * version time) is at least one update period old, and any failure backoff has passed.
     * Stored times in the future (clock moved back) count as unknown.
     */
    fun due(now: Long, lists: FilterLists, lastSuccess: Long, lastAttempt: Long, failures: Int): Boolean {
        val success = if (lastSuccess > now) 0 else lastSuccess
""",
            """     * version time) is at least one update period old, and any failure backoff has passed.
     * Stored times in the future (clock moved back) count as unknown.
     *
     * An app update can make the stored download unusable (BUG-104: a changed composition falls
     * back to the bundled lists), so a check completed before [appUpdatedAt] says nothing about
     * the lists now active and does not defer the next one.
     */
    fun due(now: Long, lists: FilterLists, lastSuccess: Long, lastAttempt: Long, failures: Int, appUpdatedAt: Long = 0): Boolean {
        val success = if (lastSuccess > now || (appUpdatedAt <= now && lastSuccess < appUpdatedAt)) 0 else lastSuccess
""",
        ),
        (
            """    private val prefs = context.getSharedPreferences("shield-updates-v1", Context.MODE_PRIVATE)
    private val main = Handler(Looper.getMainLooper())
""",
            """    private val prefs = context.getSharedPreferences("shield-updates-v1", Context.MODE_PRIVATE)
    private val appUpdatedAt: Long = runCatching {
        context.packageManager.getPackageInfo(context.packageName, 0).lastUpdateTime
    }.getOrDefault(0L)
    private val main = Handler(Looper.getMainLooper())
""",
        ),
        (
            """            prefs.getLong(KEY_ATTEMPT, 0), prefs.getInt(KEY_FAILURES, 0))
        if (due) start(LIVE, null, null)
""",
            """            prefs.getLong(KEY_ATTEMPT, 0), prefs.getInt(KEY_FAILURES, 0), appUpdatedAt)
        if (due) start(LIVE, null, null)
""",
        ),
    ]),
    (TESTS, [
        (
            """    @Test
    fun failuresBackOffFifteenMinutesToADay() {
""",
            """    @Test
    fun aCheckFromBeforeAnAppUpdateDoesNotDeferOldLists() {
        // BUG-104: the update made the stored download unusable, so the old bundled lists are active.
        val old = lists(now - 10 * DAY)
        assertTrue(FilterUpdateRules.due(now, old, lastSuccess = now - DAY, lastAttempt = now - DAY, failures = 0,
            appUpdatedAt = now - HOUR))
    }

    @Test
    fun aCheckFromAfterAnAppUpdateStillDefers() {
        val old = lists(now - 10 * DAY)
        assertFalse(FilterUpdateRules.due(now, old, lastSuccess = now - MINUTE, lastAttempt = now - MINUTE, failures = 0,
            appUpdatedAt = now - HOUR))
    }

    @Test
    fun anAppUpdateDoesNotCheckWhileTheActiveListsAreFresh() {
        assertFalse(FilterUpdateRules.due(now, lists(now - DAY), lastSuccess = now - 2 * DAY, lastAttempt = now - 2 * DAY,
            failures = 0, appUpdatedAt = now - HOUR))
    }

    @Test
    fun anAppUpdateKeepsTheFailureBackoff() {
        val old = lists(now - 10 * DAY)
        assertFalse(FilterUpdateRules.due(now, old, lastSuccess = now - DAY, lastAttempt = now - MINUTE, failures = 1,
            appUpdatedAt = now - HOUR))
    }

    @Test
    fun anAppUpdateTimeInTheFutureIsIgnored() {
        val old = lists(now - 10 * DAY)
        assertFalse(FilterUpdateRules.due(now, old, lastSuccess = now - DAY, lastAttempt = now - DAY, failures = 0,
            appUpdatedAt = now + DAY))
    }

    @Test
    fun failuresBackOffFifteenMinutesToADay() {
""",
        ),
    ]),
])
