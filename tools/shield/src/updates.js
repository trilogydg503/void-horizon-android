// In-app filter list updates for the Horizon Shield background script.
//
// Startup: use the stored update for the active channel (current, then the previous
// last-known-good), else the bundled engine. A record is used only when its format,
// composition (bundled uBO subset/resources/config) and SHA-256 match, it deserializes,
// and it passes the canaries; otherwise the next candidate is tried. Never empty rules.
//
// Update: download each approved list over HTTPS (no cookies, no referrer, no redirects,
// size- and time-bounded), validate + parse in a Worker, check again here, persist
// {current, previous} in one storage write, then swap the engine. Any failure keeps the
// active engine. Sources come only from the bundled engine-info.json; debug builds add a
// localhost fixture channel for tests, which a live update or a reset replaces.
import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";
import { ENGINE_VERSION, Request } from "@ghostery/adblocker";
import {
  canaryFailures, choseBundled, DEFAULT_TIMEOUT_MS, expiresMs, MAX_LIST_BYTES, oldestListTime,
  readBounded, RECORD_SCHEMA, recordProblem, revertPlan,
} from "./list-update.js";
import { attachPopupEngine, buildPopupEngine } from "./popup-filters.js";

const KEYS = { live: "updates.v1.live", fixture: "updates.v1.fixture", channel: "updates.v1.channel" };
// Strict keeps its own stored updates (they include Fanboy's Annoyance List).
const keyFor = (channel, info) => KEYS[channel] + (info.mode === "strict" ? ".strict" : "") + (info.selectionKey ? "." + info.selectionKey : "");
const engineFile = (info) => info.engineFile || "engine.bin";
const WORKER_TIMEOUT_MS = 180_000;
const STORAGE_TIMEOUT_MS = 5_000;
// Problems that mean a stored update is broken (shown), not merely superseded by an app update.
const DAMAGE = new Set(["damaged", "schema"]);

async function sha256Hex(bytes) {
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise((_, reject) => setTimeout(() => reject(new Error("timeout")), ms))]);
}

const fixtureAllowed = (info) => Array.isArray(info.update?.fixtureSources) && info.update.fixtureSources.length > 0;

/** The state reported to the app: what is active and where it came from. */
function describe(info, { source, channel, record, fallback, previous }) {
  const versions = new Map((record?.lists || []).map((l) => [l.title, l]));
  const lists = info.lists.map((l) => ({ title: l.title, version: versions.get(l.title)?.version || l.version,
    ...(l.scriptlets ? { scriptlets: true } : {}) }));
  const hours = (info.update?.sources || []).map((s) => versions.get(s.title)?.expiresHours ??
    info.lists.find((l) => l.title === s.title)?.expiresHours);
  const networkFilters = record?.networkFilters ?? info.networkFilters;
  const cosmeticFilters = record?.cosmeticFilters ?? info.cosmeticFilters;
  return {
    source, channel, mode: info.mode || "balanced", lists, fallback: fallback || null, previous: previous || null,
    appliedAt: record?.appliedAt || 0,
    listsTime: oldestListTime(lists, info.update?.sources),
    expiresMs: hours.length ? Math.min(...hours.map((h) => expiresMs(h))) : expiresMs(null),
    networkFilters, cosmeticFilters, ruleCount: networkFilters + cosmeticFilters,
    popupRules: (record ? record.popupRules : info.popup?.rules) || 0,
  };
}

/** What "Use previous lists" would switch to (cheap checks; revert() verifies fully). */
function previousChoice(info, slots) {
  const plan = revertPlan(slots, (record) => !recordProblem(record, info, ENGINE_VERSION));
  if (!plan) return null;
  const versions = new Map((plan.record?.lists || []).map((l) => [l.title, l.version]));
  return { source: plan.record ? "updated" : "bundled",
    lists: info.lists.map((l) => ({ title: l.title, version: versions.get(l.title) || l.version })) };
}

