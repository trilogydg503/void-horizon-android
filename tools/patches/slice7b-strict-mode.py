"""Slice 7b (owner approval 2026-10-29): Horizon Shield Strict with Fanboy's Annoyance List.

Build: a second prebuilt engine (engine-strict.bin) described under `strict` in
engine-info.json, with its own update plan (EasyList, EasyPrivacy, Fanboy). Runtime: the
saved level arrives in INIT before READY; SHIELD_MODE swaps engines like an update (no
reload); Strict keeps its own stored updates, so Fanboy's list is downloaded only while
Strict is on. App: Protection level choice in the Shield panel, "· Strict" in the strip.
Tests: Node parity + Strict marker, StrictModeTest (new file), marker fixture + audit.
"""
from patch_support import apply

SHIELD = "tools/shield/"
APP = "app/src/main/java/com/voidhorizon/browser/"

apply([
    (SHIELD + "build.mjs", [
        ('''//   app/src/main/assets/shield/engine.bin        EasyList + EasyPrivacy (release + debug)
''', '''//   app/src/main/assets/shield/engine.bin        EasyList + EasyPrivacy (release + debug)
//   app/src/main/assets/shield/engine-strict.bin Strict: + Fanboy's Annoyance List (lists with mode "strict")
'''),
        ('''const FIXTURE_SOURCES = lists.map((l) => ({ title: l.title, url: `http://localhost:8714/lists/{scenario}/${l.file}` }));
writeEngine(mainDir, buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...lists, ubo.list], null, ubo, YOUTUBE_HOSTS));
writeEngine(
  debugDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...lists, ubo.list],
    debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], FIXTURE_SOURCES)
);
''', '''const fixtureSources = (set) => set.map((l) => ({ title: l.title, url: `http://localhost:8714/lists/{scenario}/${l.file}` }));
// Balanced: every list without a mode. Strict (owner approval 2026-10-29): those plus "strict" lists.
const balancedLists = lists.filter((l) => !l.mode);
const strictLists = lists.filter((l) => !l.mode || l.mode === "strict");
writeEngine(mainDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...balancedLists, ubo.list], null, ubo, YOUTUBE_HOSTS),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube", [...strictLists, ubo.list],
    null, ubo, YOUTUBE_HOSTS));
writeEngine(debugDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...balancedLists, ubo.list],
    debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], fixtureSources(balancedLists)),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube + debug fixture rules",
    [...strictLists, ubo.list], debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], fixtureSources(strictLists)));
'''),
        ('''function writeEngine(dir, { bytes, info }) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "engine.bin"), bytes);
  writeFileSync(join(dir, "engine-info.json"), JSON.stringify(info, null, 2) + "\\n");
  console.log(
    `${info.ruleset}: ${info.networkFilters} network + ${info.cosmeticFilters} cosmetic filters, ` +
      `${bytes.length} bytes -> ${dir.replace(repo, ".")}`
  );
}
''', '''/** Balanced in engine.bin; Strict in engine-strict.bin, described under `strict` in the same info. */
function writeEngine(dir, balanced, strict) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "engine.bin"), balanced.bytes);
  writeFileSync(join(dir, "engine-strict.bin"), strict.bytes);
  const info = { ...balanced.info, strict: { ...strict.info, mode: "strict", engineFile: "engine-strict.bin" } };
  writeFileSync(join(dir, "engine-info.json"), JSON.stringify(info, null, 2) + "\\n");
  for (const { bytes, info: i } of [balanced, strict]) {
    console.log(`${i.ruleset}: ${i.networkFilters} network + ${i.cosmeticFilters} cosmetic filters, ` +
      `${bytes.length} bytes -> ${dir.replace(repo, ".")}`);
  }
}
'''),
    ]),
    (SHIELD + "src/updates.js", [
        ('''const KEYS = { live: "updates.v1.live", fixture: "updates.v1.fixture", channel: "updates.v1.channel" };
''', '''const KEYS = { live: "updates.v1.live", fixture: "updates.v1.fixture", channel: "updates.v1.channel" };
// Strict keeps its own stored updates (they include Fanboy's Annoyance List).
const keyFor = (channel, info) => KEYS[channel] + (info.mode === "strict" ? ".strict" : "");
const engineFile = (info) => info.engineFile || "engine.bin";
'''),
        ('''    source, channel, lists, fallback: fallback || null, previous: previous || null,
''', '''    source, channel, mode: info.mode || "balanced", lists, fallback: fallback || null, previous: previous || null,
'''),
        ('''
    stored = await withTimeout(browser.storage.local.get([KEYS.live, KEYS.fixture, KEYS.channel]), STORAGE_TIMEOUT_MS);
''', '''
    stored = await withTimeout(browser.storage.local.get([keyFor("live", info), keyFor("fixture", info), KEYS.channel]),
      STORAGE_TIMEOUT_MS);
'''),
        ('''
  const slots = stored[KEYS[channel]] || {};
''', '''
  const slots = stored[keyFor(channel, info)] || {};
'''),
        ('''
    const blocker = WebExtensionBlocker.deserialize(await loadAsset("engine.bin", "bytes"));
''', '''
    const blocker = WebExtensionBlocker.deserialize(await loadAsset(engineFile(info), "bytes"));
'''),
        ('''
  const blocker = WebExtensionBlocker.deserialize(await loadAsset("engine.bin", "bytes"));
''', '''
  const blocker = WebExtensionBlocker.deserialize(await loadAsset(engineFile(info), "bytes"));
'''),
        ('''    this.busy = false;
  }

  sources(channel, scenario) {
''', '''    this.busy = false;
  }

  /** Balanced/Strict: which bundled lists, sources and stored slots the next operation uses. */
  setInfo(info) {
    this.info = info;
  }

  sources(channel, scenario) {
'''),
        ('''        const key = KEYS[channel];
''', '''        const key = keyFor(channel, this.info);
'''),
        ('''        stored = await withTimeout(browser.storage.local.get([KEYS.live, KEYS.fixture, KEYS.channel]), STORAGE_TIMEOUT_MS);
''', '''        stored = await withTimeout(browser.storage.local.get([keyFor("live", this.info), keyFor("fixture", this.info),
          KEYS.channel]), STORAGE_TIMEOUT_MS);
'''),
        ('''      const slots = stored[KEYS[channel]] || {};
''', '''      const slots = stored[keyFor(channel, this.info)] || {};
'''),
        ('''        : WebExtensionBlocker.deserialize(await this.loadAsset("engine.bin", "bytes"));
''', '''        : WebExtensionBlocker.deserialize(await this.loadAsset(engineFile(this.info), "bytes"));
'''),
        ('''        await withTimeout(browser.storage.local.set({ [KEYS[channel]]: plan.next }), STORAGE_TIMEOUT_MS * 4);
''', '''        await withTimeout(browser.storage.local.set({ [keyFor(channel, this.info)]: plan.next }), STORAGE_TIMEOUT_MS * 4);
'''),
        ('''    await browser.storage.local.remove([KEYS.fixture, KEYS.channel]);
''', '''    await browser.storage.local.remove([KEYS.fixture, `${KEYS.fixture}.strict`, KEYS.channel]);
'''),
        ('''    const slots = (await browser.storage.local.get(KEYS.fixture))[KEYS.fixture];
''', '''    const key = keyFor("fixture", this.info);
    const slots = (await browser.storage.local.get(key))[key];
'''),
        ('''    await browser.storage.local.set({ [KEYS.fixture]: { ...slots, [slot]: { ...record, bytes } } });
''', '''    await browser.storage.local.set({ [key]: { ...slots, [slot]: { ...record, bytes } } });
'''),
    ]),
    (SHIELD + "src/background.js", [
        ('''// build.mjs serializes from the bundled EasyList + EasyPrivacy. Newer lists come
''', '''// build.mjs serializes from the bundled EasyList + EasyPrivacy (Strict: engine-strict.bin,
// which adds Fanboy's Annoyance List). Newer lists come
'''),
        ('''        try { policy.initialize(command.offSites); initialized = true; initialize(); }
''', '''        try {
          policy.initialize(command.offSites);
          startMode = command.mode === "strict" ? "strict" : "balanced";
          initialized = true;
          initialize();
        }
'''),
        ('''      } else if (command?.command === 'REVERT' && Number.isInteger(command.request)) {
        runRevert(command);
      }
''', '''      } else if (command?.command === 'REVERT' && Number.isInteger(command.request)) {
        runRevert(command);
      } else if (command?.command === 'SHIELD_MODE' && Number.isInteger(command.request)) {
        runMode(command);
      }
'''),
        ('''// The engine in use: { blocker, info, state }. A list update swaps it as one assignment.
let current = null;
const engineLoad = loadAsset("engine-info.json", "json").then(async (info) => ({ info, ...(await loadStartupEngine(info, loadAsset)) }));
const ready = Promise.all([engineLoad, configuration]).then(([loaded]) => { current = loaded; return loaded; });
''', '''// The engine in use: { blocker, info (bundled engine-info), mode, state, modeFallback }.
// A list update or a level change swaps it as one assignment.
let current = null;
// Balanced or Strict, from the app's INIT (its saved choice), before READY and the first page.
let startMode = "balanced";
const modeInfo = (info, mode) => (mode === "strict" ? info.strict || null : info);
async function loadMode(info, mode) {
  const target = modeInfo(info, mode);
  if (!target) return { error: "unavailable" };
  try {
    return await loadStartupEngine(target, loadAsset);
  } catch {
    return { error: "failed" };
  }
}
// Balanced loads at once, as before; Strict replaces it only when the saved choice asks for it.
const engineLoad = loadAsset("engine-info.json", "json").then(async (info) => ({ info, ...(await loadStartupEngine(info, loadAsset)) }));
const ready = Promise.all([engineLoad, configuration]).then(async ([loaded]) => {
  current = { ...loaded, mode: "balanced", modeFallback: null };
  if (startMode === "strict") {
    const strict = await loadMode(loaded.info, "strict");
    // A Strict engine that cannot start leaves working Balanced rules, reported to the panel.
    if (strict.blocker) current = { ...current, blocker: strict.blocker, state: strict.state, mode: "strict" };
    else current = { ...current, modeFallback: "strict-unavailable" };
  }
  return current;
});
/** The state reported to the app, plus what the panel needs for the level choice. */
const filtersState = () => ({ ...current.state, strictAvailable: !!current.info.strict,
  modeFallback: current.modeFallback || null });
'''),
        ('''      ruleset: info.ruleset,
''', '''      ruleset: modeInfo(info, current.mode).ruleset,
'''),
        ('''      filters: state,
    });
''', '''      filters: filtersState(),
    });
'''),
        ('''ready.then(({ info }) => {
  updater = new ListUpdater({ info, loadAsset, getActive: () => current, activate });
}, () => {});
''', '''ready.then(({ info, mode }) => {
  updater = new ListUpdater({ info: modeInfo(info, mode), loadAsset, getActive: () => current, activate });
}, () => {});
'''),
        ('''  report({ event, request, ...extra, filters: current?.state || null,
''', '''  report({ event, request, ...extra, filters: current ? filtersState() : null,
'''),
        ('''          const loaded = await loadStartupEngine(current.info, loadAsset);
''', '''          const loaded = await loadStartupEngine(modeInfo(current.info, current.mode), loadAsset);
'''),
        ('''// "Use previous lists" from the Shield panel; shares the updater's one-at-a-time guard.
''', '''// Balanced/Strict from the Shield panel (the app saves it after "applied"). The other level's
// engine is chosen like at startup (its stored update, else its bundled engine) and swapped in
// one assignment: no reload, no tab or media change. Shares the updater's one-at-a-time guard.
async function runMode(command) {
  const mode = command.mode === "strict" ? "strict" : "balanced";
  const done = (extra) => filtersReport("SHIELD_MODE_RESULT", command.request, extra);
  if (!updater) return done({ outcome: "failed", reason: "starting" });
  if (updater.busy) return done({ outcome: "failed", reason: "busy" });
  if (mode === current.mode) {
    current = { ...current, modeFallback: null };
    return done({ outcome: "applied" });
  }
  updater.busy = true;
  try {
    const loaded = await loadMode(current.info, mode);
    if (!loaded.blocker) return done({ outcome: "failed", reason: loaded.error });
    await activate(loaded.blocker, loaded.state);
    current = { ...current, mode, modeFallback: null };
    updater.setInfo(modeInfo(current.info, mode));
    return done({ outcome: "applied" });
  } catch {
    return done({ outcome: "failed", reason: "internal" });
  } finally {
    updater.busy = false;
  }
}

// "Use previous lists" from the Shield panel; shares the updater's one-at-a-time guard.
'''),
    ]),
    (SHIELD + "update.test.mjs", [
        ('''import { ENGINE_VERSION, Request } from "@ghostery/adblocker";
''', '''import { ENGINE_VERSION, FiltersEngine, Request } from "@ghostery/adblocker";
'''),
        ('''    assert.deepEqual(canaryFailures(composed.engine, i.update.canaries, Request), []);
  });
}
''', '''    assert.deepEqual(canaryFailures(composed.engine, i.update.canaries, Request), []);
  });

  test(`parity: ${variant} engine-strict.bin = recipe(lists + Fanboy's Annoyance + update inputs)`, () => {
    const i = info(variant).strict;
    assert.equal(i.mode, "strict");
    assert.equal(i.engineFile, "engine-strict.bin");
    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "Fanboy's Annoyance List"]);
    assert.ok(i.update.sources.every((s) => s.url.startsWith("https://easylist.to/easylist/")));
    assert.notEqual(i.update.composition, info(variant).update.composition);
    assert.equal(i.update.fixtureSources?.length, variant === "debug" ? 3 : undefined);
    const inputs = i.update.inputs;
    const read = (name) => readFileSync(name.startsWith("update/extra") ? asset("debug", name) : asset("main", name), "utf8");
    const texts = [listText("easylist.txt"), listText("easyprivacy.txt"), listText("fanboy-annoyance.txt"), read(inputs.uboSubset)];
    const composed = composeEngine(composeText(texts, inputs.extra ? read(inputs.extra) : null),
      read(inputs.resources), i.resourcesSha256);
    assert.equal(sha256(composed.bytes), i.engineSha256);
    assert.equal(sha256(readFileSync(asset(variant, "engine-strict.bin"))), i.engineSha256);
    assert.deepEqual(canaryFailures(composed.engine, i.update.canaries, Request), []);
  });
}
'''),
        ('''test("oldest list time covers only the updatable lists", () => {
''', '''test("Strict fixture marker (StrictModeTest): only the Strict engine blocks it; ads stay blocked in both", () => {
  const engine = (file) => FiltersEngine.deserialize(new Uint8Array(readFileSync(asset("debug", file))));
  const balanced = engine("engine.bin");
  const strict = engine("engine-strict.bin");
  const request = (path) => Request.fromRawDetails({ url: `http://127.0.0.1:8712${path}`,
    sourceUrl: "http://localhost:8714/marker.html", type: "image" });
  const marker = request("/strict/1-popupally-pro-code.js/photo.gif?run=t&case=fu-strict");
  assert.equal(balanced.match(marker).match, false);
  assert.equal(strict.match(marker).match, true);
  assert.equal(strict.match(request("/ok/photo.gif?run=t&case=fu-ok")).match, false);
  const ad = request("/ads/pixel.gif?run=t&case=fu-ad");
  assert.equal(balanced.match(ad).match, true);
  assert.equal(strict.match(ad).match, true);
});

test("oldest list time covers only the updatable lists", () => {
'''),
    ]),
    ("tools/fixtures/list_update_server.py", [
        ('''    tail = f"run={run}&v={v}&prev={prev}&ev={ev}&ep={ep}"
''', '''    es = clean("es", r"[ab]")  # Strict marker expectation (StrictModeTest); absent: not probed
    tail = f"run={run}&v={v}&prev={prev}&ev={ev}&ep={ep}" + (f"&es={es}" if es else "")
    strict_probe = (f"probe('strict', '{THIRD}/strict/1-popupally-pro-code.js/photo.gif?{tail}&case=fu-strict');"
                    if es else "")
'''),
        ('''  if (Object.keys(state).length < 4) return;
''', '''  if (Object.keys(state).length < {5 if es else 4}) return;
'''),
        ('''plain=${{plain}}`;
''', '''plain=${{plain}}` + (state.strict ? ` strict=${{state.strict}}` : '');
'''),
        ('''probe('ad', '{THIRD}/ads/pixel.gif?{tail}&case=fu-ad');
''', '''probe('ad', '{THIRD}/ads/pixel.gif?{tail}&case=fu-ad');
{strict_probe}
'''),
    ]),
    ("tools/fixtures/verify_filter_updates.py", [
        ('''        if any(query(r).get("case") == "fu-ad" for r in hits):
''', '''        es = q.get("es")
        if es in ("a", "b"):
            arrived = any("/strict/1-popupally-pro-code.js/" in r["path"] for r in hits)
            if es == "b" and arrived:
                failures.append(f"{run}: the Strict marker reached the server but Strict should block it")
            if es == "a" and not arrived:
                failures.append(f"{run}: the Strict marker never arrived but Balanced should allow it")
        if any(query(r).get("case") == "fu-ad" for r in hits):
'''),
        ('''    scenarios = sorted({r.get("scenario") for r in list_rows})
''', '''    # Slice 7b: Fanboy's Annoyance List is downloaded only while Strict is on (StrictModeTest).
    strict_scenarios = {"ok-209901010013"}
    for r in list_rows:
        if r.get("file") == "fanboy-annoyance.txt" and r.get("scenario") not in strict_scenarios:
            failures.append(f"Fanboy's list requested in a Balanced update ({r.get('scenario')})")
    for scenario in strict_scenarios & {r.get("scenario") for r in list_rows}:
        if not any(r.get("file") == "fanboy-annoyance.txt" for r in list_rows if r.get("scenario") == scenario):
            failures.append(f"{scenario}: the Strict update did not download Fanboy's list")
    scenarios = sorted({r.get("scenario") for r in list_rows})
'''),
    ]),
    ("tools/licenses/make_notices.py", [
        ('''                    f"GPL-3.0-or-later). Attribution: {item['attribution']}. Newer versions are downloaded "
                    f"from easylist.to while the app is open.",
''', '''                    f"GPL-3.0-or-later). Attribution: {item['attribution']}. Newer versions are downloaded "
                    f"from easylist.to while the app is open"
                    + (" and Strict protection is on." if item.get("mode") == "strict" else "."),
'''),
    ]),
    (APP + "shield/FilterUpdates.kt", [
        ('''    /** What "Use previous lists" switches to, or null when there is nothing to go back to. */
    val previous: PreviousLists? = null,
) {
    companion object {
''', '''    /** What "Use previous lists" switches to, or null when there is nothing to go back to. */
    val previous: PreviousLists? = null,
    /** "balanced" or "strict" (adds Fanboy's Annoyance List); one level for every tab. */
    val mode: String = BALANCED,
    /** Whether this build ships the Strict engine. */
    val strictAvailable: Boolean = false,
    /** The saved Strict choice could not start, so Balanced is in use. */
    val modeFallback: Boolean = false,
) {
    val strict: Boolean get() = mode == STRICT

    companion object {
        const val BALANCED = "balanced"
        const val STRICT = "strict"
        private val MODES = setOf(BALANCED, STRICT)
'''),
        ('''            return FilterLists(source, channel, lists, appliedAt, listsTime, expiresMs, ruleCount, fallback, previous)
''', '''            val mode = json.optString("mode", BALANCED).ifEmpty { BALANCED }
            if (mode !in MODES) return null
            return FilterLists(source, channel, lists, appliedAt, listsTime, expiresMs, ruleCount, fallback, previous,
                mode = mode, strictAvailable = json.optBoolean("strictAvailable"),
                modeFallback = json.optString("modeFallback") == "strict-unavailable")
'''),
        ('''data class RevertResult(val ok: Boolean, val reason: String?, val at: Long)
''', '''data class RevertResult(val ok: Boolean, val reason: String?, val at: Long)

/** The result of a Balanced/Strict change; shown in the panel, saved only through the app's choice. */
data class LevelResult(val ok: Boolean, val reason: String?, val at: Long)
'''),
        ('''    private val clock: () -> Long = System::currentTimeMillis,
) {
''', '''    private val clock: () -> Long = System::currentTimeMillis,
    /** Saves the level once Shield applied it (ShieldController's preferences, sent in INIT). */
    private val saveStrict: (Boolean) -> Unit = {},
) {
'''),
        ('''    private var pendingRevert: Int? = null
''', '''    private var pendingRevert: Int? = null
    var switchingLevel: Boolean by mutableStateOf(false)
        private set
    var levelResult: LevelResult? by mutableStateOf(null)
        private set
    private var pendingLevel: Pair<Int, Boolean>? = null

    /** One Shield list operation at a time: a check, Use previous lists or a level change. */
    val busy: Boolean get() = checking || reverting || switchingLevel
'''),
        ('''        if (!automatic || automaticSuspended || checking || reverting) return
''', '''        if (!automatic || automaticSuspended || busy) return
'''),
        ('''        if (checking || reverting || lists?.previous == null) return false
''', '''        if (busy || lists?.previous == null) return false
'''),
        ('''        if (checking || reverting) return null
''', '''        if (busy) return null
'''),
        ('''    /** Debug test server only (Shield refuses this channel in release builds). */
''', '''    /**
     * The panel's Balanced/Strict choice. Shield swaps engines without reloading pages; the
     * choice is saved only after Shield applied it, and travels in INIT on the next start.
     */
    fun setStrict(strict: Boolean): Boolean {
        val current = lists ?: return false
        if (busy || (strict && !current.strictAvailable)) return false
        val request = ++nextRequest
        val command = JSONObject().put("command", "SHIELD_MODE").put("request", request)
            .put("mode", if (strict) FilterLists.STRICT else FilterLists.BALANCED)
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

    /** Debug test server only (Shield refuses this channel in release builds). */
'''),
        ('''            "REVERT_RESULT" -> {
''', '''            "SHIELD_MODE_RESULT" -> {
                val (expected, strict) = pendingLevel ?: return
                if (expected != request) return
                pendingLevel = null
                switchingLevel = false
                FilterLists.decode(json.optJSONObject("filters"))?.let { lists = it }
                val ok = json.optString("outcome") == "applied"
                if (ok) saveStrict(strict)
                val reason = json.optString("reason").takeIf { !ok && REASON.matches(it) }
                levelResult = LevelResult(ok, reason ?: if (ok) null else "internal", clock())
            }
            "REVERT_RESULT" -> {
'''),
    ]),
    (APP + "shield/ShieldController.kt", [
        ('''        candidate.postMessage(JSONObject().put("command", "INIT").put(
            "offSites", JSONArray(preferences.getStringSet("off", emptySet()).orEmpty().sorted()),
        ))
''', '''        candidate.postMessage(JSONObject().put("command", "INIT").put(
            "offSites", JSONArray(preferences.getStringSet("off", emptySet()).orEmpty().sorted()),
        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED))
'''),
        ('''    fun setMode(page: PageProtection, off: Boolean) {
''', '''    /** Balanced or Strict for every tab, private ones included; sent in INIT before the first page. */
    val savedStrict: Boolean get() = preferences.getBoolean(KEY_STRICT, false)

    fun saveStrict(strict: Boolean) = preferences.edit().putBoolean(KEY_STRICT, strict).apply()

    fun setMode(page: PageProtection, off: Boolean) {
'''),
        ('''        const val ID = "horizon-shield@voidhorizon.browser"
''', '''        const val ID = "horizon-shield@voidhorizon.browser"
        private const val KEY_STRICT = "strict"
'''),
    ]),
    (APP + "engine/BrowserEngine.kt", [
        ('''    val updates = FilterUpdater(context, protection::send)
''', '''    val updates = FilterUpdater(context, protection::send, saveStrict = protection::saveStrict)
'''),
        ('''                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT" -> {
''', '''                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT", "SHIELD_MODE_RESULT" -> {
'''),
        ('''                        Log.i(TAG, "List revert outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    }
''', '''                        Log.i(TAG, "List revert outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    } else if (json.optString("event") == "SHIELD_MODE_RESULT") {
                        Log.i(TAG, "Shield level outcome=${json.optString("outcome")} reason=${json.optString("reason")} " +
                            "mode=${json.optJSONObject("filters")?.optString("mode")}")
                    }
'''),
    ]),
    (APP + "ui/BrowserScreen.kt", [
        ('''            tab.protection.state?.off == true -> stringResource(R.string.shield_site_off_strip)
            else -> stringResource(R.string.shield_on_strip)
''', '''            tab.protection.state?.off == true -> stringResource(R.string.shield_site_off_strip)
            engine.updates.lists?.strict == true -> stringResource(R.string.shield_on_strip_strict)
            else -> stringResource(R.string.shield_on_strip)
'''),
    ]),
    (APP + "ui/ShieldPanel.kt", [
        ('''                Text(stringResource(if (page.off) R.string.shield_mode_off else R.string.shield_mode_balanced),
''', '''                Text(stringResource(when {
                    page.off -> R.string.shield_mode_off
                    engine.updates.lists?.strict == true -> R.string.shield_mode_strict
                    else -> R.string.shield_mode_balanced
                }),
'''),
        ('''            Text(stringResource(R.string.shield_lists), style = MaterialTheme.typography.titleSmall)
''', '''            ShieldLevelChoice(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)
            Text(stringResource(R.string.shield_lists), style = MaterialTheme.typography.titleSmall)
'''),
    ]),
    (APP + "ui/FilterListUpdates.kt", [
        ('''import androidx.compose.foundation.selection.toggleable
''', '''import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.selection.toggleable
'''),
        ('''import androidx.compose.material3.MaterialTheme
''', '''import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.RadioButton
'''),
        ('''import androidx.compose.ui.semantics.Role
''', '''import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
'''),
        ('''@Composable
private fun reasonText(reason: String?): String {
''', '''/** Balanced / Strict for every tab (Slice 7b). Changing it never reloads a page or touches media. */
@Composable
fun ShieldLevelChoice(updates: FilterUpdater, enabled: Boolean, privateTab: Boolean) {
    val lists = updates.lists ?: return
    if (!lists.strictAvailable) return
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(stringResource(R.string.shield_level_title), style = MaterialTheme.typography.titleSmall,
            modifier = Modifier.semantics { heading() })
        for (strict in listOf(false, true)) {
            val selected = lists.strict == strict
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()
                .selectable(selected = selected, enabled = enabled && !privateTab && !updates.busy, role = Role.RadioButton,
                    onClick = { if (!selected || lists.modeFallback) updates.setStrict(strict) })
                .testTag(if (strict) "shield_level_strict" else "shield_level_balanced")) {
                RadioButton(selected = selected, onClick = null)
                Column(Modifier.weight(1f)) {
                    Text(stringResource(if (strict) R.string.shield_level_strict else R.string.shield_level_balanced))
                    Text(stringResource(if (strict) R.string.shield_level_strict_desc else R.string.shield_level_balanced_desc),
                        style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        if (updates.switchingLevel) {
            Text(stringResource(R.string.shield_level_switching), modifier = Modifier.testTag("shield_level_switching"))
        }
        if (lists.modeFallback) {
            Text(stringResource(R.string.shield_level_fallback), color = MaterialTheme.colorScheme.error,
                modifier = Modifier.testTag("shield_level_fallback"))
        }
        updates.levelResult?.takeIf { !it.ok }?.let {
            Text(stringResource(R.string.shield_level_failed, reasonText(it.reason)), color = MaterialTheme.colorScheme.error,
                modifier = Modifier.testTag("shield_level_failed"))
        }
        if (privateTab) Text(stringResource(R.string.shield_level_private), style = MaterialTheme.typography.bodySmall)
        Text(stringResource(R.string.shield_level_note), style = MaterialTheme.typography.bodySmall)
    }
}

@Composable
private fun reasonText(reason: String?): String {
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="shield_on_strip">Horizon Shield is on</string>
''', '''    <string name="shield_on_strip">Horizon Shield is on</string>
    <string name="shield_on_strip_strict">Horizon Shield is on · Strict</string>
'''),
        ('''    <string name="shield_mode_balanced">Balanced · EasyList + EasyPrivacy + uBlock YouTube rules</string>
''', '''    <string name="shield_mode_balanced">Balanced · EasyList + EasyPrivacy + uBlock YouTube rules</string>
    <string name="shield_mode_strict">Strict · EasyList + EasyPrivacy + Fanboy\\'s Annoyance List + uBlock YouTube rules</string>
    <string name="shield_level_title">Protection level</string>
    <string name="shield_level_balanced">Balanced</string>
    <string name="shield_level_balanced_desc">Ads and trackers: EasyList, EasyPrivacy and the uBlock YouTube rules.</string>
    <string name="shield_level_strict">Strict</string>
    <string name="shield_level_strict_desc">Also hides annoyances with Fanboy\\'s Annoyance List: social widgets, pop-ups, notification prompts and cookie banners.</string>
    <string name="shield_level_note">Applies to every tab, including private tabs, and is kept after a restart. Open pages are not reloaded; use Reload to apply it there. Strict can hide useful parts of a site. Hiding a cookie banner neither accepts nor rejects cookies. In Strict, list updates also download Fanboy\\'s Annoyance List from easylist.to.</string>
    <string name="shield_level_switching">Changing the protection level…</string>
    <string name="shield_level_failed">Could not change the protection level: %1$s. The current level stays active.</string>
    <string name="shield_level_fallback">Strict could not start, so Balanced is in use. Your Strict choice is kept for the next start.</string>
    <string name="shield_level_private">Change the protection level from a normal tab.</string>
'''),
    ]),
])
