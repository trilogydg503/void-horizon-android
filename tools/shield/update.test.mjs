// In-app list update rules (src/list-update.js) and the shared engine recipe.
// Run after `npm run build`: node --test update.test.mjs (part of `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { ENGINE_VERSION, FiltersEngine, Request } from "@ghostery/adblocker";
import { composeEngine, composeText } from "./src/engine-compose.js";
import { prepareList } from "./src/list-text.js";
import {
  BUNDLED_CHOICE, canaryFailures, checkList, choseBundled, countProblem, expiresMs, listCanaryFailures, MAX_LIST_BYTES,
  oldestListTime, parseHeader, readBounded, RECORD_SCHEMA, recordProblem, revertPlan, stripUntrusted, versionTime,
} from "./src/list-update.js";

const here = dirname(fileURLToPath(import.meta.url));
const repo = resolve(here, "..", "..");
const asset = (variant, name) => join(repo, "app", "src", variant, "assets", "shield", name);
const info = (variant) => JSON.parse(readFileSync(asset(variant, "engine-info.json"), "utf8"));
const listBytes = (file) => new Uint8Array(readFileSync(join(here, "lists", file)));
const listText = (file) => readFileSync(join(here, "lists", file), "utf8");
const sha256 = (buf) => createHash("sha256").update(buf).digest("hex");
const enc = (s) => new TextEncoder().encode(s);
// The updater's recipe: each source list prepared with its bundled options, then the bundled inputs.
const sourceFiles = JSON.parse(readFileSync(join(here, "lists", "SOURCES.json"), "utf8")).lists;
const preparedSources = (sources) => sources.map((s) =>
  prepareList(listText(sourceFiles.find((f) => f.title === s.title).file), s).text);
const HOUR = 3600 * 1000;

test("header: bundled EasyList and EasyPrivacy parse with version and 4-day expiry", () => {
  const easylist = parseHeader(listText("easylist.txt"));
  assert.equal(easylist.title, "EasyList");
  assert.match(easylist.version, /^\d{12}$/);
  assert.equal(easylist.expiresHours, 96);
  assert.equal(parseHeader(listText("easyprivacy.txt")).title, "EasyPrivacy");
});

test("header: refuses non-Adblock text and missing version", () => {
  assert.equal(parseHeader("<html>hello</html>"), null);
  assert.equal(parseHeader("[Adblock Plus 2.0]\n! Title: EasyList\n||ads.example^"), null);
  assert.equal(parseHeader("[Adblock Plus 2.0]\n! Version: 2026101219\n! Title: EasyList"), null);
});

test("version time is UTC and rejects impossible dates", () => {
  assert.equal(versionTime("202610121919"), Date.UTC(2026, 9, 12, 19, 19));
  assert.ok(Number.isNaN(versionTime("202613011200")));
  assert.ok(Number.isNaN(versionTime("202602301200")));
  assert.ok(Number.isNaN(versionTime("abc")));
});

test("expiry interval: default 4 days, clamped to 1..7 days", () => {
  assert.equal(expiresMs(96), 96 * HOUR);
  assert.equal(expiresMs(null), 96 * HOUR);
  assert.equal(expiresMs(1), 24 * HOUR);
  assert.equal(expiresMs(24 * 30), 7 * 24 * HOUR);
});

test("downloaded lists lose trusted scriptlets, keep ordinary rules and scriptlets", () => {
  const input = [
    "example.com##+js(trusted-set-cookie, consent, yes)",
    "example.org#@#+js( trusted-set-local-storage-item, a, b)",
    "example.net##+js(set-constant, adsEnabled, false)",
    "||ads.example^",
  ].join("\n");
  const { text, removed } = stripUntrusted(input);
  assert.equal(removed, 2);
  assert.equal(text, "example.net##+js(set-constant, adsEnabled, false)\n||ads.example^");
});

