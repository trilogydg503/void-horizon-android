// Canary probe background (canary build type only; app/src/canary). Hands the content
// script its endpoint patterns and relays its samples to the app's "canary" native app,
// which validates and logs them (VariantHooks.kt, logcat tag VHCanary). No webRequest
// listener: Horizon Shield stays the only request policy owner.
"use strict";

let config = null;
const configLoad = fetch(browser.runtime.getURL("ad-endpoints.json"))
  .then((r) => r.json())
  .then((c) => { config = { patterns: c.patterns }; return config; });

browser.runtime.onMessage.addListener(async (msg, sender) => {
  if (sender.id !== browser.runtime.id || !sender.tab) return undefined;
  if (msg && msg.kind === "config") return config || configLoad;
  if (msg && msg.kind === "sample" && msg.sample && typeof msg.sample === "object") {
    browser.runtime.sendNativeMessage("canary", msg.sample).catch(() => {});
  }
  return undefined;
});
