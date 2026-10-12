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
// Scriptlets (+js) and $redirect resources are NOT loaded in this version.

import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";
import { SitePolicy } from "./site-policy.js";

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
        report({ event: 'MODE_RESULT', request: command.request, ok, offSites: [...policy.off].sort() });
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
  return blocker.onRuntimeMessage(browser, msg, sender);
});

ready.then(
  ({ info }) =>
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: info.networkFilters + info.cosmeticFilters,
      lists: info.lists,
    }),
  (err) => report({ event: "FAILED", reason: String(err) })
);
