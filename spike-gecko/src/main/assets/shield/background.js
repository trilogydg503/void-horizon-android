"use strict";

// Engine spike rule set — the same rules as :spike-webview SpikeRules.isBlocked.
const THIRD_PARTY_HOST = "127.0.0.1";
const THIRD_PARTY_PORT = "8712";
const BLOCKED_PREFIXES = ["/ads/", "/track/"];
const SCHEMES = new Set(["http:", "https:", "ws:", "wss:"]);

function isBlocked(url) {
  let u;
  try {
    u = new URL(url);
  } catch (e) {
    return false;
  }
  if (!SCHEMES.has(u.protocol)) return false;
  if (u.hostname !== THIRD_PARTY_HOST || u.port !== THIRD_PARTY_PORT) return false;
  return BLOCKED_PREFIXES.some((p) => u.pathname.startsWith(p));
}

function report(msg) {
  try {
    browser.runtime.sendNativeMessage("vhspike", msg).catch(() => {});
  } catch (e) {
    // Native side not listening; decisions still apply.
  }
}

browser.webRequest.onBeforeRequest.addListener(
  (details) => {
    const block = isBlocked(details.url);
    report({
      event: "INTERCEPT",
      decision: block ? "BLOCK" : "ALLOW",
      type: details.type,
      incognito: !!details.incognito,
      url: details.url,
    });
    return block ? { cancel: true } : {};
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);

// Sent only after the blocking listener is registered.
report({ event: "READY" });
