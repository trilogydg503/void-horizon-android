"""Horizon Shield parity with desktop BUG-142/143 (owner request 2026-12-01: "the newer VOID HORIZON
shield with the ublock filters in").

- uBlock filters (ublockorigin.github.io filters.min.txt, GPL-3.0) is bundled in Balanced and Strict
  and updated in the app like EasyList. Its version is its `! Last modified:` time in UTC.
- One list-text recipe (src/list-text.js) for the build and the in-app updater: uBO `!#if` blocks
  resolved for Gecko on a phone, HTML-filtering rules left out, EasyList-style `#?#` procedural rules
  rewritten to `##` (BUG-142), scriptlet arguments percent-encoded (never pasted into code raw),
  `trusted-` scriptlets only from uBO's own lists, and YouTube rules only from the YouTube subset.
- List scriptlets run on every site except the YouTube family, which stays under "Remove YouTube
  video ads"; they are registered for a site when its page is requested, before it loads.
New files (src/list-text.js, list-text.test.mjs, fixtures, tests) are written separately."""
from patch_support import apply

apply([
    ("tools/shield/update-lists.ps1", [
        ('''    @{ file = "fanboy-annoyance.txt"; url = "https://easylist.to/easylist/fanboy-annoyance.txt"; mode = "strict" }
)''', '''    @{ file = "fanboy-annoyance.txt"; url = "https://easylist.to/easylist/fanboy-annoyance.txt"; mode = "strict" },
    # Owner request 2026-12-01 (desktop BUG-143 parity): Balanced and Strict; uBO header format.
    @{ file = "ublock-filters.txt"; url = "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"; format = "ublock" }
)'''),
        ('''    $versionLine = $head | Select-String "^! Version: (.+)$" | Select-Object -First 1
    if (-not $titleLine -or -not $versionLine) { Remove-Item $tmp; throw "$($l.file): not an Adblock list header" }
    Move-Item -Force $tmp $target''', '''    if ($l.format -eq "ublock") {
        # uBlock filters: `! Title:` first, no `! Version:`; the version is `! Last modified:` in UTC.
        $modified = $head | Select-String "^! Last modified: (.+)$" | Select-Object -First 1
        if (-not $titleLine -or -not $modified -or ($head[0] -notmatch "^! Title: ")) { Remove-Item $tmp; throw "$($l.file): not a uBlock list header" }
        $when = $modified.Matches[0].Groups[1].Value.Trim()
        if ($when -notmatch "^(?:[A-Z][a-z]{2}, )?(\\d{1,2} [A-Z][a-z]{2} \\d{4} \\d{2}:\\d{2})(?::\\d{2})? (?:\\+0000|UTC|GMT)$") {
            Remove-Item $tmp; throw "$($l.file): Last modified is not a UTC time: $when"
        }
        $stamp = [datetime]::ParseExact($Matches[1], "d MMM yyyy HH:mm", [Globalization.CultureInfo]::InvariantCulture)
        $versionValue = $stamp.ToString("yyyyMMddHHmm")
    } else {
        $versionLine = $head | Select-String "^! Version: (.+)$" | Select-Object -First 1
        if (-not $titleLine -or -not $versionLine) { Remove-Item $tmp; throw "$($l.file): not an Adblock list header" }
        $versionValue = $versionLine.Matches[0].Groups[1].Value
    }
    Move-Item -Force $tmp $target'''),
        ('''    Write-Output ("{0,-16} {1} -> {2}  sha256 {3}" -f $l.file, $prevVersion, $versionLine.Matches[0].Groups[1].Value, $sha)
    $entry = [ordered]@{
        file = $l.file
        title = $titleLine.Matches[0].Groups[1].Value
        url = $l.url
        version = $versionLine.Matches[0].Groups[1].Value
        sha256 = $sha
        fetched = (Get-Date -Format "yyyy-MM-dd")
        license = "Dual licensed GPL-3.0-or-later / CC BY-SA 3.0 or later (https://easylist.to/pages/licence.html)"
        attribution = "The EasyList authors (https://easylist.to/)"
    }
    if ($l.mode) { $entry.mode = $l.mode }''', '''    Write-Output ("{0,-16} {1} -> {2}  sha256 {3}" -f $l.file, $prevVersion, $versionValue, $sha)
    $entry = [ordered]@{
        file = $l.file
        title = $titleLine.Matches[0].Groups[1].Value
        url = $l.url
        version = $versionValue
        sha256 = $sha
        fetched = (Get-Date -Format "yyyy-MM-dd")
        license = "Dual licensed GPL-3.0-or-later / CC BY-SA 3.0 or later (https://easylist.to/pages/licence.html)"
        attribution = "The EasyList authors (https://easylist.to/)"
    }
    if ($l.format -eq "ublock") {
        $entry.license = "GPL-3.0 (https://github.com/uBlockOrigin/uAssets/blob/master/LICENSE)"
        $entry.attribution = "Raymond Hill and the uBlock Origin / uAssets contributors"
        # uBO's own list: trusted scriptlets allowed; its YouTube rules come from the YouTube subset.
        $entry.format = "ublock"
        $entry.trusted = $true
        $entry.excludeYouTube = $true
    }
    if ($l.mode) { $entry.mode = $l.mode }'''),
    ]),
    ("tools/shield/src/list-update.js", [
        ('''/** Reads `! Title`, `! Version` (12 digits) and `! Expires` from an Adblock-format header. */
export function parseHeader(text) {
  const lines = text.slice(0, 8192).split(/\\r?\\n/).slice(0, 40);
  if (!/^\\[Adblock Plus \\d+(\\.\\d+)?\\]$/.test((lines[0] || "").trim())) return null;
  let title = null, version = null, expiresHours = null;
  for (const raw of lines) {
    const line = raw.trim();
    let m;
    if (title === null && (m = /^! Title: (.{1,100})$/.exec(line))) title = m[1].trim();
    else if (version === null && (m = /^! Version: (\\d{12})$/.exec(line))) version = m[1];
    else if (expiresHours === null && (m = /^! Expires: (\\d{1,3}) (day|days|hour|hours)\\b/i.exec(line))) {
      expiresHours = Number(m[1]) * (m[2].toLowerCase().startsWith("day") ? 24 : 1);
    }
  }
  if (!title || !version) return null;
  return { title, version, expiresHours };
}''', '''const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
/** `[Sat, ]28 Nov 2026 16:29[:06] (+0000|UTC|GMT)`, as desktop's list-format.ts. */
const MODIFIED = /^(?:[A-Z][a-z]{2}, )?(\\d{1,2}) ([A-Z][a-z]{2}) (\\d{4}) (\\d{2}):(\\d{2})(?::\\d{2})? (?:\\+0000|UTC|GMT)$/;

/** `! Last modified:` → the list's 12-digit version (UTC), or null. */
export function modifiedVersion(value) {
  const m = MODIFIED.exec(value || "");
  if (!m) return null;
  const month = MONTHS.indexOf(m[2]) + 1;
  if (month === 0) return null;
  const version = `${m[3]}${String(month).padStart(2, "0")}${m[1].padStart(2, "0")}${m[4]}${m[5]}`;
  return Number.isNaN(versionTime(version)) ? null : version;
}

/**
 * Reads a list header. `adblock-plus` (EasyList family): first line `[Adblock Plus …]` and a 12-digit
 * `! Version:`. `ublock` (uBlock filters): first line `! Title: …`, version = `! Last modified:` in UTC.
 * Both may have `! Expires:`. Returns { title, version, expiresHours, format } or null.
 */
export function parseHeader(text) {
  const lines = text.slice(0, 8192).split(/\\r?\\n/).slice(0, 40);
  const first = (lines[0] || "").trim();
  const format = /^\\[Adblock Plus \\d+(\\.\\d+)?\\]$/.test(first) ? "adblock-plus" : first.startsWith("! Title: ") ? "ublock" : null;
  if (!format) return null;
  let title = null, version = null, modified = null, expiresHours = null;
  for (const raw of lines) {
    const line = raw.trim();
    let m;
    if (title === null && (m = /^! Title: (.{1,100})$/.exec(line))) title = m[1].trim();
    else if (version === null && (m = /^! Version: (\\d{12})$/.exec(line))) version = m[1];
    else if (modified === null && (m = /^! Last modified: (.{1,60})$/.exec(line))) modified = m[1].trim();
    else if (expiresHours === null && (m = /^! Expires: (\\d{1,3}) (day|days|hour|hours)\\b/i.exec(line))) {
      expiresHours = Number(m[1]) * (m[2].toLowerCase().startsWith("day") ? 24 : 1);
    }
  }
  if (format === "ublock" && version === null) version = modifiedVersion(modified);
  if (!title || !version) return null;
  return { title, version, expiresHours, format };
}'''),
        ('''export function checkList(bytes, expectedTitle, activeVersion) {
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes).replace(/^﻿/, "");
  } catch { return { ok: false, reason: "not-utf8" }; }
  const header = parseHeader(text);
  if (!header) return { ok: false, reason: "bad-header" };''', '''export function checkList(bytes, expectedTitle, activeVersion, expectedFormat = "adblock-plus") {
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes).replace(/^﻿/, "");
  } catch { return { ok: false, reason: "not-utf8" }; }
  const header = parseHeader(text);
  if (!header) return { ok: false, reason: "bad-header" };
  // A list keeps its header format: an EasyList file without `! Version:` is never dated another way.
  if (header.format !== expectedFormat) return { ok: false, reason: "bad-header" };'''),
    ]),
    ("tools/shield/src/update-worker.js", [
        ('''import { canaryFailures, checkList, countProblem, MAX_ENGINE_BYTES, stripUntrusted } from "./list-update.js";''',
         '''import { canaryFailures, checkList, countProblem, MAX_ENGINE_BYTES } from "./list-update.js";
import { prepareList } from "./list-text.js";'''),
        ('''    const result = checkList(new Uint8Array(list.buffer), list.title, list.active);''',
         '''    const result = checkList(new Uint8Array(list.buffer), list.title, list.active, list.format);'''),
        ('''  let removed = 0;
  const texts = checked.map((c) => {
    const stripped = stripUntrusted(c.text);
    removed += stripped.removed;
    return stripped.text;
  });''', '''  // The build's recipe (list-text.js); options come from the bundled engine-info, never from a list.
  let removed = 0;
  let texts;
  try {
    texts = checked.map((c, i) => {
      const prepared = prepareList(c.text, job.lists[i].prep || {});
      removed += prepared.stats.trusted;
      return prepared.text;
    });
  } catch {
    return { ok: false, reason: "parse" };
  }'''),
    ]),
    ("tools/shield/src/updates.js", [
        ('''          lists.push({ title: source.title, buffer: bytes.buffer,
            active: baseline.find((l) => l.title === source.title)?.version || null });''',
         '''          lists.push({ title: source.title, buffer: bytes.buffer,
            active: baseline.find((l) => l.title === source.title)?.version || null,
            format: source.format || "adblock-plus",
            prep: { trusted: source.trusted === true, excludeYouTube: source.excludeYouTube === true } });'''),
    ]),
    ("tools/shield/build.mjs", [
        ('''import { composeEngine, composeText, ENGINE_CONFIG } from "./src/engine-compose.js";''',
         '''import { composeEngine, composeText, ENGINE_CONFIG } from "./src/engine-compose.js";
import { LIST_RECIPE, prepareList } from "./src/list-text.js";'''),
        ('''    resources: texts.get("resources.json"),''', '''    // Already prepared by youtube-subset.mjs; list-text.js must not encode its arguments twice.
    prepared: true,
    resources: texts.get("resources.json"),'''),
        ('''    list: { title: "uBlock filters (YouTube subset)",
      version: `uAssets ${meta.filters.commit.slice(0, 12)} · resources ${meta.release}`,
      sha256: sha256(Buffer.from(text)), text, scriptlets: true },''', '''    list: { title: "uBlock filters (YouTube subset)",
      version: `uAssets ${meta.filters.commit.slice(0, 12)} · resources ${meta.release}`,
      sha256: sha256(Buffer.from(text)), text, scriptlets: true, prepared: true },'''),
        ('''function updatePlan(lists, extraText, ubo, fixtureSources) {
  const composition = sha256(Buffer.from(JSON.stringify({
    engineFormat: ENGINE_VERSION, config: ENGINE_CONFIG, order: lists.map((l) => l.title),''', '''/** How the updater treats a downloaded list (format and list-text options), from SOURCES.json only. */
const sourceOptions = (l) => ({ ...(l.format ? { format: l.format } : {}), ...(l.trusted ? { trusted: true } : {}),
  ...(l.excludeYouTube ? { excludeYouTube: true } : {}) });

function updatePlan(lists, extraText, ubo, fixtureSources) {
  const composition = sha256(Buffer.from(JSON.stringify({
    engineFormat: ENGINE_VERSION, config: ENGINE_CONFIG, recipe: LIST_RECIPE, order: lists.map((l) => l.title),'''),
        ('''    sources: lists.filter((l) => l.url).map((l) => ({ title: l.title, url: l.url })),''',
         '''    sources: lists.filter((l) => l.url).map((l) => ({ title: l.title, url: l.url, ...sourceOptions(l) })),'''),
        ('''  const composed = composeEngine(composeText(lists.map((l) => l.text), extraText), ubo.resources, ubo.resourcesSha256);''',
         '''  const texts = lists.map((l) => (l.prepared ? l.text : prepareList(l.text, l).text));
  const composed = composeEngine(composeText(texts, extraText), ubo.resources, ubo.resourcesSha256);'''),
        ('''      const set = lists.filter(l => l.title === (bits === "10" ? "EasyList" : "EasyPrivacy") ||
        (mode === "strict" && l.mode === "strict"));''', '''      // uBlock filters is in every Balanced and Strict set (owner request 2026-12-01); not a choice.
      const set = lists.filter(l => l.title === (bits === "10" ? "EasyList" : "EasyPrivacy") ||
        l.title === "uBlock filters" || (mode === "strict" && l.mode === "strict"));'''),
        ('''const fixtureSources = (set) => set.map((l) => ({ title: l.title, url: `http://localhost:8714/lists/{scenario}/${l.file}` }));''',
         '''const fixtureSources = (set) => set.map((l) => ({ title: l.title, url: `http://localhost:8714/lists/{scenario}/${l.file}`,
  ...sourceOptions(l) }));'''),
        ('''  buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...balancedLists, ubo.list], null, ubo, YOUTUBE_HOSTS),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube", [...strictLists, ubo.list],
    null, ubo, YOUTUBE_HOSTS));''', '''  buildEngine("EasyList + EasyPrivacy + uBlock filters + uBlock YouTube", [...balancedLists, ubo.list], null, ubo, YOUTUBE_HOSTS),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock filters + uBlock YouTube", [...strictLists, ubo.list],
    null, ubo, YOUTUBE_HOSTS));'''),
        ('''  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...balancedLists, ubo.list],
    debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], fixtureSources(balancedLists)),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube + debug fixture rules",''',
         '''  buildEngine("EasyList + EasyPrivacy + uBlock filters + uBlock YouTube + debug fixture rules", [...balancedLists, ubo.list],
    debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], fixtureSources(balancedLists)),
  buildEngine("EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock filters + uBlock YouTube + debug fixture rules",'''),
    ]),
    ("tools/shield/src/background.js", [
        ('''import { DEFAULT_YOUTUBE_ADS, scriptletHostsFor, youtubeAdsSetting } from "./youtube-ads.js";
''', '''import { DEFAULT_YOUTUBE_ADS, scriptletHostsFor, youtubeAdsSetting } from "./youtube-ads.js";
import { isYouTubeHost } from "../youtube-subset.mjs";
'''),
        ('''browser.tabs.onRemoved.addListener(id => { policy.pages.delete(id); inspection.stop(id); });''',
         '''browser.tabs.onRemoved.addListener(id => {
  policy.pages.delete(id);
  inspection.stop(id);
  // Private browsing leaves no site list behind: the last private tab drops its scriptlet registrations.
  if (![...policy.pages.values()].some((p) => p.private)) clearSiteScriptlets((key) => key.startsWith(PRIVATE_STORE));
});'''),
        ('''    }
    return response;
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);''', '''    }
    if (details.type === "main_frame" && !response.cancel && !response.redirectUrl) {
      // List scriptlets for this site, registered before the request continues (before its document).
      await siteScriptlets(blocker, details, page);
    }
    return response;
  },
  { urls: ["<all_urls>"] },
  ["blocking"]
);'''),
        ('''function refreshScriptlets(blocker, hosts) {
  scriptletQueue = scriptletQueue.then(async () => {''', '''// List scriptlets on every other site (desktop BUG-143 parity; uBlock filters, EasyPrivacy …): the
// main-frame request of a page registers that host's scriptlets as a document_start MAIN-world script
// before it continues, so they run before the page's own scripts. Top frame only, as on desktop. The
// YouTube family and the static hosts above never get them here ("Remove YouTube video ads" decides).
// Off sites get none. Kept per host and store (normal/private) for the last SITE_LIMIT sites; any
// engine, Off-site or YouTube-setting change starts over.
const SITE_LIMIT = 64;
const REGISTER_TIMEOUT_MS = 2_000;
const PRIVATE_STORE = "firefox-private";
const siteRegistrations = new Map(); // `${store}|${host}` -> Promise<handle | null>

function clearSiteScriptlets(which = () => true) {
  for (const [key, pending] of [...siteRegistrations]) {
    if (!which(key)) continue;
    siteRegistrations.delete(key);
    pending.then((handle) => handle?.unregister().catch(() => {}));
  }
}

function siteScriptlets(blocker, details, page) {
  let host;
  try { host = new URL(details.url).hostname; } catch { return null; }
  if (!host || isYouTubeHost(host) || (current?.info.scriptletHosts || []).includes(host) || policy.disabled(page)) return null;
  const store = details.incognito ? PRIVATE_STORE : "firefox-default";
  const key = `${store}|${host}`;
  let pending = siteRegistrations.get(key);
  if (pending) {
    siteRegistrations.delete(key); // most recently used last
  } else {
    const code = scriptletCode(blocker, host);
    pending = code === null ? Promise.resolve(null)
      : browser.contentScripts.register({ matches: [`*://${host}/*`], js: [{ code }], runAt: "document_start",
        allFrames: false, matchAboutBlank: false, world: "MAIN", cookieStoreId: store }).catch(() => null);
  }
  siteRegistrations.set(key, pending);
  while (siteRegistrations.size > SITE_LIMIT) {
    const [oldest] = siteRegistrations.keys();
    clearSiteScriptlets((k) => k === oldest);
  }
  return Promise.race([pending, new Promise((resolve) => setTimeout(resolve, REGISTER_TIMEOUT_MS))]);
}

function refreshScriptlets(blocker, hosts) {
  clearSiteScriptlets();
  scriptletQueue = scriptletQueue.then(async () => {'''),
    ]),
    ("tools/fixtures/list_update_server.py", [
        ('''import argparse
''', '''import argparse
from datetime import datetime, timezone
'''),
        ('''FILES = {"easylist.txt", "easyprivacy.txt", "fanboy-annoyance.txt"}  # the last: Strict updates
''', '''# fanboy-annoyance.txt: Strict updates. ublock-filters.txt: uBO header, version from `! Last modified:`.
FILES = {"easylist.txt", "easyprivacy.txt", "fanboy-annoyance.txt", "ublock-filters.txt"}
'''),
        ('''def with_version(text, version):
    return re.sub(''', '''def with_version(text, version):
    if text.startswith("! Title: "):
        try:
            when = datetime.strptime(version, "%Y%m%d%H%M").replace(tzinfo=timezone.utc)
        except ValueError:
            return text
        stamp = when.strftime("%a, %d %b %Y %H:%M:%S +0000")
        return re.sub(r"^! Last modified: .*$", f"! Last modified: {stamp}", text, count=1, flags=re.M)
    return re.sub('''),
    ]),
    ("tools/shield/lists/debug-fixture-test.txt", [
        ('''localhost##+js(json-prune, playerResponse.adPlacements)
''', '''localhost##+js(json-prune, playerResponse.adPlacements)
! Site scriptlets (desktop BUG-143 parity): 127.0.0.1 is not a static scriptlet host (/site-scriptlet.html)
127.0.0.1##+js(set, vhSiteScriptlet, true)
'''),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ('''        appearance = appearance_response(p)
        if appearance is not None:
            return self.send(*appearance)
''', '''        appearance = appearance_response(p)
        if appearance is not None:
            return self.send(*appearance)

        from site_scriptlet_fixtures import response as site_scriptlet_response
        site_scriptlet = site_scriptlet_response(p)
        if site_scriptlet is not None:
            return self.send(*site_scriptlet)
'''),
    ]),
    ("tools/shield/test.mjs", [
        ('''import { selectRule, YOUTUBE_HOSTS } from "./youtube-subset.mjs";
''', '''import { selectRule, YOUTUBE_HOSTS } from "./youtube-subset.mjs";
import { parse } from "tldts-experimental";
import { composeEngine, composeText } from "./src/engine-compose.js";
import { prepareList } from "./src/list-text.js";
'''),
        ('''test("BUG-005: scriptlets stay on YouTube (no other site, no generic)", () => {
  assert.equal(scriptsFor(release, "example.com", "example.com"), "");
  assert.equal(scriptsFor(release, "www.google.com", "google.com"), "");
  assert.equal(scriptsFor(release, "localhost", "localhost"), "");
});''', '''test("BUG-005: no generic scriptlets; release has none on unlisted sites", () => {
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
  const rule = listFile("ublock-filters.txt").split("\\n").map((l) => l.trim())
    .find((l) => /^[a-z0-9-]+\\.(?:com|net|org)##\\+js\\((?:nowoif|set-constant|set|abort-on-property-read|aopr)[,)]/.test(l) &&
      !/youtube/.test(l));
  assert.ok(rule, "no single-site uBlock scriptlet rule found");
  const host = rule.slice(0, rule.indexOf("##"));
  const { hostname, domain } = siteOf(host);
  assert.notEqual(scriptsFor(release, hostname, domain), "", rule);
});

test("procedural: an EasyList #?# rule is kept for its site (desktop BUG-142 parity)", () => {
  const rule = listFile("easylist.txt").split("\\n").map((l) => l.trim())
    .find((l) => /^[a-z0-9-]+\\.[a-z]{2,}#\\?#.+:has-text\\(/.test(l));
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
});'''),
    ]),
    ("tools/shield/list-selection.test.mjs", [
        ('''        const titles = [easylist && 'EasyList',easyprivacy && 'EasyPrivacy',
          mode === 'strict' && "Fanboy's Annoyance List"].filter(Boolean);''',
         '''        // uBlock filters is in every set (owner request 2026-12-01), never a choice.
        const titles = [easylist && 'EasyList',easyprivacy && 'EasyPrivacy',
          mode === 'strict' && "Fanboy's Annoyance List", 'uBlock filters'].filter(Boolean);'''),
        ('''import { loadStartupEngine, ListUpdater } from './src/updates.js';
''', '''import { loadStartupEngine, ListUpdater } from './src/updates.js';

// uBlock filters also blocks adsbygoogle.js (with a redirect), so "EasyList is out" is probed with a
// host that only EasyList names.
const otherLists = ['easyprivacy.txt', 'fanboy-annoyance.txt', 'ublock-filters.txt']
  .map(f => readFileSync('./lists/' + f, 'utf8')).join('\\n');
const easylistOnly = readFileSync('./lists/easylist.txt', 'utf8').split('\\n').map(l => l.trim())
  .map(l => /^\\|\\|([a-z0-9.-]+\\.[a-z]{2,})\\^$/.exec(l)?.[1]).find(h => h && !otherLists.includes(h));
'''),
        ('''        assert.equal(blocked('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'),easylist);''',
         '''        assert.ok(easylistOnly);
        assert.equal(blocked(`https://${easylistOnly}/ad.js`),easylist);'''),
    ]),
    ("tools/shield/youtube-regression.mjs", [
        ('''import { canaryFailures, checkList, stripUntrusted } from "./src/list-update.js";''',
         '''import { canaryFailures, checkList } from "./src/list-update.js";
import { prepareList } from "./src/list-text.js";'''),
        ('''/** The shipped engine and the committed list texts it was built from. */
export function bundledSet() {
  const info = JSON.parse(read(join(MAIN, "engine-info.json")));
  const engine = FiltersEngine.deserialize(new Uint8Array(readFileSync(join(MAIN, "engine.bin"))));
  const listTexts = { [UBO_TITLE]: read(join(here, "lists", "ubo", "youtube-subset.txt")) };
  for (const [title, file] of Object.entries(LIST_FILES)) listTexts[title] = read(join(here, "lists", file));
  return { name: "bundled", engine, listTexts, versions: info.lists.map((l) => ({ title: l.title, version: l.version })) };
}''', '''const SOURCES = () => JSON.parse(read(join(here, "lists", "SOURCES.json"))).lists;

/**
 * Coverage is judged on the real engine. Which rule blocks a case is judged on the EasyList family
 * plus the YouTube subset alone (desktop BUG-143 did the same): uBlock filters blocks some of the
 * same endpoints first, often with a harmless `redirect=` stand-in, and must not hide a lost rule.
 */
function attributionEngine(texts, info) {
  const ubo = read(join(MAIN, "update", "ubo-youtube-subset.txt"));
  const resources = read(join(MAIN, "update", "resources.json"));
  return composeEngine(composeText([...texts, ubo], null), resources, info.resourcesSha256).engine;
}

/** The shipped engine and the committed list texts it was built from. */
export function bundledSet() {
  const info = JSON.parse(read(join(MAIN, "engine-info.json")));
  const engine = FiltersEngine.deserialize(new Uint8Array(readFileSync(join(MAIN, "engine.bin"))));
  const listTexts = { [UBO_TITLE]: read(join(here, "lists", "ubo", "youtube-subset.txt")) };
  for (const [title, file] of Object.entries(LIST_FILES)) listTexts[title] = read(join(here, "lists", file));
  const sources = SOURCES();
  const attribution = attributionEngine(Object.keys(LIST_FILES).map((title) =>
    prepareList(listTexts[title], sources.find((s) => s.title === title)).text), info);
  return { name: "bundled", engine, attribution, listTexts,
    versions: info.lists.map((l) => ({ title: l.title, version: l.version })) };
}'''),
        ('''    listTexts[title] = checked.text;
    texts.push(stripUntrusted(checked.text).text);
    versions.push({ title, version: checked.header.version });
  }
  const { engine } = composeEngine(composeText([...texts, ubo], null), resources, info.resourcesSha256);''',
         '''    listTexts[title] = checked.text;
    texts.push(prepareList(checked.text).text);
    versions.push({ title, version: checked.header.version });
  }
  // With the bundled uBlock filters list, as an in-app update of only these two lists would be.
  const ublock = SOURCES().find((s) => s.title === "uBlock filters");
  const ublockText = prepareList(read(join(here, "lists", ublock.file)), ublock).text;
  const { engine } = composeEngine(composeText([...texts, ublockText, ubo], null), resources, info.resourcesSha256);
  const attribution = attributionEngine(texts, info);'''),
        ('''  return { name: "cached", engine, listTexts, versions, fetched, dir };''',
         '''  return { name: "cached", engine, attribution, listTexts, versions, fetched, dir };'''),
        ('''  const expected = NetworkFilter.parse(c.rule)?.toString();
  out.ok = true;
  if (expected === undefined) out.drift = `recorded rule does not parse: ${c.rule}`;
  else if (used !== expected) out.drift = `still blocked, but by ${used} instead of ${c.rule}`;''',
         '''  const expected = NetworkFilter.parse(c.rule)?.toString();
  const named = (set.attribution || set.engine).match(Request.fromRawDetails({ url: c.url, sourceUrl: page, type: c.type }));
  const namedBy = named.filter ? named.filter.toString() : null;
  out.ok = true;
  if (expected === undefined) out.drift = `recorded rule does not parse: ${c.rule}`;
  else if (named.match !== true) out.drift = `blocked only by ${used}; ${c.list} no longer blocks it (${c.rule})`;
  else if (namedBy !== expected) out.drift = `still blocked, but by ${namedBy} instead of ${c.rule}`;'''),
    ]),
    ("tools/shield/package.json", [
        ('''ubo-freshness.test.mjs ubo-scriptlets.test.mjs"''', '''ubo-freshness.test.mjs ubo-scriptlets.test.mjs list-text.test.mjs"'''),
    ]),
    ("tools/shield/update.test.mjs", [
        ('''import { composeEngine, composeText } from "./src/engine-compose.js";
''', '''import { composeEngine, composeText } from "./src/engine-compose.js";
import { prepareList } from "./src/list-text.js";
'''),
        ('''const enc = (s) => new TextEncoder().encode(s);
''', '''const enc = (s) => new TextEncoder().encode(s);
// The updater's recipe: each source list prepared with its bundled options, then the bundled inputs.
const sourceFiles = JSON.parse(readFileSync(join(here, "lists", "SOURCES.json"), "utf8")).lists;
const preparedSources = (sources) => sources.map((s) =>
  prepareList(listText(sourceFiles.find((f) => f.title === s.title).file), s).text);
'''),
        ('''    const texts = [listText("easylist.txt"), listText("easyprivacy.txt"), read(inputs.uboSubset)];''',
         '''    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "uBlock filters"]);
    const texts = [...preparedSources(i.update.sources), read(inputs.uboSubset)];'''),
        ('''    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "Fanboy's Annoyance List"]);
    assert.ok(i.update.sources.every((s) => s.url.startsWith("https://easylist.to/easylist/")));
    assert.notEqual(i.update.composition, info(variant).update.composition);
    assert.equal(i.update.fixtureSources?.length, variant === "debug" ? 3 : undefined);''',
         '''    assert.deepEqual(i.update.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "Fanboy's Annoyance List", "uBlock filters"]);
    assert.ok(i.update.sources.every((s) => s.url.startsWith("https://easylist.to/easylist/") ||
      s.url === "https://ublockorigin.github.io/uAssets/filters/filters.min.txt"));
    assert.notEqual(i.update.composition, info(variant).update.composition);
    assert.equal(i.update.fixtureSources?.length, variant === "debug" ? 4 : undefined);'''),
        ('''    const texts = [listText("easylist.txt"), listText("easyprivacy.txt"), listText("fanboy-annoyance.txt"), read(inputs.uboSubset)];''',
         '''    const texts = [...preparedSources(i.update.sources), read(inputs.uboSubset)]; // with Fanboy's'''),
        ('''test("update plan: release fetches only HTTPS easylist.to; debug adds localhost:8714 fixtures", () => {
  const release = info("main").update;
  assert.deepEqual(release.sources.map((s) => s.title), ["EasyList", "EasyPrivacy"]);
  for (const s of release.sources) assert.match(s.url, /^https:\\/\\/easylist\\.to\\/easylist\\/[a-z]+\\.txt$/);''',
         '''test("update plan: release fetches only HTTPS easylist.to and uBlock's list; debug adds localhost:8714 fixtures", () => {
  const release = info("main").update;
  assert.deepEqual(release.sources.map((s) => s.title), ["EasyList", "EasyPrivacy", "uBlock filters"]);
  for (const s of release.sources.slice(0, 2)) {
    assert.match(s.url, /^https:\\/\\/easylist\\.to\\/easylist\\/[a-z]+\\.txt$/);
    assert.equal(s.format, undefined);
    assert.equal(s.trusted, undefined);
  }
  assert.deepEqual(release.sources[2], { title: "uBlock filters", url: "https://ublockorigin.github.io/uAssets/filters/filters.min.txt",
    format: "ublock", trusted: true, excludeYouTube: true });'''),
        ('''  for (const s of debug.fixtureSources) assert.match(s.url, /^http:\\/\\/localhost:8714\\/lists\\/\\{scenario\\}\\/[a-z]+\\.txt$/);''',
         '''  for (const s of debug.fixtureSources) assert.match(s.url, /^http:\\/\\/localhost:8714\\/lists\\/\\{scenario\\}\\/[a-z-]+\\.txt$/);'''),
        ('''  const lists = i.lists.slice(0, 2).map((l) => ({ title: l.title, version: "209901010000" }));''',
         '''  const lists = i.lists.filter((l) => i.update.sources.some((s) => s.title === l.title))
    .map((l) => ({ title: l.title, version: "209901010000" }));'''),
        ('''  assert.equal(t, Math.min(...i.lists.slice(0, 2).map((l) => versionTime(l.version))));''',
         '''  const updatable = i.lists.filter((l) => i.update.sources.some((s) => s.title === l.title));
  assert.equal(updatable.length, 3);
  assert.equal(t, Math.min(...updatable.map((l) => versionTime(l.version))));'''),
        ('''  assert.equal(recordProblem({ ...good, lists: lists.slice(0, 1) }, i, ENGINE_VERSION), "damaged");''',
         '''  assert.equal(recordProblem({ ...good, lists: lists.slice(0, 2) }, i, ENGINE_VERSION), "damaged");'''),
    ]),
])
