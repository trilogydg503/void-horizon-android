// Horizon Shield background script (source). Bundled by tools/shield/build.mjs
// into app/src/main/assets/shield/background.js — edit this file, not the bundle.
//
// Engine: Ghostery adblocker (MPL-2.0), deserialized from engine.bin, which
// build.mjs serializes from the bundled EasyList + EasyPrivacy. Nothing is
// downloaded at runtime: no fromPrebuilt*/fromLists helpers are used.
//
// Startup safety: the blocking listener is registered synchronously when the
// script loads, so Gecko holds early requests until it exists; each decision
// awaits the deserialized engine, so no request is decided without rules.
// Scriptlets (+js) and $redirect resources come from bundled uBlock Origin
// resources (BUG-005). Scriptlets run as MAIN-world document_start content
// scripts registered from the bundled engine, never from downloaded code.

import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";
import { parse } from "tldts-experimental";
import { SitePolicy, offMatchPatterns } from "./site-policy.js";

const NATIVE_APP = "horizon";

const policy = new SitePolicy();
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
        try { policy.initialize(command.offSites); initialized = true; initialize(); }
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
        if (ok) ready.then(({ blocker, info }) => refreshScriptlets(blocker, info.scriptletHosts || [])).then(done, done);
        else done();
      }
    });
    port.onDisconnect.addListener(() => {
      if (nativePort === port) nativePort = null;
      setTimeout(connectControls, 250);
    });
  } catch { setTimeout(connectControls, 250); }
}
connectControls();

function publish(page) {
  if (page) report({ event: 'STATE', page: policy.snapshot(page) });
}
browser.tabs.onRemoved.addListener(id => policy.pages.delete(id));
browser.tabs.onUpdated.addListener((id, changes) => {
  if (changes.url) publish(policy.sameDocumentUrl(id, changes.url));
});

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
  return kind === "json" ? response.json() : new Uint8Array(await response.arrayBuffer());
}

const ready = Promise.all([loadAsset("engine.bin", "bytes"), loadAsset("engine-info.json", "json"), configuration]).then(
  ([bytes, info]) => ({ blocker: WebExtensionBlocker.deserialize(bytes), info })
);

browser.webRequest.onBeforeRequest.addListener(
  async (details) => {
    const page = policy.observe(details);
    if (details.type === "main_frame") publish(page);
    let blocker;
    try {
      ({ blocker } = await ready);
    } catch (e) {
      // FAILED was reported; the app keeps navigation gated until the user decides.
      return {};
    }
    if (policy.disabled(page)) return {};
    const response = blocker.onBeforeRequest(browser, details) || {};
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
    return response;
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);

// Cosmetic filtering: the content script asks for the rules of its frame.
browser.runtime.onMessage.addListener(async (msg, sender) => {
  const { blocker } = await ready;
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

function refreshScriptlets(blocker, hosts) {
  scriptletQueue = scriptletQueue.then(async () => {
    const plans = hosts.map((host) => ({ host, code: scriptletCode(blocker, host) })).filter((p) => p.code);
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

ready.then(
  async ({ blocker, info }) => {
    // READY waits for the scriptlet registrations, so the first gated navigation has them.
    const scriptlets = await refreshScriptlets(blocker, info.scriptletHosts || []);
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: info.networkFilters + info.cosmeticFilters,
      lists: info.lists.map((l) =>
        l.scriptlets && scriptlets.error ? { ...l, version: `${l.version} · scriptlets unavailable` } : l),
      scriptletHosts: scriptlets.hosts,
    });
  },
  (err) => report({ event: "FAILED", reason: String(err) })
);
