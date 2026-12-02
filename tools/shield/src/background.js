// Horizon Shield background script (source). Bundled by tools/shield/build.mjs
// into app/src/main/assets/shield/background.js — edit this file, not the bundle.
//
// Engine: Ghostery adblocker (MPL-2.0), deserialized from engine.bin, which
// build.mjs serializes from the bundled EasyList + EasyPrivacy (Strict: engine-strict.bin,
// which adds Fanboy's Annoyance List). Newer lists come
// only from the approved sources in engine-info.json, through updates.js (validated,
// parsed in a worker, swapped atomically); no fromPrebuilt*/fromLists helpers are used.
//
// Startup safety: the blocking listener is registered synchronously when the
// script loads, so Gecko holds early requests until it exists; each decision
// awaits the deserialized engine, so no request is decided without rules.
// Scriptlets (+js) and $redirect resources come from bundled uBlock Origin
// resources (BUG-005). Scriptlets run as MAIN-world document_start content
// scripts registered from the bundled engine, never from downloaded code.

import { parse } from "tldts-experimental";
import { privateTransport } from "./private-transport.js";
import { SitePolicy, offMatchPatterns, siteKey } from "./site-policy.js";
import { popupDecision, popupEngineFor, separateNetworkTarget } from "./popup-filters.js";
import { ListUpdater, loadStartupEngine } from "./updates.js";
import { DEFAULT_SELECTION, listSelection, selectedRecipe } from "./list-selection.js";
import { Inspection } from "./inspector.js";
import { checkImageFetch } from "./fetch-check.js";
import { DEFAULT_YOUTUBE_ADS, scriptletHostsFor, youtubeAdsSetting } from "./youtube-ads.js";
import { isYouTubeHost } from "../youtube-subset.mjs";

const NATIVE_APP = "horizon";

const policy = new SitePolicy();
// Slice 8: the app's request inspector; off until the app asks, for one tab at a time.
const inspection = new Inspection();
// YouTube Y2: "Remove YouTube video ads" (INIT, then YOUTUBE_ADS from the panel). Off: no scriptlets.
let removeYouTubeAds = DEFAULT_YOUTUBE_ADS;
let nativePort = null;
let initialize;
let rejectConfiguration;
let initialized = false;
const configuration = new Promise((resolve, reject) => { initialize = resolve; rejectConfiguration = reject; });
setTimeout(() => {
  if (!initialized) rejectConfiguration(new Error('Shield site controls did not initialize in time'));
}, 15_000);
let connectionAttempts = 0;