test("checkList: strict UTF-8, header, title, no downgrade, same version detected", () => {
  const body = "[Adblock Plus 2.0]\n! Version: 202610141834\n! Title: EasyList\n! Expires: 4 days (update frequency)\n||ads.example^\n";
  assert.equal(checkList(new Uint8Array([0x5b, 0xff, 0xfe]), "EasyList", null).reason, "not-utf8");
  assert.equal(checkList(enc("not a list"), "EasyList", null).reason, "bad-header");
  assert.equal(checkList(enc(body), "EasyPrivacy", null).reason, "wrong-title");
  assert.equal(checkList(enc(body), "EasyList", "202610150000").reason, "older");
  const same = checkList(enc(body), "EasyList", "202610141834");
  assert.equal(same.ok, true);
  assert.equal(same.same, true);
  const newer = checkList(enc("﻿" + body), "EasyList", "202610121919");
  assert.equal(newer.ok, true);
  assert.equal(newer.same, false);
  assert.equal(newer.header.version, "202610141834");
});

test("readBounded refuses a body over the limit, declared or streamed", async () => {
  const big = new Response(new Uint8Array(32), { headers: { "content-length": String(MAX_LIST_BYTES + 1) } });
  await assert.rejects(readBounded(big), /too-large/);
  const stream = new ReadableStream({
    start(c) { for (let i = 0; i < 5; i++) c.enqueue(new Uint8Array(10)); c.close(); },
  });
  await assert.rejects(readBounded(new Response(stream), 40), /too-large/);
  const ok = await readBounded(new Response(new Uint8Array([1, 2, 3])), 40);
  assert.deepEqual([...ok], [1, 2, 3]);
});

// The runtime recipe must rebuild the shipped engines byte for byte from the shipped inputs.
for (const variant of ["main", "debug"]) {
  test(`parity: ${variant} engine.bin = recipe(lists + update inputs from the app assets)`, () => {
    const i = info(variant);
    const inputs = i.update.inputs;
    const read = (name) => readFileSync(name.startsWith("update/extra") ? asset("debug", name) : asset("main", name), "utf8");
    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "uBlock filters"]);
    const texts = [...preparedSources(i.update.sources), read(inputs.uboSubset)];
    const composed = composeEngine(composeText(texts, inputs.extra ? read(inputs.extra) : null),
      read(inputs.resources), i.resourcesSha256);
    assert.equal(sha256(composed.bytes), i.engineSha256);
    assert.equal(sha256(readFileSync(asset(variant, "engine.bin"))), i.engineSha256);
    assert.equal(composed.networkFilters, i.networkFilters);
    assert.deepEqual(canaryFailures(composed.engine, i.update.canaries, Request), []);
  });

  test(`parity: ${variant} engine-strict.bin = recipe(lists + Fanboy's Annoyance + update inputs)`, () => {
    const i = info(variant).strict;
    assert.equal(i.mode, "strict");
    assert.equal(i.engineFile, "engine-strict.bin");
    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "Fanboy's Annoyance List", "uBlock filters"]);
    assert.ok(i.update.sources.every((s) => s.url.startsWith("https://easylist.to/easylist/") ||
      s.url === "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"));
    assert.notEqual(i.update.composition, info(variant).update.composition);
    assert.equal(i.update.fixtureSources?.length, variant === "debug" ? 4 : undefined);
    const inputs = i.update.inputs;
    const read = (name) => readFileSync(name.startsWith("update/extra") ? asset("debug", name) : asset("main", name), "utf8");
    const texts = [...preparedSources(i.update.sources), read(inputs.uboSubset)]; // with Fanboy's
    const composed = composeEngine(composeText(texts, inputs.extra ? read(inputs.extra) : null),
      read(inputs.resources), i.resourcesSha256);
    assert.equal(sha256(composed.bytes), i.engineSha256);
    assert.equal(sha256(readFileSync(asset(variant, "engine-strict.bin"))), i.engineSha256);
    assert.deepEqual(canaryFailures(composed.engine, i.update.canaries, Request), []);
  });
}

