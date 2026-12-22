// YouTube regression check (Layer 1): part of `npm test`, offline, no network.
// Cases: youtube-cases.json. Checker: youtube-regression.mjs. Scriptlet sandbox:
// youtube-scriptlets-offline.mjs. Fixture: fixtures/youtube-player-response.json.
import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import vm from "node:vm";
import { bundledSet, cachedSet, DEFAULT_CACHE, evaluate, loadCases, summaryLines } from "./youtube-regression.mjs";
import { fixtureFetch, fixtureXhr, pageContext, plain, runScripts, scriptFor } from "./youtube-scriptlets-offline.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const cases = loadCases();
const bundled = bundledSet();
const fixtureText = readFileSync(join(here, "fixtures", "youtube-player-response.json"), "utf8");
const fixture = JSON.parse(fixtureText);
const AD_FIELDS = ["adPlacements", "playerAds", "adSlots"];
const VIDEO_FIELDS = ["playabilityStatus", "streamingData", "videoDetails", "playbackTracking", "microformat"];
const rule = (id) => cases.cosmetic.find((c) => c.id === id).rule;

function assertPasses(report) {
  assert.equal(report.failed, 0, summaryLines(report).join("\n"));
}

test("cases: every covered case names its bundled list and exact rule; uBO cases name their origin", () => {
  for (const c of [...cases.network, ...cases.cosmetic]) {
    if (c.expect === "allow") {
      assert.equal(c.rule, undefined, `${c.id}: an allow case has no source rule`);
      continue;
    }
    assert.ok(["EasyList", "EasyPrivacy", "uBlock filters (YouTube subset)"].includes(c.list), `${c.id}: list`);
    assert.equal(typeof c.rule, "string", `${c.id}: rule`);
    if (c.list.startsWith("uBlock")) assert.match(c.origin || "", /^[\w-]+\.txt:\d+$/, `${c.id}: origin`);
  }
  assert.match(cases.pages.mobile, /^https:\/\/m\.youtube\.com\/watch\?v=/);
  assert.match(cases.pages.desktop, /^https:\/\/www\.youtube\.com\/watch\?v=/);
  const kinds = new Set(cases.network.map((c) => c.expect));
  assert.ok(kinds.has("block") && kinds.has("allow"));
  assert.ok(cases.cosmetic.some((c) => c.kind === "scriptlet") && cases.cosmetic.some((c) => c.kind === "hide"));
});

test("bundled baseline: shipped engine.bin covers every YouTube case, by the rule each case names", () => {
  const report = evaluate(bundled, cases);
  assertPasses(report);
  assert.equal(report.total, cases.network.length + cases.cosmetic.length);
});

test("cached lists: current EasyList/EasyPrivacy keep every YouTube case covered", (t) => {
  const cached = cachedSet(DEFAULT_CACHE);
  if (!cached) {
    t.skip(`NOT RUN: no cached lists in ${DEFAULT_CACHE} (tools\\canary\\Update-ListCache.ps1 fills it)`);
    return;
  }
  const report = evaluate(cached, cases);
  for (const line of summaryLines(report)) t.diagnostic(line);
  assertPasses(report);
});