async function bundledEngine(info, loadAsset) {
  const bytes = await loadAsset(engineFile(info), "bytes");
  if (await sha256Hex(bytes) !== info.engineSha256) throw new Error("bundled-integrity");
  const blocker = WebExtensionBlocker.deserialize(bytes);
  if (canaryFailures(blocker, info.update.canaries, Request).length) throw new Error("bundled-canary");
  // BUG-113: the set's pop-up rules, hash-checked like the engine.
  const popup = info.popup ? await loadAsset(info.popup.file, "bytes") : new Uint8Array(0);
  if (info.popup && await sha256Hex(popup) !== info.popup.sha256) throw new Error("bundled-integrity");
  return attachPopupEngine(blocker, buildPopupEngine(new TextDecoder().decode(popup)));
}

async function usable(record, info) {
  const problem = recordProblem(record, info, ENGINE_VERSION);
  if (problem) return { problem };
  try {
    if (await sha256Hex(record.bytes) !== record.sha256) return { problem: "damaged" };
    const blocker = WebExtensionBlocker.deserialize(record.bytes);
    if (canaryFailures(blocker, info.update.canaries, Request).length) return { problem: "damaged" };
    if (await sha256Hex(new TextEncoder().encode(record.popup)) !== record.popupSha256) return { problem: "damaged" };
    return { blocker: attachPopupEngine(blocker, buildPopupEngine(record.popup)) };
  } catch {
    return { problem: "damaged" };
  }
}

/** Chooses the engine at startup (and on a debug reload). Never rejects for storage problems. */
export async function loadStartupEngine(info, loadAsset) {
  let stored = {};
  try {
    stored = await withTimeout(browser.storage.local.get([keyFor("live", info), keyFor("fixture", info), KEYS.channel]),
      STORAGE_TIMEOUT_MS);
  } catch {
    stored = {};
  }
  const channel = stored[KEYS.channel] === "fixture" && fixtureAllowed(info) ? "fixture" : "live";
  const slots = stored[keyFor(channel, info)] || {};
  // "Use previous lists" chose the bundled lists over a stored download: keep that choice.
  if (choseBundled(slots.current)) {
    const blocker = await bundledEngine(info, loadAsset);
    return { blocker, state: describe(info, { source: "bundled", channel: "bundled", previous: previousChoice(info, slots) }) };
  }
  let damaged = false;
  for (const slot of ["current", "previous"]) {
    if (!slots[slot]) continue;
    const { blocker, problem } = await usable(slots[slot], info);
    if (blocker) {
      return { blocker, state: describe(info, { source: "updated", channel, record: slots[slot],
        fallback: damaged ? "previous" : null, previous: slot === "current" ? previousChoice(info, slots) : null }) };
    }
    if (DAMAGE.has(problem)) damaged = true;
  }
  const blocker = await bundledEngine(info, loadAsset);
  return { blocker, state: describe(info, { source: "bundled", channel: "bundled", fallback: damaged ? "bundled" : null }) };
}

async function download(url, deadline, signal) {
  let response;
  try {
    response = await fetch(url, {
      credentials: "omit", cache: "no-store", redirect: "error", referrerPolicy: "no-referrer", signal,
    });
  } catch {
    throw new Error(Date.now() >= deadline || signal.aborted ? "timeout" : "network");
  }
  if (response.status !== 200) throw new Error(`http-${response.status}`);
  try {
    return await readBounded(response, MAX_LIST_BYTES);
  } catch (e) {
    if (e.message === "too-large") throw e;
    throw new Error(signal.aborted ? "timeout" : "network");
  }
}

function runWorker(job, transfer) {
  return new Promise((resolve) => {
    const worker = new Worker("update-worker.js");
    const timer = setTimeout(() => { worker.terminate(); resolve({ ok: false, reason: "timeout" }); }, WORKER_TIMEOUT_MS);
    worker.onmessage = (event) => { clearTimeout(timer); worker.terminate(); resolve(event.data); };
    worker.onerror = () => { clearTimeout(timer); worker.terminate(); resolve({ ok: false, reason: "parse" }); };
    worker.postMessage(job, transfer);
  });
}