test("update plan: release fetches only HTTPS easylist.to and uBlock's list; debug adds localhost:8714 fixtures", () => {
  const release = info("main").update;
  assert.deepEqual(release.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "uBlock filters"]);
  for (const s of release.sources.slice(0, 2)) {
    assert.match(s.url, /^https:\/\/easylist\.to\/easylist\/[a-z]+\.txt$/);
    assert.equal(s.format, undefined);
    assert.equal(s.trusted, undefined);
  }
  assert.deepEqual(release.sources[2], { title: "uBlock filters", url: "https://ublockorigin.github.io/uAssets/filters/filters.min.txt",
    format: "ublock", trusted: true, excludeYouTube: true });
  assert.equal(release.fixtureSources, undefined);
  assert.equal(release.inputs.extra, null);
  const debug = info("debug").update;
  assert.deepEqual(debug.sources, release.sources);
  for (const s of debug.fixtureSources) assert.match(s.url, /^http:\/\/localhost:8714\/lists\/\{scenario\}\/[a-z-]+\.txt$/);
  assert.notEqual(debug.composition, release.composition);
});

test("a truncated list is refused by the rule-count bound; a list without ad rules by the canaries", () => {
  const i = info("main");
  const ubo = readFileSync(asset("main", i.update.inputs.uboSubset), "utf8");
  const resources = readFileSync(asset("main", i.update.inputs.resources), "utf8");
  const bundled = { networkFilters: i.networkFilters, cosmeticFilters: i.cosmeticFilters };
  const easylist = listText("easylist.txt").split("\n");
  const easyprivacy = listText("easyprivacy.txt");
  const truncated = composeEngine(composeText([easylist.slice(0, 2000).join("\n"), easyprivacy.split("\n").slice(0, 2000).join("\n"), ubo]),
    resources, i.resourcesSha256);
  assert.equal(countProblem(truncated, bundled), "too-few-rules");
  const gutted = composeEngine(composeText([easylist.filter((l) => !l.includes("googlesyndication")).join("\n"), easyprivacy, ubo]),
    resources, i.resourcesSha256);
  assert.equal(countProblem(gutted, bundled), null);
  assert.ok(canaryFailures(gutted.engine, i.update.canaries, Request).some((c) => c.url.includes("googlesyndication")));
  const everything = composeEngine(composeText([listText("easylist.txt") + "\n|http", easyprivacy, ubo]), resources, i.resourcesSha256);
  assert.ok(canaryFailures(everything.engine, i.update.canaries, Request).some((c) => c.expect === "allow"));
});

test("per-list canaries: a gutted EasyList is refused even when uBlock filters covers the URL", () => {
  const i = info("main");
  const ublock = sourceFiles.find((s) => s.title === "uBlock filters");
  const easylist = sourceFiles.find((s) => s.title === "EasyList");
  const gutted = prepareList(listText("easylist.txt").split("\n").filter((l) => !l.includes("googlesyndication")).join("\n"), easylist).text;
  const resources = readFileSync(asset("main", i.update.inputs.resources), "utf8");
  const ubo = readFileSync(asset("main", i.update.inputs.uboSubset), "utf8");
  const combined = composeEngine(composeText([gutted, prepareList(listText("easyprivacy.txt")).text,
    prepareList(listText(ublock.file), ublock).text, ubo]), resources, i.resourcesSha256);
  // The combined engine alone would accept it: uBlock redirects adsbygoogle.js.
  assert.deepEqual(canaryFailures(combined.engine, i.update.canaries, Request), []);
  assert.ok(listCanaryFailures(gutted, "EasyList", i.update.canaries, FiltersEngine, Request)
    .some((c) => c.url.includes("googlesyndication")));
  assert.deepEqual(listCanaryFailures(prepareList(listText("easylist.txt"), easylist).text, "EasyList",
    i.update.canaries, FiltersEngine, Request), []);
  assert.deepEqual(listCanaryFailures(prepareList(listText(ublock.file), ublock).text, "uBlock filters",
    i.update.canaries, FiltersEngine, Request), []);
});

