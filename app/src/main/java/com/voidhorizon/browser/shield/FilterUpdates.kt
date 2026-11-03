package com.voidhorizon.browser.shield

import android.content.Context
import android.os.Handler
import android.os.Looper
import androidx.annotation.VisibleForTesting
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.edit
import org.json.JSONArray
import org.json.JSONObject

/** One filter list as Horizon Shield reports it. */
data class FilterList(val title: String, val version: String)

/** What "Use previous lists" switches to: an earlier download ("updated") or the bundled lists. */
data class PreviousLists(val source: String, val lists: List<FilterList>)

/** The filter lists Horizon Shield is using now, as reported by the extension. */
data class FilterLists(
    /** "bundled" (shipped with the app) or "updated" (downloaded and validated in the app). */
    val source: String,
    /** "live" (easylist.to), "fixture" (debug test server) or "bundled". */
    val channel: String,
    val lists: List<FilterList>,
    val appliedAt: Long,
    /** Version time of the oldest updatable list (EasyList/EasyPrivacy), epoch ms. */
    val listsTime: Long,
    /** Update period from the lists' Expires header, already clamped by Shield. */
    val expiresMs: Long,
    val ruleCount: Int,
    /** Set when a saved update was damaged: "previous" or "bundled" is in use instead. */
    val fallback: String?,
    /** What "Use previous lists" switches to, or null when there is nothing to go back to. */
    val previous: PreviousLists? = null,
    /** "balanced" or "strict" (adds Fanboy's Annoyance List); one level for every tab. */
    val mode: String = BALANCED,
    /** Whether this build ships the Strict engine. */
    val strictAvailable: Boolean = false,
    /** The saved Strict choice could not start, so Balanced is in use. */
    val modeFallback: Boolean = false,
    val selection: ListSelection = ListSelection(),
    /** YouTube Y2: Shield registers the YouTube video-ad page scripts (on unless turned off). */
    val youtubeAds: Boolean = true,
) {
    val strict: Boolean get() = mode == STRICT

    companion object {
        const val BALANCED = "balanced"
        const val STRICT = "strict"
        private val MODES = setOf(BALANCED, STRICT)
        private val SOURCES = setOf("bundled", "updated")
        private val CHANNELS = setOf("live", "fixture", "bundled")
        private val FALLBACKS = setOf("previous", "bundled")

        /** Validates the extension's report; anything unexpected is ignored rather than shown. */
        fun decode(json: JSONObject?): FilterLists? {
            json ?: return null
            val source = json.optString("source")
            val channel = json.optString("channel")
            if (source !in SOURCES || channel !in CHANNELS) return null
            val lists = decodeLists(json.optJSONArray("lists")) ?: return null
            val fallback = if (json.isNull("fallback")) null else json.optString("fallback")
            if (fallback != null && fallback !in FALLBACKS) return null
            val appliedAt = json.optLong("appliedAt", -1)
            val listsTime = json.optLong("listsTime", -1)
            val expiresMs = json.optLong("expiresMs", -1)
            val ruleCount = json.optInt("ruleCount", -1)
            if (appliedAt < 0 || listsTime < 0 || expiresMs <= 0 || ruleCount < 0) return null
            // A malformed previous choice only hides "Use previous lists", never the lists in use.
            val previous = json.optJSONObject("previous")?.let { p ->
                val from = p.optString("source")
                decodeLists(p.optJSONArray("lists"))?.takeIf { from in SOURCES }?.let { PreviousLists(from, it) }
            }
            val mode = json.optString("mode", BALANCED).ifEmpty { BALANCED }
            if (mode !in MODES) return null
            return FilterLists(source, channel, lists, appliedAt, listsTime, expiresMs, ruleCount, fallback, previous,
                mode = mode, strictAvailable = json.optBoolean("strictAvailable"),
                modeFallback = json.optString("modeFallback") == "strict-unavailable",
                selection = if (json.has("selection")) ListSelection.decode(json.optJSONObject("selection")) ?: return null else ListSelection(),
                youtubeAds = when (val ads = json.opt("youtubeAds")) { null -> true; is Boolean -> ads; else -> return null })
        }

        private fun decodeLists(array: JSONArray?): List<FilterList>? {
            if (array == null || array.length() !in 1..8) return null
            return (0 until array.length()).map {
                val item = array.optJSONObject(it) ?: return null
                val title = item.optString("title")
                val version = item.optString("version")
                if (title.isEmpty() || title.length > 100 || version.isEmpty() || version.length > 64) return null
                FilterList(title, version)
            }
        }
    }
}