export class ListUpdater {
  /**
   * @param info bundled engine-info.json
   * @param loadAsset (name, kind) => Promise of bytes/json/text from the extension
   * @param getActive () => { blocker, state } currently in use
   * @param activate (blocker, state) => Promise, swaps the engine in
   */
  constructor({ info, loadAsset, getActive, activate }) {
    this.info = info;
    this.loadAsset = loadAsset;
    this.getActive = getActive;
    this.activate = activate;
    this.busy = false;
  }

  /** Balanced/Strict: which bundled lists, sources and stored slots the next operation uses. */
  setInfo(info) {
    this.info = info;
  }

  sources(channel, scenario) {
    if (channel === "live") {
      const sources = this.info.update?.sources || [];
      return sources.every((s) => s.url.startsWith("https://")) ? sources : [];
    }
    if (channel !== "fixture" || !fixtureAllowed(this.info) || !/^[a-z0-9-]{1,48}$/.test(scenario || "")) return [];
    return this.info.update.fixtureSources.map((s) => ({ ...s, url: s.url.replace("{scenario}", scenario) }));
  }

  /** Runs one update; resolves to the UPDATE_RESULT payload. Never throws. */
  async run({ channel = "live", scenario, timeoutMs }) {
    if (this.busy) return { outcome: "failed", reason: "busy" };
    const sources = this.sources(channel, scenario);
    if (!sources.length) return { outcome: "failed", reason: "unavailable" };
    this.busy = true;
    const started = Date.now();
    try {
      const active = this.getActive();
      const baseline = active.state.channel === channel ? active.state.lists : this.info.lists;
      const limit = channel === "fixture" && Number.isInteger(timeoutMs) ? Math.min(Math.max(timeoutMs, 1_000), DEFAULT_TIMEOUT_MS)
        : DEFAULT_TIMEOUT_MS;
      const deadline = Date.now() + limit;
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), limit);
      const lists = [];
      try {
        for (const source of sources) {
          const bytes = await download(source.url, deadline, controller.signal);
          lists.push({ title: source.title, buffer: bytes.buffer,
            active: baseline.find((l) => l.title === source.title)?.version || null,
            format: source.format || "adblock-plus",
            prep: { trusted: source.trusted === true, excludeYouTube: source.excludeYouTube === true },
            popupRules: this.info.lists.find((l) => l.title === source.title)?.popupRules || 0 });
        }
      } catch (e) {
        return { outcome: "failed", reason: e.message };
      } finally {
        clearTimeout(timer);
      }
      const inputs = this.info.update.inputs;
      const [ubo, resources, extra] = await Promise.all([
        this.loadAsset(inputs.uboSubset, "text"), this.loadAsset(inputs.resources, "text"),
        inputs.extra ? this.loadAsset(inputs.extra, "text") : Promise.resolve(null),
      ]);
      const result = await runWorker({
        lists, ubo, resources, extra, resourcesSha256: this.info.resourcesSha256,
        canaries: this.info.update.canaries,
        bundledCounts: { networkFilters: this.info.networkFilters, cosmeticFilters: this.info.cosmeticFilters },
      }, lists.map((l) => l.buffer));
      if (!result.ok) return { outcome: "failed", reason: result.reason };
      if (result.outcome === "current") return { outcome: "current", ms: Date.now() - started };

