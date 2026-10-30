"""Slice 7a: "Use previous lists" (desktop parity) — manual rollback of the filter lists.

Shield swaps to the last-known-good set (an earlier download, else the bundled lists),
stores the choice so a restart keeps it, and swaps back on a second use. No new list,
host, permission or dependency. Shield sources are rebuilt with `npm run build`.
"""
from patch_support import apply

SHIELD = "tools/shield/src/"
APP = "app/src/main/java/com/voidhorizon/browser/"
TEST = "app/src/androidTest/java/com/voidhorizon/browser/"

apply([
    (SHIELD + "list-update.js", [
        ('''/** Oldest list version time among the updatable lists (for scheduling), or 0. */
''', '''/**
 * "Use previous lists" (owner-chosen rollback). `slots` are one channel's stored
 * { current, previous }; a current slot of { choice: "bundled" } records that the bundled
 * lists were chosen over a stored download, so a restart keeps that choice. `usable(record)`
 * says whether a stored record may be used. Returns { record (null = bundled), next slots }
 * or null when there is nothing to go back to. Using it twice returns to the start.
 */
export const BUNDLED_CHOICE = "bundled";
export const choseBundled = (slot) => slot?.choice === BUNDLED_CHOICE;

export function revertPlan(slots, usable) {
  const current = slots?.current;
  const previous = slots?.previous;
  if (choseBundled(current)) {
    return previous && usable(previous) ? { record: previous, next: { current: previous, previous: null } } : null;
  }
  if (!current || !usable(current)) return null;
  if (previous && usable(previous)) return { record: previous, next: { current: previous, previous: current } };
  return { record: null, next: { current: { choice: BUNDLED_CHOICE }, previous: current } };
}

/** Oldest list version time among the updatable lists (for scheduling), or 0. */
'''),
    ]),
    (SHIELD + "updates.js", [
        ('''import {
  canaryFailures, DEFAULT_TIMEOUT_MS, expiresMs, MAX_LIST_BYTES, oldestListTime,
  readBounded, RECORD_SCHEMA, recordProblem,
} from "./list-update.js";
''', '''import {
  canaryFailures, choseBundled, DEFAULT_TIMEOUT_MS, expiresMs, MAX_LIST_BYTES, oldestListTime,
  readBounded, RECORD_SCHEMA, recordProblem, revertPlan,
} from "./list-update.js";
'''),
        ('''function describe(info, { source, channel, record, fallback }) {
''', '''function describe(info, { source, channel, record, fallback, previous }) {
'''),
        ('''    source, channel, lists, fallback: fallback || null,
''', '''    source, channel, lists, fallback: fallback || null, previous: previous || null,
'''),
        ('''async function usable(record, info) {
''', '''/** What "Use previous lists" would switch to (cheap checks; revert() verifies fully). */
function previousChoice(info, slots) {
  const plan = revertPlan(slots, (record) => !recordProblem(record, info, ENGINE_VERSION));
  if (!plan) return null;
  const versions = new Map((plan.record?.lists || []).map((l) => [l.title, l.version]));
  return { source: plan.record ? "updated" : "bundled",
    lists: info.lists.map((l) => ({ title: l.title, version: versions.get(l.title) || l.version })) };
}

async function usable(record, info) {
'''),
        ('''  const slots = stored[KEYS[channel]] || {};
  let damaged = false;
''', '''  const slots = stored[KEYS[channel]] || {};
  // "Use previous lists" chose the bundled lists over a stored download: keep that choice.
  if (choseBundled(slots.current)) {
    const blocker = WebExtensionBlocker.deserialize(await loadAsset("engine.bin", "bytes"));
    return { blocker, state: describe(info, { source: "bundled", channel: "bundled", previous: previousChoice(info, slots) }) };
  }
  let damaged = false;
'''),
        ('''        fallback: damaged ? "previous" : null }) };
''', '''        fallback: damaged ? "previous" : null, previous: slot === "current" ? previousChoice(info, slots) : null }) };
'''),
        # `previous` is also described after the save, so it is declared outside that try block.
        ('''      try {
        const key = KEYS[channel];
        const slots = (await withTimeout(browser.storage.local.get(key), STORAGE_TIMEOUT_MS))[key] || {};
        // Last-known-good: the record being replaced, if it is still usable; else the older one.
        const previous = slots.current && !recordProblem(slots.current, this.info, ENGINE_VERSION) ? slots.current
          : (slots.previous || null);
''', '''      let previous = null;
      try {
        const key = KEYS[channel];
        const slots = (await withTimeout(browser.storage.local.get(key), STORAGE_TIMEOUT_MS))[key] || {};
        // Last-known-good: the record being replaced, if it is still usable; else the older one.
        // After "Use previous lists" chose the bundled lists, those were the last-known-good.
        previous = choseBundled(slots.current) ? null
          : slots.current && !recordProblem(slots.current, this.info, ENGINE_VERSION) ? slots.current
          : (slots.previous || null);
'''),
        ('''      const state = describe(this.info, { source: "updated", channel, record });
''', '''      const state = describe(this.info, { source: "updated", channel, record,
        previous: previousChoice(this.info, { current: record, previous }) });
'''),
        ('''  // ---- Debug-only test hooks: available only when engine-info lists fixture sources. ----
''', '''  /**
   * "Use previous lists": switch the active channel to its last-known-good set (an earlier
   * download, else the bundled lists) and store that choice, so a restart keeps it. Both
   * stored records get the full startup checks first. Pages are not reloaded. Never throws.
   */
  async revert() {
    if (this.busy) return { outcome: "failed", reason: "busy" };
    this.busy = true;
    try {
      let stored;
      try {
        stored = await withTimeout(browser.storage.local.get([KEYS.live, KEYS.fixture, KEYS.channel]), STORAGE_TIMEOUT_MS);
      } catch {
        return { outcome: "failed", reason: "storage" };
      }
      const channel = stored[KEYS.channel] === "fixture" && fixtureAllowed(this.info) ? "fixture" : "live";
      const slots = stored[KEYS[channel]] || {};
      const checked = new Map();
      for (const record of [slots.current, slots.previous]) {
        if (record && !choseBundled(record)) checked.set(record, await usable(record, this.info));
      }
      const plan = revertPlan(slots, (record) => !!checked.get(record)?.blocker);
      if (!plan) return { outcome: "failed", reason: "no-previous" };
      const blocker = plan.record ? checked.get(plan.record).blocker
        : WebExtensionBlocker.deserialize(await this.loadAsset("engine.bin", "bytes"));
      try {
        await withTimeout(browser.storage.local.set({ [KEYS[channel]]: plan.next }), STORAGE_TIMEOUT_MS * 4);
      } catch {
        return { outcome: "failed", reason: "save" };
      }
      const previous = previousChoice(this.info, plan.next);
      const state = plan.record ? describe(this.info, { source: "updated", channel, record: plan.record, previous })
        : describe(this.info, { source: "bundled", channel: "bundled", previous });
      await this.activate(blocker, state);
      return { outcome: "reverted" };
    } catch {
      return { outcome: "failed", reason: "internal" };
    } finally {
      this.busy = false;
    }
  }

  // ---- Debug-only test hooks: available only when engine-info lists fixture sources. ----
'''),
    ]),
    (SHIELD + "background.js", [
        ('''      } else if (command?.command === 'UPDATE_TEST' && Number.isInteger(command.request)) {
        runTestHook(command);
      }
''', '''      } else if (command?.command === 'UPDATE_TEST' && Number.isInteger(command.request)) {
        runTestHook(command);
      } else if (command?.command === 'REVERT' && Number.isInteger(command.request)) {
        runRevert(command);
      }
'''),
        ('''// Debug builds only (fixture sources in engine-info): reset, damage or reload stored updates.
''', '''// "Use previous lists" from the Shield panel; shares the updater's one-at-a-time guard.
async function runRevert(command) {
  if (!updater) return filtersReport("REVERT_RESULT", command.request, { outcome: "failed", reason: "starting" });
  filtersReport("REVERT_RESULT", command.request, await updater.revert());
}

// Debug builds only (fixture sources in engine-info): reset, damage or reload stored updates.
'''),
    ]),
    ("tools/shield/update.test.mjs", [
        ('''  canaryFailures, checkList, countProblem, expiresMs, MAX_LIST_BYTES, oldestListTime, parseHeader,
  readBounded, RECORD_SCHEMA, recordProblem, stripUntrusted, versionTime,
} from "./src/list-update.js";
''', '''  BUNDLED_CHOICE, canaryFailures, checkList, choseBundled, countProblem, expiresMs, MAX_LIST_BYTES,
  oldestListTime, parseHeader, readBounded, RECORD_SCHEMA, recordProblem, revertPlan, stripUntrusted, versionTime,
} from "./src/list-update.js";
'''),
        ('''test("oldest list time covers only the updatable lists", () => {
''', '''test("use previous lists: earlier download, else bundled; twice returns; the bundled choice is stored", () => {
  const ok = (record) => record?.ok === true;
  const a = { ok: true, id: "a" };
  const b = { ok: true, id: "b" };
  const bad = { ok: false };
  let plan = revertPlan({ current: b, previous: a }, ok);
  assert.equal(plan.record, a);
  assert.deepEqual(plan.next, { current: a, previous: b });
  plan = revertPlan(plan.next, ok);
  assert.equal(plan.record, b);
  assert.deepEqual(plan.next, { current: b, previous: a });
  // One download: the bundled lists, recorded so a restart keeps them; then back again.
  plan = revertPlan({ current: b, previous: null }, ok);
  assert.equal(plan.record, null);
  assert.ok(choseBundled(plan.next.current));
  assert.equal(plan.next.current.choice, BUNDLED_CHOICE);
  assert.equal(plan.next.previous, b);
  plan = revertPlan(plan.next, ok);
  assert.equal(plan.record, b);
  assert.deepEqual(plan.next, { current: b, previous: null });
  // An unusable earlier download falls back to the bundled lists.
  assert.equal(revertPlan({ current: b, previous: bad }, ok).record, null);
  // Nothing to go back to: unusable or missing active download, or nothing stored.
  assert.equal(revertPlan({ current: bad, previous: a }, ok), null);
  assert.equal(revertPlan({ current: { choice: BUNDLED_CHOICE }, previous: bad }, ok), null);
  assert.equal(revertPlan({}, ok), null);
  assert.equal(revertPlan(undefined, ok), null);
});

test("oldest list time covers only the updatable lists", () => {
'''),
    ]),
    (APP + "shield/FilterUpdates.kt", [
        ('''import org.json.JSONObject
''', '''import org.json.JSONArray
import org.json.JSONObject
'''),
        ('''data class FilterList(val title: String, val version: String)
''', '''data class FilterList(val title: String, val version: String)

/** What "Use previous lists" switches to: an earlier download ("updated") or the bundled lists. */
data class PreviousLists(val source: String, val lists: List<FilterList>)
'''),
        ('''    /** Set when a saved update was damaged: "previous" or "bundled" is in use instead. */
    val fallback: String?,
) {
''', '''    /** Set when a saved update was damaged: "previous" or "bundled" is in use instead. */
    val fallback: String?,
    /** What "Use previous lists" switches to, or null when there is nothing to go back to. */
    val previous: PreviousLists? = null,
) {
'''),
        ('''            val array = json.optJSONArray("lists") ?: return null
            if (source !in SOURCES || channel !in CHANNELS || array.length() !in 1..8) return null
            val lists = (0 until array.length()).map {
                val item = array.optJSONObject(it) ?: return null
                val title = item.optString("title")
                val version = item.optString("version")
                if (title.isEmpty() || title.length > 100 || version.isEmpty() || version.length > 64) return null
                FilterList(title, version)
            }
''', '''            if (source !in SOURCES || channel !in CHANNELS) return null
            val lists = decodeLists(json.optJSONArray("lists")) ?: return null
'''),
        ('''            return FilterLists(source, channel, lists, appliedAt, listsTime, expiresMs, ruleCount, fallback)
        }
''', '''            // A malformed previous choice only hides "Use previous lists", never the lists in use.
            val previous = json.optJSONObject("previous")?.let { p ->
                val from = p.optString("source")
                decodeLists(p.optJSONArray("lists"))?.takeIf { from in SOURCES }?.let { PreviousLists(from, it) }
            }
            return FilterLists(source, channel, lists, appliedAt, listsTime, expiresMs, ruleCount, fallback, previous)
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
'''),
        ('''data class CheckResult(val outcome: CheckOutcome, val reason: String?, val at: Long)
''', '''data class CheckResult(val outcome: CheckOutcome, val reason: String?, val at: Long)

/** The result of "Use previous lists"; shown in the panel, never saved or scheduled. */
data class RevertResult(val ok: Boolean, val reason: String?, val at: Long)
'''),
        ('''    var automatic: Boolean by mutableStateOf(prefs.getBoolean(KEY_AUTOMATIC, true))
        private set
''', '''    var automatic: Boolean by mutableStateOf(prefs.getBoolean(KEY_AUTOMATIC, true))
        private set
    var reverting: Boolean by mutableStateOf(false)
        private set
    var revertResult: RevertResult? by mutableStateOf(null)
        private set
    private var pendingRevert: Int? = null
'''),
        ('''        if (!automatic || automaticSuspended || checking) return
''', '''        if (!automatic || automaticSuspended || checking || reverting) return
'''),
        ('''    /** Debug test server only (Shield refuses this channel in release builds). */
''', '''    /**
     * The panel's "Use previous lists": Shield switches to the last-known-good lists (an
     * earlier download, else the bundled ones) without reloading pages, and keeps that
     * choice across restarts until the next update or another switch.
     */
    fun usePrevious(): Boolean {
        if (checking || reverting || lists?.previous == null) return false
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

    /** Debug test server only (Shield refuses this channel in release builds). */
'''),
        ('''        if (checking) return null
        val request = ++nextRequest
''', '''        if (checking || reverting) return null
        val request = ++nextRequest
'''),
        ('''    /** Handles UPDATE_RESULT / UPDATE_TEST_RESULT from Shield's control port. */
''', '''    /** Handles UPDATE_RESULT / REVERT_RESULT / UPDATE_TEST_RESULT from Shield's control port. */
'''),
        ('''            "UPDATE_TEST_RESULT" -> {
                FilterLists.decode''', '''            "REVERT_RESULT" -> {
                if (pendingRevert != request) return
                pendingRevert = null
                reverting = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val ok = json.optString("outcome") == "reverted"
                val reason = json.optString("reason").takeIf { !ok && REASON.matches(it) }
                revertResult = RevertResult(ok, reason ?: if (ok) null else "internal", clock())
            }
            "UPDATE_TEST_RESULT" -> {
                FilterLists.decode'''),
    ]),
    (APP + "engine/BrowserEngine.kt", [
        ('''                "UPDATE_RESULT", "UPDATE_TEST_RESULT" -> {
''', '''                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT" -> {
'''),
        ('''                        Log.i(TAG, "List update outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    }
''', '''                        Log.i(TAG, "List update outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    } else if (json.optString("event") == "REVERT_RESULT") {
                        Log.i(TAG, "List revert outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    }
'''),
    ]),
    (APP + "ui/FilterListUpdates.kt", [
        ('''            Text(stringResource(if (updates.checking) R.string.shield_lists_checking else R.string.shield_lists_check))
        }
''', '''            Text(stringResource(if (updates.checking) R.string.shield_lists_checking else R.string.shield_lists_check))
        }
        updates.lists?.let { lists ->
            lists.previous?.let { previous ->
                // Name only the lists that would change (the uBO subset ships with the app).
                val changed = previous.lists.filter { p -> lists.lists.none { it.title == p.title && it.version == p.version } }
                val names = changed.ifEmpty { previous.lists }.joinToString(" · ") { "${it.title} ${it.version}" }
                TextButton(onClick = { updates.usePrevious() }, enabled = enabled && !updates.checking && !updates.reverting,
                    modifier = Modifier.testTag("shield_lists_previous")) {
                    Text(stringResource(if (updates.reverting) R.string.shield_lists_previous_running else R.string.shield_lists_previous))
                }
                Text(stringResource(R.string.shield_lists_previous_note, names, stringResource(
                    if (previous.source == "bundled") R.string.shield_lists_previous_bundled else R.string.shield_lists_previous_downloaded)),
                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("shield_lists_previous_note"))
            }
        }
        updates.revertResult?.let { result ->
            Text(if (result.ok) stringResource(R.string.shield_lists_previous_done, time(result.at))
                else stringResource(R.string.shield_lists_previous_failed, reasonText(result.reason)),
                modifier = Modifier.testTag("shield_lists_previous_result"))
        }
'''),
        ('''        r == "unavailable" || r == "starting" -> stringResource(R.string.shield_reason_unavailable)
''', '''        r == "unavailable" || r == "starting" -> stringResource(R.string.shield_reason_unavailable)
        r == "no-previous" -> stringResource(R.string.shield_reason_no_previous)
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="shield_lists_automatic">Automatic updates</string>
''', '''    <string name="shield_lists_automatic">Automatic updates</string>
    <string name="shield_lists_previous">Use previous lists</string>
    <string name="shield_lists_previous_running">Restoring the previous lists…</string>
    <string name="shield_lists_previous_note">Previous: %1$s (%2$s). Switches now without reloading open pages and is kept after a restart. The next update check can install newer lists again.</string>
    <string name="shield_lists_previous_bundled">bundled with this app</string>
    <string name="shield_lists_previous_downloaded">downloaded earlier</string>
    <string name="shield_lists_previous_done">Previous lists restored %1$s.</string>
    <string name="shield_lists_previous_failed">Could not restore the previous lists: %1$s. The current lists stay active.</string>
'''),
        ('''    <string name="shield_reason_internal">an internal error occurred</string>
''', '''    <string name="shield_reason_internal">an internal error occurred</string>
    <string name="shield_reason_no_previous">no usable previous lists are stored</string>
'''),
    ]),
    (TEST + "FilterUpdateTest.kt", [
        ('''    private fun easyList() = updates.lists!!.lists.first { it.title == "EasyList" }.version
''', '''    private fun easyList() = updates.lists!!.lists.first { it.title == "EasyList" }.version

    /** "Use previous lists" through FilterUpdater; true when Shield reports it switched. */
    private fun usePrevious(): Boolean {
        assertTrue("revert started", compose.runOnIdle { updates.usePrevious() })
        compose.waitUntil(60_000) { !updates.reverting }
        return updates.revertResult!!.ok
    }
'''),
        ('''        assertTrue("still playing 3 s later", app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
''', '''        assertTrue("still playing 3 s later", app.media().playing && MediaPlaybackService.running)
        // Slice 7a: "Use previous lists" swaps engines the same way; the tone keeps playing.
        assertTrue("use previous lists", usePrevious())
        assertTrue("playing right after Use previous lists", app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
'''),
        ('''    private fun geckoView(view: View): GeckoView? = when (view) {
''', '''    @Test
    fun usePreviousListsSwapsBetweenTwoDownloadsAndSurvivesRestart() {
        val a = "209901010009"
        val b = "209901010010"
        assertEquals(CheckOutcome.UPDATED, update("ok-$a").outcome)
        assertEquals("bundled", updates.lists!!.previous!!.source)
        assertEquals(CheckOutcome.UPDATED, update("ok-$b").outcome)
        assertEquals("updated", updates.lists!!.previous!!.source)
        assertEquals(a, updates.lists!!.previous!!.lists.first { it.title == "EasyList" }.version)
        assertTrue(usePrevious())
        assertEquals(a, easyList())
        assertTrue((app.engine().shield as ShieldStatus.Active).lists.contains("EasyList · $a"))
        assertEquals(ok(v = "loaded", prev = "blocked"), markers("fu7prev", b, prev = a, ev = 'a', ep = 'b'))
        // The startup path keeps the choice, then a second use returns to the newer lists.
        assertTrue(hook("reload"))
        assertEquals(a, easyList())
        assertNull(updates.lists!!.fallback)
        assertTrue(usePrevious())
        assertEquals(b, easyList())
        assertEquals(ok(v = "blocked", prev = "loaded"), markers("fu7back", b, prev = a, ev = 'b', ep = 'a'))
    }

    @Test
    fun usePreviousAfterOneDownloadKeepsTheBundledListsUntilTheNextUpdate() {
        val v = "209901010011"
        assertEquals(CheckOutcome.UPDATED, update("ok-$v").outcome)
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_lists_previous_note").performScrollTo()
            .assertTextContains("bundled with this app", substring = true)
        compose.onNodeWithTag("shield_lists_previous").performScrollTo().performClick()
        compose.waitUntil(60_000) { !updates.reverting }
        compose.onNodeWithTag("shield_lists_previous_result").performScrollTo()
            .assertTextContains("Previous lists restored", substring = true)
        compose.onNodeWithTag("shield_lists_source").performScrollTo().assertTextContains("Bundled", substring = true)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        assertEquals("bundled", updates.lists!!.source)
        assertNull(updates.lists!!.fallback)
        assertEquals("updated", updates.lists!!.previous!!.source)
        assertEquals(ok(v = "loaded"), markers("fu7bundled", v, ev = 'a'))
        assertTrue(hook("reload"))
        assertEquals("bundled", updates.lists!!.source)
        assertEquals(ok(v = "loaded"), markers("fu7bundledreload", v, ev = 'a'))
        // A new download replaces the choice; its own previous is the bundled set.
        val w = "209901010012"
        assertEquals(CheckOutcome.UPDATED, update("ok-$w").outcome)
        assertEquals(w, easyList())
        assertEquals("bundled", updates.lists!!.previous!!.source)
        assertEquals(ok(v = "blocked"), markers("fu7next", w, ev = 'b'))
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
'''),
    ]),
])