enum class CheckOutcome { UPDATED, CURRENT, FAILED }

data class CheckResult(val outcome: CheckOutcome, val reason: String?, val at: Long)

/** The result of "Use previous lists"; shown in the panel, never saved or scheduled. */
data class RevertResult(val ok: Boolean, val reason: String?, val at: Long)

/** The result of a Balanced/Strict change; shown in the panel, saved only through the app's choice. */
data class LevelResult(val ok: Boolean, val reason: String?, val at: Long)

/** When automatic checks run. Pure, so it is unit-tested without a device. */
object FilterUpdateRules {
    const val MINUTE = 60_000L
    const val HOUR = 60 * MINUTE
    const val DAY = 24 * HOUR

    /** The lists' own update period, 1..7 days (4 days for EasyList today). */
    fun interval(expiresMs: Long): Long = if (expiresMs <= 0) 4 * DAY else expiresMs.coerceIn(DAY, 7 * DAY)

    /** Wait after consecutive failed automatic checks: 15 min, 1 h, 6 h, then daily. */
    fun backoff(failures: Int): Long = when {
        failures <= 0 -> 0
        failures == 1 -> 15 * MINUTE
        failures == 2 -> HOUR
        failures == 3 -> 6 * HOUR
        else -> DAY
    }

    /**
     * An automatic check is due when the newer of (last completed check, the lists' own
     * version time) is at least one update period old, and any failure backoff has passed.
     * Stored times in the future (clock moved back) count as unknown.
     *
     * An app update can make the stored download unusable (BUG-104: a changed composition falls
     * back to the bundled lists), so a check completed before [appUpdatedAt] says nothing about
     * the lists now active and does not defer the next one.
     */
    fun due(now: Long, lists: FilterLists, lastSuccess: Long, lastAttempt: Long, failures: Int, appUpdatedAt: Long = 0): Boolean {
        val success = if (lastSuccess > now || (appUpdatedAt <= now && lastSuccess < appUpdatedAt)) 0 else lastSuccess
        val attempt = if (lastAttempt > now) 0 else lastAttempt
        if (now - maxOf(success, lists.listsTime) < interval(lists.expiresMs)) return false
        return attempt == 0L || now - attempt >= backoff(failures)
    }

    /**
     * The app update [due] should take into account. "Use previous lists" chosen since that update
     * made the older lists the owner's own choice, so the normal schedule applies to them.
     */
    fun appUpdateToApply(appUpdatedAt: Long, lastPreviousChoice: Long): Long =
        if (lastPreviousChoice >= appUpdatedAt) 0 else appUpdatedAt
}

/**
 * Asks Horizon Shield to check for newer EasyList/EasyPrivacy (owner-approved 2026-10-14:
 * easylist.to, automatic while the app is open, plus Check now). Shield downloads,
 * validates and activates; this class decides when, keeps the setting and shows results.
 * Only one check at a time; a check never pauses browsing or media.
 */