test("stored records: format, composition, damage and app-shipped newer lists", () => {
  const i = info("main");
  const lists = i.lists.filter((l) => i.update.sources.some((s) => s.title === l.title))
    .map((l) => ({ title: l.title, version: "209901010000" }));
  const good = { schema: RECORD_SCHEMA, engineFormat: ENGINE_VERSION, composition: i.update.composition,
    sha256: "x", bytes: new Uint8Array(4), lists, popup: "||ads.example^$subdocument", popupSha256: "y" };
  assert.equal(recordProblem(good, i, ENGINE_VERSION), null);
  // BUG-113: a record without its pop-up rules (or with oversized ones) is not used.
  assert.equal(recordProblem({ ...good, popup: undefined }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem({ ...good, popupSha256: undefined }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem({ ...good, popup: "x".repeat(1024 * 1024 + 1) }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem(null, i, ENGINE_VERSION), "missing");
  assert.equal(recordProblem({ ...good, schema: 0 }, i, ENGINE_VERSION), "schema");
  assert.equal(recordProblem({ ...good, engineFormat: ENGINE_VERSION - 1 }, i, ENGINE_VERSION), "format");
  assert.equal(recordProblem({ ...good, composition: "other" }, i, ENGINE_VERSION), "composition");
  assert.equal(recordProblem({ ...good, bytes: [1, 2] }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem({ ...good, lists: lists.slice(0, 2) }, i, ENGINE_VERSION), "damaged");
  const older = lists.map((l) => ({ ...l, version: "202001010000" }));
  assert.equal(recordProblem({ ...good, lists: older }, i, ENGINE_VERSION), "bundled-newer");
});

test("use previous lists: earlier download, else bundled; twice returns; the bundled choice is stored", () => {
  const ok = (record) => record?.ok === true;
  const a = { ok: true, id: "a" };
  const b = { ok: true, id: "b" };
  const bad = { ok: false };
  let plan = revertPlan({ current: b, previous: a }, ok);
  assert.equal(plan.record, a);
  assert.deepEqual(plan.next, { current: a, previous: b });
  plan = revertPlan(plan.next, ok);
  assert.equal(plan.record, b);
  assert.deepEqual(plan.next, { current: b, previous: a });
  // One download: the bundled lists, recorded so a restart keeps them; then back again.
  plan = revertPlan({ current: b, previous: null }, ok);
  assert.equal(plan.record, null);
  assert.ok(choseBundled(plan.next.current));
  assert.equal(plan.next.current.choice, BUNDLED_CHOICE);
  assert.equal(plan.next.previous, b);
  plan = revertPlan(plan.next, ok);
  assert.equal(plan.record, b);
  assert.deepEqual(plan.next, { current: b, previous: null });
  // An unusable earlier download falls back to the bundled lists.
  assert.equal(revertPlan({ current: b, previous: bad }, ok).record, null);
  // Nothing to go back to: unusable or missing active download, or nothing stored.
  assert.equal(revertPlan({ current: bad, previous: a }, ok), null);
  assert.equal(revertPlan({ current: { choice: BUNDLED_CHOICE }, previous: bad }, ok), null);
  assert.equal(revertPlan({}, ok), null);
  assert.equal(revertPlan(undefined, ok), null);
});

test("Strict fixture marker (StrictModeTest): only the Strict engine blocks it; ads stay blocked in both", () => {
  const engine = (file) => FiltersEngine.deserialize(new Uint8Array(readFileSync(asset("debug", file))));
  const balanced = engine("engine.bin");
  const strict = engine("engine-strict.bin");
  const request = (path) => Request.fromRawDetails({ url: `http://127.0.0.1:8712${path}`,
    sourceUrl: "http://localhost:8714/marker.html", type: "image" });
  const marker = request("/strict/1-popupally-pro-code.js/photo.gif?run=t&case=fu-strict");
  assert.equal(balanced.match(marker).match, false);
  assert.equal(strict.match(marker).match, true);
  assert.equal(strict.match(request("/ok/photo.gif?run=t&case=fu-ok")).match, false);
  const ad = request("/ads/pixel.gif?run=t&case=fu-ad");
  assert.equal(balanced.match(ad).match, true);
  assert.equal(strict.match(ad).match, true);
});

test("oldest list time covers only the updatable lists", () => {
  const i = info("main");
  const t = oldestListTime(i.lists, i.update.sources);
  const updatable = i.lists.filter((l) => i.update.sources.some((s) => s.title === l.title));
  assert.equal(updatable.length, 3);
  assert.equal(t, Math.min(...updatable.map((l) => versionTime(l.version))));
});
