"""Slice 8: Shield reports redacted per-request decisions for the one tab the app is
inspecting (INSPECT on/off), and nothing for any other tab."""
from patch_support import apply

apply([
    ("tools/shield/src/background.js", [
        ('''import { DEFAULT_SELECTION, listSelection, selectedRecipe } from "./list-selection.js";
''', '''import { DEFAULT_SELECTION, listSelection, selectedRecipe } from "./list-selection.js";
import { Inspection } from "./inspector.js";
'''),
        ('''const policy = new SitePolicy();
''', '''const policy = new SitePolicy();
// Slice 8: the app's request inspector; off until the app asks, for one tab at a time.
const inspection = new Inspection();
'''),
        ('''      } else if (command?.command === 'SHIELD_MODE' && Number.isInteger(command.request)) {
        runMode(command);
      }
''', '''      } else if (command?.command === 'SHIELD_MODE' && Number.isInteger(command.request)) {
        runMode(command);
      } else if (command?.command === 'INSPECT') {
        inspection.set(command);
      }
'''),
        ('''    port.onDisconnect.addListener(() => {
      if (nativePort === port) nativePort = null;
''', '''    port.onDisconnect.addListener(() => {
      if (nativePort === port) nativePort = null;
      inspection.stop(); // a reconnected app starts with its inspector closed
'''),
        ('''browser.tabs.onRemoved.addListener(id => policy.pages.delete(id));
''', '''browser.tabs.onRemoved.addListener(id => { policy.pages.delete(id); inspection.stop(id); });
'''),
        ('''    const transport = privateTransport(details);
    if (transport) return transport;
    const page = policy.observe(details);
    if (details.type === "main_frame") publish(page);
    let blocker;
    try {
      await ready;
      ({ blocker } = current); // whichever engine is active now, after any list update
    } catch (e) {
      // FAILED was reported; the app keeps navigation gated until the user decides.
      return {};
    }
    if (policy.disabled(page)) return {};
    const response = blocker.onBeforeRequest(browser, details) || {};
''', '''    const transport = privateTransport(details);
    if (transport) {
      inspect(details, transport.cancel ? "transport-blocked" : "transport-upgraded", policy.pages.get(details.tabId));
      return transport;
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
    if (policy.disabled(page)) {
      inspect(details, "off", page);
      return {};
    }
    const response = blocker.onBeforeRequest(browser, details) || {};
    inspect(details, response.cancel ? "blocked" : response.redirectUrl ? "replaced" : "allowed", page);
'''),
        ('''function report(msg) {
''', '''function inspect(details, action, page) {
  const event = inspection.record(details, action, page);
  if (event) report(event);
}

function report(msg) {
'''),
    ]),
    ("tools/shield/package.json", [
        ('''private-transport.test.mjs youtube-regression.test.mjs''',
         '''private-transport.test.mjs inspector.test.mjs youtube-regression.test.mjs'''),
    ]),
])