test("a list update that drops coverage fails and names the case and its lost rule", () => {
  const dir = mkdtempSync(join(tmpdir(), "vh-yt-cases-"));
  try {
    const easylist = readFileSync(join(here, "lists", "easylist.txt"), "utf8").split("\n")
      .filter((line) => line.replace(/\r$/, "") !== "||youtube.com/pagead/" &&
        line.replace(/\r$/, "") !== "m.youtube.com##lazy-list > ad-slot-renderer")
      .concat("||googlevideo.com/videoplayback^$xmlhttprequest").join("\n");
    writeFileSync(join(dir, "easylist.txt"), easylist);
    writeFileSync(join(dir, "easyprivacy.txt"), readFileSync(join(here, "lists", "easyprivacy.txt")));
    const report = evaluate(cachedSet(dir), cases);
    const failed = Object.fromEntries(report.results.filter((r) => !r.ok).map((r) => [r.id, r.problem]));
    assert.deepEqual(Object.keys(failed).sort(),
      ["hide-lazy-list-ad-slot", "pagead-adview", "pagead-desktop", "video-segment-desktop", "video-segment-mobile"]);
    assert.match(failed["pagead-adview"], /lost coverage.*EasyList: \|\|youtube\.com\/pagead\//);
    assert.match(failed["hide-lazy-list-ad-slot"], /lost coverage.*lazy-list > ad-slot-renderer/);
    assert.match(failed["video-segment-mobile"], /YouTube request now blocked by \|\|googlevideo\.com/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test("BUG-121: a list's own replacement hiding rule counts, only when present, and never for the bundled set", () => {
  const c = cases.cosmetic.find((x) => x.id === "hide-rich-item-ad-slot");
  const easylist = readFileSync(join(here, "lists", "easylist.txt"), "utf8").split(/\r?\n/);
  assert.ok(easylist.includes(c.rule));
  const run = (change, name) => {
    const dir = mkdtempSync(join(tmpdir(), "vh-yt-cases-"));
    try {
      writeFileSync(join(dir, "easylist.txt"), easylist.flatMap((line) => line === c.rule ? change : [line]).join("\n"));
      writeFileSync(join(dir, "easyprivacy.txt"), readFileSync(join(here, "lists", "easyprivacy.txt")));
      const report = evaluate({ ...cachedSet(dir), name }, { ...cases, network: [], cosmetic: [c] });
      return { failed: report.failed, ...report.results[0] };
    } finally {
      rmSync(dir, { recursive: true, force: true });
    }
  };
  const replaced = run([c.replacement], "cached");
  assert.equal(replaced.failed, 0, replaced.problem);
  assert.match(replaced.drift, /replacement rule/);
  assert.equal(run([c.replacement], "bundled").failed, 1);
  const removed = run([], "cached");
  assert.equal(removed.failed, 1);
  assert.match(removed.problem, /lost coverage/);
});

test("GAP-SH-1: the uBO $method rule is in our list but the engine cannot load it", () => {
  const r = evaluate(bundled, cases).results.find((x) => x.id === "ubo-stale-videoplayback");
  assert.equal(r.ok, true, r.problem);
  assert.equal(r.actual, "allow");
});

function assertStripped(result, label) {
  for (const f of AD_FIELDS) assert.equal(result[f], undefined, `${label}: ${f} still present`);
  for (const f of VIDEO_FIELDS) assert.deepEqual(result[f], fixture[f], `${label}: ${f} changed`);
}

test("offline: json-prune strips ad fields from JSON.parse on m.youtube.com, video fields intact", () => {
  const context = pageContext(cases.pages.mobile);
  assert.deepEqual(runScripts(context, [scriptFor(bundled.engine, rule("scriptlet-json-prune-mobile"))]), []);
  context.fixtureText = fixtureText;
  assertStripped(plain(context, "JSON.parse(fixtureText)"), "json-prune");
  assert.deepEqual(plain(context, 'JSON.parse(\'{"videoDetails":{"videoId":"x"}}\')'), { videoDetails: { videoId: "x" } });
});

test("offline: set scriptlets strip ad fields from ytInitialPlayerResponse, video fields intact", () => {
  const context = pageContext(cases.pages.mobile);
  const scripts = ["scriptlet-set-playerAds", "scriptlet-set-adPlacements", "scriptlet-set-adSlots"]
    .map((id) => scriptFor(bundled.engine, rule(id)));
  assert.deepEqual(runScripts(context, scripts), []);
  context.fixtureText = fixtureText;
  vm.runInContext("window.ytInitialPlayerResponse = JSON.parse(fixtureText);", context);
  assertStripped(plain(context, "window.ytInitialPlayerResponse"), "set");
});

test("offline: json-prune-fetch-response prunes /player? responses only", async () => {
  const seen = [];
  const context = pageContext(cases.pages.desktop, { fetch: fixtureFetch(fixtureText, seen) });
  assert.deepEqual(runScripts(context, [scriptFor(bundled.engine, rule("scriptlet-prune-fetch-player"))]), []);
  const call = (url) => vm.runInContext(`fetch(${JSON.stringify(url)}).then((r) => r.text())`, context).then(JSON.parse);
  const player = await call("https://www.youtube.com/youtubei/v1/player?prettyPrint=false");
  assert.equal(player.adPlacements, undefined);
  assert.equal(player.adSlots, undefined);
  for (const f of VIDEO_FIELDS) assert.deepEqual(player[f], fixture[f], `fetch: ${f} changed`);
  assert.deepEqual(await call("https://www.youtube.com/youtubei/v1/next?prettyPrint=false"), fixture);
  assert.equal(seen.length, 2);
});

test("offline: json-prune-xhr-response prunes /player XHR responses, video fields intact", async () => {
  const context = pageContext(cases.pages.desktop, { XMLHttpRequest: fixtureXhr(fixtureText) });
  assert.deepEqual(runScripts(context, [scriptFor(bundled.engine, rule("scriptlet-prune-xhr-player"))]), []);
  const text = await vm.runInContext(`new Promise((resolve) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", "https://www.youtube.com/youtubei/v1/player");
    xhr.onload = () => resolve(xhr.responseText);
    xhr.send();
  })`, context);
  const player = JSON.parse(text);
  assert.equal(player.adPlacements, undefined);
  assert.equal(player.adSlots, undefined);
  for (const f of VIDEO_FIELDS) assert.deepEqual(player[f], fixture[f], `xhr: ${f} changed`);
});

test("fixture is sanitized: fake IDs and .invalid hosts only", () => {
  const urls = fixtureText.match(/https?:\/\/[^"\s]+/g) || [];
  assert.ok(urls.length > 0);
  for (const u of urls) assert.match(new URL(u).hostname, /\.invalid$/, u);
  assert.equal(fixture.videoDetails.videoId, "FIXTURE0000");
});