function connectControls() {
  if (++connectionAttempts > 60) return; // Bounded startup/reconnect; never permanent polling.
  try {
    const port = browser.runtime.connectNative(NATIVE_APP);
    nativePort = port;
    port.onMessage.addListener(command => {
      if (command?.command === 'INIT' && !initialized) {
        try {
          policy.initialize(command.offSites);
          startSelection = listSelection(command.selection);
          removeYouTubeAds = youtubeAdsSetting(command.youtubeAds);
          startMode = command.mode === "strict" && startSelection.fanboy ? "strict" : "balanced";
          initialized = true;
          initialize();
        }
        catch { rejectConfiguration(new Error('Site preferences failed validation')); }
      } else if (command?.command === 'SNAPSHOT' && Number.isInteger(command.tabId)) {
        publish(policy.pages.get(command.tabId));
      } else if (command?.command === 'MODE' && initialized && Number.isInteger(command.request)) {
        const ok = policy.setMode(command);
        if (ok) {
          for (const page of policy.pages.values()) publish(page);
        }
        const done = () => report({ event: 'MODE_RESULT', request: command.request, ok, offSites: [...policy.off].sort() });
        // Scriptlet registrations follow the new Off sites before the result, so a Reload sees them.
        if (ok) ready.then(() => refreshScriptlets(current.blocker, current.info.scriptletHosts || [])).then(done, done);
        else done();
      } else if (command?.command === 'UPDATE' && Number.isInteger(command.request)) {
        runUpdate(command);
      } else if (command?.command === 'UPDATE_TEST' && Number.isInteger(command.request)) {
        runTestHook(command);
      } else if (command?.command === 'REVERT' && Number.isInteger(command.request)) {
        runRevert(command);
      } else if (command?.command === 'SHIELD_MODE' && Number.isInteger(command.request)) {
        runMode(command);
      } else if (command?.command === 'INSPECT') {
        inspection.set(command);
      } else if (command?.command === 'POPUP' && Number.isInteger(command.request)) {
        runPopup(command);
      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {
        runCheck(command);
      } else if (command?.command === 'YOUTUBE_ADS' && Number.isInteger(command.request)) {
        runYouTubeAds(command);
      }
    });
    port.onDisconnect.addListener(() => {
      if (nativePort === port) nativePort = null;
      inspection.stop(); // a reconnected app starts with its inspector closed
      setTimeout(connectControls, 250);
    });
  } catch { setTimeout(connectControls, 250); }
}
connectControls();

function publish(page) {
  if (page) report({ event: 'STATE', page: policy.snapshot(page) });
}
browser.tabs.onRemoved.addListener(id => {
  policy.pages.delete(id);
  popupTabs.delete(id);
  inspection.stop(id);
  // Private browsing leaves no site list behind: the last private tab drops its scriptlet registrations.
  if (![...policy.pages.values()].some((p) => p.private)) clearSiteScriptlets((key) => key.startsWith(PRIVATE_STORE));
});
browser.tabs.onUpdated.addListener((id, changes) => {
  if (changes.url) publish(policy.sameDocumentUrl(id, changes.url));
});

function inspect(details, action, page) {
  const event = inspection.record(details, action, page);
  if (event) report(event);
}

function report(msg) {
  try {
    if (nativePort) nativePort.postMessage(msg);
    else browser.runtime.sendNativeMessage(NATIVE_APP, msg).catch(() => {});
  } catch (e) {
    // The app is not listening; decisions still apply.
  }
}

async function loadAsset(name, kind) {
  const response = await fetch(browser.runtime.getURL(name));
  if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
  if (kind === "json") return response.json();
  if (kind === "text") return response.text();
  return new Uint8Array(await response.arrayBuffer());
}

// The engine in use: { blocker, info (bundled engine-info), mode, state, modeFallback }.
// A list update or a level change swaps it as one assignment.
let current = null;
// Balanced or Strict, from the app's INIT (its saved choice), before READY and the first page.
let startMode = "balanced";
let startSelection = DEFAULT_SELECTION;
const modeInfo = (info, mode, selection = current?.selection || startSelection) => selectedRecipe(info, mode, selection);
async function loadMode(info, mode, selection = current?.selection || startSelection) {
  const target = modeInfo(info, mode, selection);
  if (!target) return { error: "unavailable" };
  try {
    return await loadStartupEngine(target, loadAsset);
  } catch {
    return { error: "failed" };
  }
}
// Metadata may load early; no engine containing a disabled list is ever activated.
const engineLoad = loadAsset("engine-info.json", "json");
const ready = Promise.all([engineLoad, configuration]).then(async ([info]) => {
  let mode = startMode;
  let loaded = await loadMode(info, mode, startSelection);
  let modeFallback = null;
  if (!loaded.blocker && mode === "strict") {
    mode = "balanced";
    modeFallback = "strict-unavailable";
    loaded = await loadMode(info, mode, startSelection);
  }
  if (!loaded.blocker) throw new Error("Selected filter lists did not start");
  current = { ...loaded, info, mode, selection: startSelection, modeFallback };
  return current;
});
/** The state reported to the app, plus what the panel needs for the level choice. */
const filtersState = () => ({ ...current.state, selection: current.selection,
  strictAvailable: current.selection.fanboy && !!current.info.strict,
  modeFallback: current.modeFallback || null, youtubeAds: removeYouTubeAds });

browser.webRequest.onBeforeRequest.addListener(
  async (details) => {
    // Transport policy is independent of filters, initialization and site exceptions.
    const transport = privateTransport(details);
    if (transport) {
      inspect(details, transport.cancel ? "transport-blocked" : "transport-upgraded", policy.pages.get(details.tabId));
      return transport;
    }
    // Before observe(): whether this is a fresh page-opened tab's first navigation (BUG-113).
    const popupOpener = details.type === "main_frame" ? popupNavigation(details) : null;
    if (popupOpener && separateNetworkTarget(details.url)) {
      // BUG-115: a page-opened window to .onion/.i2p never makes a request (no lookup of the name).
      popupTabs.delete(details.tabId);
      if (!details.incognito) report({ event: "BLOCK", type: "separate-network", incognito: false, url: details.url });
      browser.tabs.remove(details.tabId).catch(() => {});
      return { cancel: true };
    }
    const page = policy.observe(details);
    if (details.type === "main_frame") publish(page);
    let blocker;
    try {
      await ready;
      ({ blocker } = current); // whichever engine is active now, after any list update
    } catch (e) {
      // FAILED was reported; the app keeps navigation gated until the user decides.
      inspect(details, "unavailable", page);
      return {};
    }
    if (popupOpener) {
      const refused = refusePopupTab(blocker, details, popupOpener, page);
      if (refused) return refused;
    }
    if (policy.disabled(page)) {
      inspect(details, "off", page);
      return {};
    }
    const response = blocker.onBeforeRequest(browser, details) || {};
    inspect(details, response.cancel ? "blocked" : response.redirectUrl ? "replaced" : "allowed", page);
    if (response.cancel || response.redirectUrl) {
      policy.count(page, details.requestId);
      publish(page);
      if (!details.incognito) report({
        event: "BLOCK",
        type: details.type,
        incognito: !!details.incognito,
        url: details.url,
      });
    }
    if (details.type === "main_frame" && !response.cancel && !response.redirectUrl) {
      // List scriptlets for this site, registered before the request continues (before its document).
      await siteScriptlets(blocker, details, page);
    }
    return response;
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);

// Cosmetic filtering: the content script asks for the rules of its frame.
browser.runtime.onMessage.addListener(async (msg, sender) => {
  await ready;
  const { blocker } = current;
  const page = policy.pages.get(sender.tab?.id);
  if (msg?.action === "horizon-bind" && sender.frameId === 0 && page) {
    // The content script cannot supply the tab, site or counters; use browser-owned sender data.
    if (sender.url !== page.url) return null;
    return policy.snapshot(page);
  }
  if (msg?.action !== "getCosmeticsFilters") return undefined;
  if (policy.disabled(page)) return { active: false, styles: '', scripts: [], extended: [] };
  // Scriptlets come from the MAIN-world registrations below. Ghostery's blob: injection
  // would run late, be refused by strict page CSP, or run the same scriptlet twice.
  const response = await blocker.onRuntimeMessage(browser, msg, sender);
  return response && { ...response, scripts: [] };
});

// MAIN-world scriptlets (BUG-005). They must run before the page's own scripts and
// outside its CSP (YouTube: nonce + strict-dynamic + Trusted Types), so each host's
// scriptlets are registered as a document_start content script in the page world.
// Normal browsing excludes the user's Off sites; private sessions keep protection.
// "Remove YouTube video ads" off registers none (YouTube Y2).
let scriptletHandles = [];
let scriptletQueue = Promise.resolve({ hosts: 0 });

function scriptletCode(blocker, host) {
  const { scripts } = blocker.getCosmeticsFilters({
    url: `https://${host}/`, hostname: host, domain: parse(host).domain || host,
    getBaseRules: false, getInjectionRules: true, getExtendedRules: false,
    getRulesFromDOM: false, getRulesFromHostname: true,
  });
  if (!scripts || scripts.length === 0) return null;
  return scripts.map((s) => `try{(function(){${s}\n})();}catch(e){}`).join("\n");
}

// List scriptlets on every other site (desktop BUG-143 parity; uBlock filters, EasyPrivacy …): the
// main-frame request of a page registers that host's scriptlets as a document_start MAIN-world script
// before it continues, so they run before the page's own scripts. Top frame only, as on desktop. The
// YouTube family and the static hosts above never get them here ("Remove YouTube video ads" decides).
// Off sites get none. Kept per host and store (normal/private) for the last SITE_LIMIT sites; any
// engine, Off-site or YouTube-setting change starts over.
const SITE_LIMIT = 64;
const REGISTER_TIMEOUT_MS = 2_000;
const PRIVATE_STORE = "firefox-private";
const siteRegistrations = new Map(); // `${store}|${host}` -> Promise<handle | null>

function clearSiteScriptlets(which = () => true) {
  for (const [key, pending] of [...siteRegistrations]) {
    if (!which(key)) continue;
    siteRegistrations.delete(key);
    pending.then((handle) => handle?.unregister().catch(() => {}));
  }
}

function siteScriptlets(blocker, details, page) {
  let host;
  try { host = new URL(details.url).hostname; } catch { return null; }
  if (!host || isYouTubeHost(host) || (current?.info.scriptletHosts || []).includes(host) || policy.disabled(page)) return null;
  const store = details.incognito ? PRIVATE_STORE : "firefox-default";
  const key = `${store}|${host}`;
  let pending = siteRegistrations.get(key);
  if (pending) {
    siteRegistrations.delete(key); // most recently used last
  } else {
    const code = scriptletCode(blocker, host);
    pending = code === null ? Promise.resolve(null)
      : browser.contentScripts.register({ matches: [`*://${host}/*`], js: [{ code }], runAt: "document_start",
        allFrames: false, matchAboutBlank: false, world: "MAIN", cookieStoreId: store }).catch(() => null);
  }
  siteRegistrations.set(key, pending);
  while (siteRegistrations.size > SITE_LIMIT) {
    const [oldest] = siteRegistrations.keys();
    clearSiteScriptlets((k) => k === oldest);
  }
  return Promise.race([pending, new Promise((resolve) => setTimeout(resolve, REGISTER_TIMEOUT_MS))]);
}

function refreshScriptlets(blocker, hosts) {
  clearSiteScriptlets();
  scriptletQueue = scriptletQueue.then(async () => {
    const plans = scriptletHostsFor(hosts, removeYouTubeAds)
      .map((host) => ({ host, code: scriptletCode(blocker, host) })).filter((p) => p.code);
    const excludeMatches = offMatchPatterns(policy.off);
    const next = [];
    try {
      for (const { host, code } of plans) {
        const base = { matches: [`*://${host}/*`], js: [{ code }], runAt: "document_start",
          allFrames: true, matchAboutBlank: true, world: "MAIN" };
        next.push(await browser.contentScripts.register({ ...base, cookieStoreId: "firefox-private" }));
        next.push(await browser.contentScripts.register(excludeMatches.length
          ? { ...base, cookieStoreId: "firefox-default", excludeMatches }
          : { ...base, cookieStoreId: "firefox-default" }));
      }
    } catch (e) {
      for (const handle of next) await handle.unregister().catch(() => {});
      return { hosts: 0, error: String(e) }; // Previous registrations stay active.
    }
    const old = scriptletHandles;
    scriptletHandles = next;
    for (const handle of old) await handle.unregister().catch(() => {});
    return { hosts: plans.length };
  });
  return scriptletQueue;
}

let scriptletError = null;
const listLabels = (state) => state.lists.map((l) =>
  l.scriptlets && scriptletError ? { ...l, version: `${l.version} · scriptlets unavailable` } : l);

ready.then(
  async ({ blocker, info, state }) => {
    // READY waits for the scriptlet registrations, so the first gated navigation has them.
    const scriptlets = await refreshScriptlets(blocker, info.scriptletHosts || []);
    scriptletError = scriptlets.error || null;
    report({
      event: "READY",
      ruleset: modeInfo(info, current.mode).ruleset,
      ruleCount: state.ruleCount,
      lists: listLabels(state),
      scriptletHosts: scriptlets.hosts,
      filters: filtersState(),
    });
  },
  (err) => report({ event: "FAILED", reason: String(err) })
);

// Slice 10a: an app image fetch is decided before it starts; no rules means no fetch.
// Pop-up rules (BUG-113; desktop BUG-141). The lists' $popup rules live in a separate engine
// (popup-filters.js), asked only about page-opened windows, judged against the opener page:
// - the app asks first (POPUP, from onNewSession), so a matching window is never created;
// - a fresh tab's first navigation from a page (window.open then location=, or a redirect hop
//   inside the pop-up) is judged here; a match is cancelled and the app is asked to close the tab.
// Off for the opener's site turns it off; private tabs keep it.
const popupTabs = new Map(); // tabId -> { requestId, opener } for a fresh tab's first navigation
const POPUP_TABS = 64;

function popupNavigation(details) {
  if (details.tabId < 0) return null;
  const known = popupTabs.get(details.tabId);
  if (known) {
    if (known.requestId === details.requestId) return known.opener; // a redirect hop of that navigation
    popupTabs.delete(details.tabId);
    return null;
  }
  // A tab that already had a navigation is not a fresh pop-up; the app's own loads have no originUrl.
  if (policy.pages.has(details.tabId) || !/^https?:/i.test(details.originUrl || "")) return null;
  if (popupTabs.size >= POPUP_TABS) popupTabs.delete(popupTabs.keys().next().value);
  popupTabs.set(details.tabId, { requestId: details.requestId, opener: details.originUrl });
  return details.originUrl;
}

const openerOff = (opener, incognito) => !incognito && policy.off.has(siteKey(opener));

/** Counts a refused pop-up on its opener page, when that page is still the tab's document. */
function countPopup(opener, incognito, key) {
  for (const p of policy.pages.values()) {
    if (p.url === opener && p.private === incognito) {
      if (policy.count(p, key)) publish(p);
      return;
    }
  }
}

function refusePopupTab(blocker, details, opener, page) {
  if (openerOff(opener, !!details.incognito)) return null;
  const decision = popupDecision(popupEngineFor(blocker), opener, details.url);
  if (!decision.block) return null;
  popupTabs.delete(details.tabId);
  inspect(details, "blocked", page);
  countPopup(opener, !!details.incognito, `popup-tab:${details.requestId}`);
  if (!details.incognito) report({ event: "BLOCK", type: "popup", incognito: false, url: details.url });
  // The app closes only a page-opened tab that has not shown a page yet (TabManager).
  browser.tabs.remove(details.tabId).catch(() => {});
  return { cancel: true };
}

async function runPopup(command) {
  let decision = "unavailable";
  let rule = null;
  try {
    await ready;
    const opener = String(command.opener || "");
    const target = String(command.target || "");
    const incognito = command.private === true;
    if (openerOff(opener, incognito)) {
      decision = "allow";
    } else {
      const d = popupDecision(popupEngineFor(current.blocker), opener, target);
      decision = d.block ? "block" : "allow";
      if (d.block) {
        rule = d.rule || null;
        countPopup(opener, incognito, `popup:${command.request}`);
        if (!incognito) report({ event: "BLOCK", type: "popup", incognito: false, url: target });
      }
    }
  } catch {
    decision = "unavailable";
  }
  report({ event: "POPUP_RESULT", request: command.request, decision, ...(rule ? { rule } : {}) });
}

async function runCheck(command) {
  let result;
  try {
    await ready;
    result = checkImageFetch(command, policy, current.blocker);
  } catch {
    result = { decision: "unavailable" };
  }
  report({ event: "CHECK_RESULT", request: command.request, ...result });
}

// In-app list updates (updates.js). Started only by the app's control port; one at a time.
async function activate(blocker, state) {
  // New scriptlet registrations first; a failure keeps the previous (same bundled uBO) set.
  const scriptlets = await refreshScriptlets(blocker, current.info.scriptletHosts || []);
  if (!scriptlets.error) scriptletError = null;
  current = { ...current, blocker, state };
}

let updater = null;
ready.then(({ info, mode }) => {
  updater = new ListUpdater({ info: modeInfo(info, mode), loadAsset, getActive: () => current, activate });
}, () => {});

function filtersReport(event, request, extra) {
  report({ event, request, ...extra, filters: current ? filtersState() : null,
    ruleCount: current?.state.ruleCount || 0, lists: current ? listLabels(current.state) : [] });
}

async function runUpdate(command) {
  if (!updater) return filtersReport("UPDATE_RESULT", command.request, { outcome: "failed", reason: "starting" });
  const result = await updater.run({ channel: command.channel === "fixture" ? "fixture" : "live",
    scenario: command.scenario, timeoutMs: command.timeoutMs });
  filtersReport("UPDATE_RESULT", command.request, result);
}

// Balanced/Strict from the Shield panel (the app saves it after "applied"). The other level's
// engine is chosen like at startup (its stored update, else its bundled engine) and swapped in
// one assignment: no reload, no tab or media change. Shares the updater's one-at-a-time guard.
async function runMode(command) {
  let mode = command.mode === "strict" ? "strict" : "balanced";
  const done = (extra) => filtersReport("SHIELD_MODE_RESULT", command.request, extra);
  let selection;
  try { selection = listSelection(command.selection ?? current?.selection); }
  catch { return done({ outcome: "failed", reason: "invalid-selection" }); }
  // Disabling Fanboy while Strict is active deliberately returns to Balanced.
  if (!selection.fanboy) {
    if (!command.selection && mode === "strict") return done({ outcome: "failed", reason: "unavailable" });
    mode = "balanced";
  }
  if (!updater) return done({ outcome: "failed", reason: "starting" });
  if (updater.busy) return done({ outcome: "failed", reason: "busy" });
  if (mode === current.mode && JSON.stringify(selection) === JSON.stringify(current.selection)) {
    current = { ...current, modeFallback: null };
    return done({ outcome: "applied" });
  }
  updater.busy = true;
  try {
    const loaded = await loadMode(current.info, mode, selection);
    if (!loaded.blocker) return done({ outcome: "failed", reason: loaded.error });
    await activate(loaded.blocker, loaded.state);
    current = { ...current, mode, selection, modeFallback: null };
    updater.setInfo(modeInfo(current.info, mode));
    return done({ outcome: "applied" });
  } catch {
    return done({ outcome: "failed", reason: "internal" });
  } finally {
    updater.busy = false;
  }
}

// YouTube Y2: "Remove YouTube video ads" from the Shield panel. Registrations change before the
// result, so a Reload sees them; open pages keep what already ran (no reload, media continues).
// Shares the updater's one-at-a-time guard; a failed registration keeps the previous state.
async function runYouTubeAds(command) {
  const done = (extra) => filtersReport("YOUTUBE_ADS_RESULT", command.request, extra);
  if (typeof command.enabled !== "boolean") return done({ outcome: "failed", reason: "invalid" });
  if (!updater) return done({ outcome: "failed", reason: "starting" });
  if (updater.busy) return done({ outcome: "failed", reason: "busy" });
  const previous = removeYouTubeAds;
  if (command.enabled === previous) return done({ outcome: "applied" });
  updater.busy = true;
  try {
    removeYouTubeAds = command.enabled;
    const scriptlets = await refreshScriptlets(current.blocker, current.info.scriptletHosts || []);
    if (scriptlets.error) {
      removeYouTubeAds = previous;
      return done({ outcome: "failed", reason: "scriptlets" });
    }
    scriptletError = null;
    return done({ outcome: "applied", scriptletHosts: scriptlets.hosts });
  } catch {
    removeYouTubeAds = previous;
    return done({ outcome: "failed", reason: "internal" });
  } finally {
    updater.busy = false;
  }
}

// "Use previous lists" from the Shield panel; shares the updater's one-at-a-time guard.
async function runRevert(command) {
  if (!updater) return filtersReport("REVERT_RESULT", command.request, { outcome: "failed", reason: "starting" });
  filtersReport("REVERT_RESULT", command.request, await updater.revert());
}

// Debug builds only (fixture sources in engine-info): reset, damage or reload stored updates.
async function runTestHook(command) {
  if (!updater?.fixtureAllowed() || updater.busy) return filtersReport("UPDATE_TEST_RESULT", command.request, { ok: false });
  let ok = false;
  try {
    if (command.action === "corrupt") ok = await updater.corruptFixture(command.slot);
    else if (command.action === "reset" || command.action === "reload") {
      ok = command.action === "reload" || await updater.resetFixture();
      if (ok) {
        updater.busy = true;
        try {
          const loaded = await loadStartupEngine(modeInfo(current.info, current.mode), loadAsset);
          await activate(loaded.blocker, loaded.state);
        } finally {
          updater.busy = false;
        }
      }
    }
  } catch {
    ok = false;
  }
  filtersReport("UPDATE_TEST_RESULT", command.request, { ok });
}
