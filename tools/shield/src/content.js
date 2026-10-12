// Horizon Shield content script (source). Bundled by tools/shield/build.mjs
// into app/src/main/assets/shield/content.js — edit this file, not the bundle.
// Asks the background for the cosmetic rules of this frame (element hiding).
import { injectCosmetics } from "@ghostery/adblocker-webextension-cosmetics";

injectCosmetics(window, true);

// Session binding is read-only and confined to the extension sandbox, never exposed to page JS.
if (window === window.top) {
  browser.runtime.sendMessage({ action: "horizon-bind" }).then(page => {
    if (page) return browser.runtime.sendNativeMessage("horizon", { event: "BIND", page });
  }).catch(() => {});
}
