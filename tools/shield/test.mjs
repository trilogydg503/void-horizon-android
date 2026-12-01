// Tests the built Horizon Shield engines (run `npm run build` first):
//   npm test
// Uses the exact engine.bin files that ship in the app.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import assert from "node:assert/strict";
import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";
import { Request } from "@ghostery/adblocker";
import { selectRule, YOUTUBE_HOSTS } from "./youtube-subset.mjs";
import { parse } from "tldts-experimental";
import { composeEngine, composeText } from "./src/engine-compose.js";
import { prepareList } from "./src/list-text.js";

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

const scriptsFor = (engine, hostname, domain) =>
  engine.getCosmeticsFilters({
    url: `https://${hostname}/watch?v=x`, hostname, domain,
    getBaseRules: false, getInjectionRules: true, getExtendedRules: false,
    getRulesFromDOM: false, getRulesFromHostname: true,
  }).scripts.join("\n");
const info = (variant) => JSON.parse(readFileSync(join(repo, "app", "src", variant, "assets", "shield", "engine-info.json"), "utf8"));

test("BUG-005: m.youtube.com gets player-ad scriptlets from the bundled resources", () => {
  const s = scriptsFor(release, "m.youtube.com", "youtube.com");
  assert.match(s, /ytInitialPlayerResponse/);
  assert.match(s, /adPlacements/);
  assert.match(s, /function jsonPrune|jsonPruneFn|json-prune/i);
});
test("BUG-005: no generic scriptlets; release has none on unlisted sites", () => {
  assert.equal(scriptsFor(release, "example.com", "example.com"), "");
  assert.equal(scriptsFor(release, "localhost", "localhost"), "");
});

const listFile = (file) => readFileSync(join(here, "lists", file), "utf8");
const sources = JSON.parse(listFile("SOURCES.json")).lists;
const siteOf = (host) => ({ hostname: host, domain: parse(host).domain || host });

test("uBlock filters: bundled in Balanced and Strict, with its own update source", () => {
  for (const i of [info("main"), info("main").strict]) {
    assert.ok(i.lists.some((l) => l.title === "uBlock filters"), i.ruleset);
    assert.match(i.ruleset, /uBlock filters/);
  }
  for (const v of Object.values(info("main").selectionVariants)) assert.ok(v.lists.some((l) => l.title === "uBlock filters"));
});

test("uBlock filters: a site's list scriptlet reaches it (desktop BUG-143 parity)", () => {
  const rule = listFile("ublock-filters.txt").split("\n").map((l) => l.trim())
    .find((l) => /^[a-z0-9-]+\.(?:com|net|org)##\+js\((?:nowoif|set-constant|set|abort-on-property-read|aopr)[,)]/.test(l) &&
      !/youtube/.test(l));
  assert.ok(rule, "no single-site uBlock scriptlet rule found");
  const host = rule.slice(0, rule.indexOf("##"));
  const { hostname, domain } = siteOf(host);
  assert.notEqual(scriptsFor(release, hostname, domain), "", rule);
});

test("procedural: an EasyList #?# rule is kept for its site (desktop BUG-142 parity)", () => {
  const rule = listFile("easylist.txt").split("\n").map((l) => l.trim())
    .find((l) => /^[a-z0-9-]+\.[a-z]{2,}#\?#.+:has-text\(/.test(l));
  assert.ok(rule, "no single-site #?# rule found");
  const host = rule.slice(0, rule.indexOf("#?#"));
  const { extended } = release.getCosmeticsFilters({ url: `https://${host}/`, ...siteOf(host),
    getBaseRules: false, getInjectionRules: false, getExtendedRules: true, getRulesFromHostname: true, getRulesFromDOM: false });
  assert.ok(extended.length > 0, rule);
});

test("YouTube: adding uBlock filters changed no YouTube scriptlet (they come from the subset only)", () => {
  const i = info("main");
  const read = (name) => readFileSync(join(repo, "app", "src", "main", "assets", "shield", name), "utf8");
  const easylistFamily = sources.filter((s) => s.title === "EasyList" || s.title === "EasyPrivacy")
    .map((s) => prepareList(listFile(s.file), s).text);
  const without = composeEngine(composeText([...easylistFamily, read(i.update.inputs.uboSubset)]),
    read(i.update.inputs.resources), i.resourcesSha256).engine;
  for (const host of YOUTUBE_HOSTS) {
    const { hostname, domain } = siteOf(host);
    assert.equal(scriptsFor(release, hostname, domain), scriptsFor(without, hostname, domain), host);
  }
});
test("BUG-005: uBO YouTube network rule blocks m.youtube.com ad.js; video data stays allowed", () => {
  assert.equal(blocked(release, "https://m.youtube.com/s/player/ad.js", "https://m.youtube.com/watch?v=x", "script"), true);
  assert.equal(blocked(release, "https://rr1---sn-abc.googlevideo.com/videoplayback?expire=1760000000&id=x", "https://m.youtube.com/watch?v=x", "xmlhttprequest"), false);
  assert.equal(blocked(release, "https://m.youtube.com/youtubei/v1/player?prettyPrint=false", "https://m.youtube.com/watch?v=x", "xmlhttprequest"), false);
});
test("BUG-005: engine-info declares scriptlets and the exact registration hosts", () => {
  assert.equal(info("main").scriptlets, true);
  assert.deepEqual(info("main").scriptletHosts, YOUTUBE_HOSTS);
  assert.deepEqual(info("debug").scriptletHosts, [...YOUTUBE_HOSTS, "localhost"]);
  assert.equal(info("main").lists.filter((l) => l.scriptlets).length, 1);
});
test("BUG-005: debug fixture scriptlets on localhost only in the debug engine", () => {
  const s = scriptsFor(debug, "localhost", "localhost");
  assert.match(s, /ytInitialPlayerResponse/);
  assert.match(s, /jsonPrune/);
  assert.match(s, /`playerResponse\\\.adPlacements`/);
});
test("BUG-005: subset selection narrows shared rules to YouTube", () => {
  assert.equal(selectRule("example.org,youtube.com##+js(set, a, 1)"), "youtube.com##+js(set, a, 1)");
  assert.equal(selectRule("kissasian.*>>,~google.com,~youtube.com##+js(nowoif)"), null);
  assert.equal(selectRule("youtubedownloader.*##+js(nowoif)"), null);
  assert.equal(selectRule("||x.example^$xhr,domain=a.com|m.youtube.com"), "||x.example^$xhr,domain=m.youtube.com");
  assert.equal(selectRule("||youtube.com/embed/$frame,domain=bestcash2020.com"), null);
  assert.equal(selectRule("||m.youtube.com/*/ad.js$script"), "||m.youtube.com/*/ad.js$script");
  assert.equal(selectRule("##.generic-ad"), null);
});

console.log(`${passed} tests passed`);