      const bytes = new Uint8Array(result.bytes);
      let blocker;
      try {
        if (await sha256Hex(bytes) !== result.sha256) return { outcome: "failed", reason: "parse" };
        if (await sha256Hex(new TextEncoder().encode(result.popup)) !== result.popupSha256) return { outcome: "failed", reason: "parse" };
        blocker = attachPopupEngine(WebExtensionBlocker.deserialize(bytes), buildPopupEngine(result.popup));
      } catch {
        return { outcome: "failed", reason: "parse" };
      }
      if (canaryFailures(blocker, this.info.update.canaries, Request).length) return { outcome: "failed", reason: "canary" };
      const record = {
        schema: RECORD_SCHEMA, engineFormat: ENGINE_VERSION, composition: this.info.update.composition,
        sha256: result.sha256, bytes, lists: result.lists, networkFilters: result.networkFilters,
        cosmeticFilters: result.cosmeticFilters, appliedAt: Date.now(), removed: result.removed,
        popup: result.popup, popupSha256: result.popupSha256, popupRules: result.popupRules,
      };
      let previous = null;
      try {
        const key = keyFor(channel, this.info);
        const slots = (await withTimeout(browser.storage.local.get(key), STORAGE_TIMEOUT_MS))[key] || {};
        // Last-known-good: the record being replaced, if it is still usable; else the older one.
        // After "Use previous lists" chose the bundled lists, those were the last-known-good.
        previous = choseBundled(slots.current) ? null
          : slots.current && !recordProblem(slots.current, this.info, ENGINE_VERSION) ? slots.current
          : (slots.previous || null);
        await withTimeout(browser.storage.local.set({ [key]: { current: record, previous }, [KEYS.channel]: channel }),
          STORAGE_TIMEOUT_MS * 4);
      } catch {
        return { outcome: "failed", reason: "save" };
      }
      const state = describe(this.info, { source: "updated", channel, record,
        previous: previousChoice(this.info, { current: record, previous }) });
      await this.activate(blocker, state);
      return { outcome: "updated", removed: result.removed, parseMs: result.parseMs, ms: Date.now() - started };
    } catch {
      return { outcome: "failed", reason: "internal" };
    } finally {
      this.busy = false;
    }
  }

  /**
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
        stored = await withTimeout(browser.storage.local.get([keyFor("live", this.info), keyFor("fixture", this.info),
          KEYS.channel]), STORAGE_TIMEOUT_MS);
      } catch {
        return { outcome: "failed", reason: "storage" };
      }
      const channel = stored[KEYS.channel] === "fixture" && fixtureAllowed(this.info) ? "fixture" : "live";
      const slots = stored[keyFor(channel, this.info)] || {};
      const checked = new Map();
      for (const record of [slots.current, slots.previous]) {
        if (record && !choseBundled(record)) checked.set(record, await usable(record, this.info));
      }
      const plan = revertPlan(slots, (record) => !!checked.get(record)?.blocker);
      if (!plan) return { outcome: "failed", reason: "no-previous" };
      const blocker = plan.record ? checked.get(plan.record).blocker
        : await bundledEngine(this.info, this.loadAsset);
      try {
        await withTimeout(browser.storage.local.set({ [keyFor(channel, this.info)]: plan.next }), STORAGE_TIMEOUT_MS * 4);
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

  async resetFixture() {
    if (!fixtureAllowed(this.info) || this.busy) return false;
    await browser.storage.local.remove([KEYS.fixture, `${KEYS.fixture}.strict`, KEYS.channel,
      ...["10", "01"].flatMap(k => [KEYS.fixture + "." + k, KEYS.fixture + ".strict." + k])]);
    return true;
  }

  /** Damages one stored fixture record so the startup chooser must fall back. */
  async corruptFixture(slot) {
    if (!fixtureAllowed(this.info) || this.busy || !["current", "previous"].includes(slot)) return false;
    const key = keyFor("fixture", this.info);
    const slots = (await browser.storage.local.get(key))[key];
    const record = slots?.[slot];
    if (!record) return false;
    const bytes = new Uint8Array(record.bytes);
    bytes[bytes.length >> 1] ^= 0xff;
    await browser.storage.local.set({ [key]: { ...slots, [slot]: { ...record, bytes } } });
    return true;
  }

  fixtureAllowed() { return fixtureAllowed(this.info); }
}