class FilterUpdater(
    context: Context,
    private val send: (JSONObject) -> Boolean,
    private val clock: () -> Long = System::currentTimeMillis,
    /** Saves the level once Shield applied it (ShieldController's preferences, sent in INIT). */
    private val saveConfiguration: (Boolean, ListSelection) -> Unit = { _, _ -> },
    /** Saves "Remove YouTube video ads" once Shield applied it (sent in INIT). */
    private val saveYouTubeAds: (Boolean) -> Unit = {},
) {
    private val prefs = context.getSharedPreferences("shield-updates-v1", Context.MODE_PRIVATE)
    private val appUpdatedAt: Long = runCatching {
        context.packageManager.getPackageInfo(context.packageName, 0).lastUpdateTime
    }.getOrDefault(0L)
    private val main = Handler(Looper.getMainLooper())
    private var nextRequest = 0
    private var pending: Pending? = null
    private val testWaiters = mutableMapOf<Int, (Boolean) -> Unit>()

    private data class Pending(val request: Int, val channel: String)

    var lists: FilterLists? by mutableStateOf(null)
        private set
    var checking: Boolean by mutableStateOf(false)
        private set
    var lastResult: CheckResult? by mutableStateOf(storedResult())
        private set
    var automatic: Boolean by mutableStateOf(prefs.getBoolean(KEY_AUTOMATIC, true))
        private set
    var reverting: Boolean by mutableStateOf(false)
        private set
    var revertResult: RevertResult? by mutableStateOf(null)
        private set
    private var pendingRevert: Int? = null
    var switchingLevel: Boolean by mutableStateOf(false)
        private set
    var levelResult: LevelResult? by mutableStateOf(null)
        private set
    private var pendingLevel: Pair<Int, Boolean>? = null
    var switchingYouTubeAds: Boolean by mutableStateOf(false)
        private set
    var youtubeAdsResult: LevelResult? by mutableStateOf(null)
        private set
    private var pendingYouTubeAds: Int? = null

    /** One Shield list operation at a time: a check, Use previous lists, a level or YouTube change. */
    val busy: Boolean get() = checking || reverting || switchingLevel || switchingYouTubeAds

    fun changeAutomatic(on: Boolean) {
        automatic = on
        prefs.edit { putBoolean(KEY_AUTOMATIC, on) }
        if (on) maybeAutoCheck()
    }

    /** Shield is ready: remember what it uses, then check if an automatic update is due. */
    fun onReady(filters: JSONObject?) {
        FilterLists.decode(filters)?.let { lists = it }
        maybeAutoCheck()
    }

    /** Called when Shield becomes ready and whenever the app comes to the foreground. */
    fun maybeAutoCheck() {
        if (!automatic || automaticSuspended || busy) return
        val current = lists ?: return
        val due = FilterUpdateRules.due(clock(), current, prefs.getLong(KEY_SUCCESS, 0),
            prefs.getLong(KEY_ATTEMPT, 0), prefs.getInt(KEY_FAILURES, 0),
            FilterUpdateRules.appUpdateToApply(appUpdatedAt, prefs.getLong(KEY_PREVIOUS_CHOICE, 0)))
        if (due) start(LIVE, null, null)
    }

    /** The panel's "Check for updates": ignores the schedule and backoff. */
    fun checkNow(): Boolean = start(channelForTesting ?: LIVE, scenarioForTesting, null) != null

    /**
     * The panel's "Use previous lists": Shield switches to the last-known-good lists (an
     * earlier download, else the bundled ones) without reloading pages, and keeps that
     * choice across restarts until the next update or another switch.
     */
    fun usePrevious(): Boolean {
        if (busy || lists?.previous == null) return false
        val request = ++nextRequest
        if (!send(JSONObject().put("command", "REVERT").put("request", request))) {
            revertResult = RevertResult(false, "unavailable", clock())
            return false
        }
        reverting = true
        pendingRevert = request
        main.postDelayed({
            if (pendingRevert == request) {
                pendingRevert = null
                reverting = false
                revertResult = RevertResult(false, "no-answer", clock())
            }
        }, ANSWER_TIMEOUT_MS)
        return true
    }

    /**
     * The panel's Balanced/Strict choice. Shield swaps engines without reloading pages; the
     * choice is saved only after Shield applied it, and travels in INIT on the next start.
     */
    fun setStrict(strict: Boolean): Boolean {
        val selection = lists?.selection ?: return false
        return changeLists(strict, selection)
    }

    fun setSelection(selection: ListSelection): Boolean = changeLists(lists?.strict == true && selection.fanboy, selection)

    private fun changeLists(strict: Boolean, selection: ListSelection): Boolean {
        val current = lists ?: return false
        if (busy || !selection.valid || (strict && !selection.fanboy) || (strict && !current.strictAvailable)) return false
        val request = ++nextRequest
        val command = JSONObject().put("command", "SHIELD_MODE").put("request", request)
            .put("mode", if (strict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", selection.json())
        if (!send(command)) {
            levelResult = LevelResult(false, "unavailable", clock())
            return false
        }
        switchingLevel = true
        pendingLevel = request to strict
        main.postDelayed({
            if (pendingLevel?.first == request) {
                pendingLevel = null
                switchingLevel = false
                levelResult = LevelResult(false, "no-answer", clock())
            }
        }, ANSWER_TIMEOUT_MS)
        return true
    }

    /**
     * YouTube Y2: the panel's "Remove YouTube video ads". Shield changes its page-script
     * registrations without reloading pages; the choice is saved only after Shield applied it.
     */
    fun setYouTubeAds(on: Boolean): Boolean {
        if (busy || lists == null) return false
        val request = ++nextRequest
        if (!send(JSONObject().put("command", "YOUTUBE_ADS").put("request", request).put("enabled", on))) {
            youtubeAdsResult = LevelResult(false, "unavailable", clock())
            return false
        }
        switchingYouTubeAds = true
        pendingYouTubeAds = request
        main.postDelayed({
            if (pendingYouTubeAds == request) {
                pendingYouTubeAds = null
                switchingYouTubeAds = false
                youtubeAdsResult = LevelResult(false, "no-answer", clock())
            }
        }, YOUTUBE_ADS_TIMEOUT_MS)
        return true
    }

    /** Debug test server only (Shield refuses this channel in release builds). */
    @VisibleForTesting
    fun checkFixture(scenario: String, timeoutMs: Int? = null): Int? = start(FIXTURE, scenario, timeoutMs)

    /** Debug-only Shield test hooks: "reset", "reload", or "corrupt" with slot current/previous. */
    @VisibleForTesting
    fun testHook(action: String, slot: String? = null, done: (Boolean) -> Unit) {
        val request = ++nextRequest
        val command = JSONObject().put("command", "UPDATE_TEST").put("request", request).put("action", action)
        slot?.let { command.put("slot", it) }
        testWaiters[request] = done
        if (!send(command)) testWaiters.remove(request)?.invoke(false)
    }

    private fun start(channel: String, scenario: String?, timeoutMs: Int?): Int? {
        if (busy) return null
        val request = ++nextRequest
        val command = JSONObject().put("command", "UPDATE").put("request", request).put("channel", channel)
        scenario?.let { command.put("scenario", it) }
        timeoutMs?.let { command.put("timeoutMs", it) }
        if (!send(command)) {
            record(channel, CheckOutcome.FAILED, "unavailable")
            return null
        }
        checking = true
        pending = Pending(request, channel)
        if (channel == LIVE) prefs.edit { putLong(KEY_ATTEMPT, clock()) }
        main.postDelayed({
            if (pending?.request == request) {
                pending = null
                checking = false
                record(channel, CheckOutcome.FAILED, "no-answer")
            }
        }, ANSWER_TIMEOUT_MS)
        return request
    }

    /** Handles UPDATE_RESULT / REVERT_RESULT / UPDATE_TEST_RESULT / *_RESULT from Shield's control port. */
    fun onEvent(json: JSONObject) {
        val request = json.optInt("request", -1)
        when (json.optString("event")) {
            "UPDATE_RESULT" -> {
                val current = pending ?: return
                if (current.request != request) return
                pending = null
                checking = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val outcome = when (json.optString("outcome")) {
                    "updated" -> CheckOutcome.UPDATED
                    "current" -> CheckOutcome.CURRENT
                    else -> CheckOutcome.FAILED
                }
                val reason = json.optString("reason").takeIf { outcome == CheckOutcome.FAILED && REASON.matches(it) }
                record(current.channel, outcome, reason ?: if (outcome == CheckOutcome.FAILED) "internal" else null)
            }
            "SHIELD_MODE_RESULT" -> {
                val (expected, _) = pendingLevel ?: return
                if (expected != request) return
                pendingLevel = null
                switchingLevel = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val ok = json.optString("outcome") == "applied"
                if (ok) lists?.let { saveConfiguration(it.strict, it.selection) }
                val reason = json.optString("reason").takeIf { !ok && REASON.matches(it) }
                levelResult = LevelResult(ok, reason ?: if (ok) null else "internal", clock())
            }
            "YOUTUBE_ADS_RESULT" -> {
                if (pendingYouTubeAds != request) return
                pendingYouTubeAds = null
                switchingYouTubeAds = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val ok = json.optString("outcome") == "applied"
                if (ok) lists?.let { saveYouTubeAds(it.youtubeAds) }
                val reason = json.optString("reason").takeIf { !ok && REASON.matches(it) }
                youtubeAdsResult = LevelResult(ok, reason ?: if (ok) null else "internal", clock())
            }
            "REVERT_RESULT" -> {
                if (pendingRevert != request) return
                pendingRevert = null
                reverting = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val ok = json.optString("outcome") == "reverted"
                if (ok) prefs.edit { putLong(KEY_PREVIOUS_CHOICE, clock()) }
                val reason = json.optString("reason").takeIf { !ok && REASON.matches(it) }
                revertResult = RevertResult(ok, reason ?: if (ok) null else "internal", clock())
            }
            "UPDATE_TEST_RESULT" -> {
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                testWaiters.remove(request)?.invoke(json.optBoolean("ok"))
            }
        }
    }

    private fun record(channel: String, outcome: CheckOutcome, reason: String?) {
        val result = CheckResult(outcome, reason, clock())
        lastResult = result
        // Test-server checks never change the owner's schedule or saved status.
        if (channel != LIVE) return
        val failures = prefs.getInt(KEY_FAILURES, 0)
        prefs.edit {
            putString(KEY_RESULT, outcome.name).putString(KEY_REASON, reason).putLong(KEY_RESULT_AT, result.at)
            if (outcome == CheckOutcome.FAILED) putInt(KEY_FAILURES, (failures + 1).coerceAtMost(100))
            else putLong(KEY_SUCCESS, result.at).putInt(KEY_FAILURES, 0)
        }
    }

    private fun storedResult(): CheckResult? {
        val outcome = prefs.getString(KEY_RESULT, null)?.let { name -> CheckOutcome.entries.firstOrNull { it.name == name } }
            ?: return null
        val reason = prefs.getString(KEY_REASON, null)?.takeIf { REASON.matches(it) }
        return CheckResult(outcome, reason, prefs.getLong(KEY_RESULT_AT, 0))
    }

    companion object {
        const val LIVE = "live"
        const val FIXTURE = "fixture"
        private const val KEY_AUTOMATIC = "automatic"
        private const val KEY_SUCCESS = "lastSuccess"
        private const val KEY_ATTEMPT = "lastAttempt"
        private const val KEY_FAILURES = "failures"
        private const val KEY_PREVIOUS_CHOICE = "lastPreviousChoice"
        private const val KEY_RESULT = "lastResult"
        private const val KEY_REASON = "lastReason"
        private const val KEY_RESULT_AT = "lastResultAt"
        /** Download (60 s) + parse in the worker (180 s) + margin. */
        private const val ANSWER_TIMEOUT_MS = 5 * 60_000L
        /** Registering page scripts takes well under a second; Shield answers busy at once. */
        private const val YOUTUBE_ADS_TIMEOUT_MS = 30_000L
        private val REASON = Regex("[a-z0-9-]{1,32}")

        /** Set by the instrumented-test run listener so automatic checks never race fixture tests. */
        @Volatile
        @VisibleForTesting
        var automaticSuspended = false

        /** Debug tests: route the panel button to the fixture channel/scenario. */
        @VisibleForTesting
        var channelForTesting: String? = null

        @VisibleForTesting
        var scenarioForTesting: String? = null
    }
}
