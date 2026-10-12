// Tests the built Horizon Shield engines (run `npm run build` first):
//   npm test
// Uses the exact engine.bin files that ship in the app.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";
import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";
import { Request } from "@ghostery/adblocker";

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "..", "..");
const load = (variant) =>
  WebExtensionBlocker.deserialize(new Uint8Array(readFileSync(join(repo, "app", "src", variant, "assets", "shield", "engine.bin"))));

const release = load("main");
const debug = load("debug");

let passed = 0;
function test(name, fn) {
  fn();
  passed++;
  console.log(`ok   ${name}`);
}

const req = (url, sourceUrl, type) => Request.fromRawDetails({ url, sourceUrl, type });
const blocked = (engine, url, sourceUrl, type) => engine.match(req(url, sourceUrl, type)).match === true;

test("EasyList: Google ad script is blocked", () => {
  assert.equal(blocked(release, "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js", "https://example.com/", "script"), true);
});
test("EasyList: DoubleClick ad request is blocked", () => {
  assert.equal(blocked(release, "https://securepubads.g.doubleclick.net/tag/js/gpt.js", "https://news.example/", "script"), true);
});
test("EasyPrivacy: Google Analytics is blocked", () => {
  assert.equal(blocked(release, "https://www.google-analytics.com/analytics.js", "https://example.com/", "script"), true);
});
test("EasyPrivacy: Google Tag Manager is blocked", () => {
  assert.equal(blocked(release, "https://www.googletagmanager.com/gtag/js?id=G-XXXX", "https://example.com/", "script"), true);
});
test("normal first-party resources are allowed", () => {
  assert.equal(blocked(release, "https://example.com/app.js", "https://example.com/", "script"), false);
  assert.equal(blocked(release, "https://example.com/", "https://example.com/", "main_frame"), false);
  assert.equal(blocked(release, "https://cdn.jsdelivr.net/npm/react@18.3.1/umd/react.production.min.js", "https://example.com/", "script"), false);
});
test("release engine has no debug fixture rules", () => {
  assert.equal(blocked(release, "http://127.0.0.1:8712/ads/pixel.gif", "http://localhost:8711/cold.html", "image"), false);
});
test("debug fixture: /ads/ and /track/ blocked, /ok/ allowed", () => {
  assert.equal(blocked(debug, "http://127.0.0.1:8712/ads/pixel.gif?run=x", "http://localhost:8711/cold.html", "image"), true);
  assert.equal(blocked(debug, "http://127.0.0.1:8712/track/beacon", "http://localhost:8711/cold.html", "xmlhttprequest"), true);
  assert.equal(blocked(debug, "http://127.0.0.1:8712/ok/pixel.gif", "http://localhost:8711/cold.html", "image"), false);
});
test("debug fixture: WebSocket to /ads/ blocked", () => {
  assert.equal(blocked(debug, "ws://127.0.0.1:8712/ads/socket?run=x", "http://localhost:8711/ws.html", "websocket"), true);
});
test("debug fixture: @@ exception beats the block rule", () => {
  assert.equal(blocked(debug, "http://127.0.0.1:8712/ads/exception-allowed.gif", "http://localhost:8711/engine.html", "image"), false);
});
test("debug fixture: cosmetic .ad-banner hidden on localhost", () => {
  const { styles } = debug.getCosmeticsFilters({ url: "http://localhost:8711/engine.html", hostname: "localhost", domain: "localhost", classes: ["ad-banner"] });
  assert.match(styles, /\.ad-banner/);
});
test("EasyList generic cosmetics exist (e.g. a common ad class)", () => {
  const { styles } = release.getCosmeticsFilters({ url: "https://example.com/", hostname: "example.com", domain: "example.com", classes: ["adsbygoogle"] });
  assert.match(styles, /adsbygoogle/);
});

console.log(`${passed} tests passed`);
