// Horizon Shield content script (source). Bundled by tools/shield/build.mjs
// into app/src/main/assets/shield/content.js — edit this file, not the bundle.
// Asks the background for the cosmetic rules of this frame (element hiding).
import { injectCosmetics } from "@ghostery/adblocker-webextension-cosmetics";

injectCosmetics(window, true);
