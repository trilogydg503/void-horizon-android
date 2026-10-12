"use strict";

// Horizon Shield background script (built-in extension).
//
// The filter engine is pending the owner's decision (docs/FILTER-ENGINE.md).
// Until then this script loads a rule set from rules.json:
//   - release/main: an empty set (nothing is blocked, and the app says so);
//   - debug builds: fixture "pipeline test" rules that prove the wiring.
//
// The blocking listener is registered synchronously so Gecko holds early
// requests until it exists; every decision awaits the loaded rule set, so no
// request is decided before the rules are known.

const NATIVE_APP = "horizon";

function report(msg) {
  try {
    browser.runtime.sendNativeMessage(NATIVE_APP, msg).catch(() => {});
  } catch (e) {
    // The app is not listening; decisions still apply.
  }
}

function compile(spec) {
  const blocked = Array.isArray(spec.blocked) ? spec.blocked : [];
  const schemes = new Set(["http:", "https:", "ws:", "wss:"]);
  return {
    name: typeof spec.ruleset === "string" ? spec.ruleset : "unknown",
    count: blocked.length,
    matches(url) {
      let u;
      try {
        u = new URL(url);
      } catch (e) {
        return false;
      }
      if (!schemes.has(u.protocol)) return false;
      return blocked.some(
        (r) =>
          u.hostname === r.host &&
          u.port === String(r.port) &&
          Array.isArray(r.prefixes) &&
          r.prefixes.some((p) => u.pathname.startsWith(p))
      );
    },
  };
}

const rulesReady = fetch(browser.runtime.getURL("rules.json"))
  .then((r) => r.json())
  .then(compile);

browser.webRequest.onBeforeRequest.addListener(
  async (details) => {
    let rules;
    try {
      rules = await rulesReady;
    } catch (e) {
      return {};
    }
    if (!rules.matches(details.url)) return {};
    report({
      event: "BLOCK",
      type: details.type,
      incognito: !!details.incognito,
      url: details.url,
    });
    return { cancel: true };
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);

rulesReady.then(
  (rules) => report({ event: "READY", ruleset: rules.name, ruleCount: rules.count }),
  (err) => report({ event: "FAILED", reason: String(err) })
);
