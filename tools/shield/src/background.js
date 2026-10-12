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

const NATIVE_APP = "horizon";

function report(msg) {
  try {
    browser.runtime.sendNativeMessage(NATIVE_APP, msg).catch(() => {});
  } catch (e) {
    // The app is not listening; decisions still apply.
  }
}

async function loadAsset(name, kind) {
  const response = await fetch(browser.runtime.getURL(name));
  if (!response.ok) throw new Error(`${name}: HTTP ${response.status}`);
  return kind === "json" ? response.json() : new Uint8Array(await response.arrayBuffer());
}

const ready = Promise.all([loadAsset("engine.bin", "bytes"), loadAsset("engine-info.json", "json")]).then(
  ([bytes, info]) => ({ blocker: WebExtensionBlocker.deserialize(bytes), info })
);

browser.webRequest.onBeforeRequest.addListener(
  async (details) => {
    let blocker;
    try {
      ({ blocker } = await ready);
    } catch (e) {
      // FAILED was reported; the app keeps navigation gated until the user decides.
      return {};
    }
    const response = blocker.onBeforeRequest(browser, details) || {};
    if (response.cancel || response.redirectUrl) {
      report({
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
browser.runtime.onMessage.addListener((msg, sender) =>
  ready.then(({ blocker }) => blocker.onRuntimeMessage(browser, msg, sender))
);

ready.then(
  ({ info }) =>
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: info.networkFilters + info.cosmeticFilters,
    }),
  (err) => report({ event: "FAILED", reason: String(err) })
);
