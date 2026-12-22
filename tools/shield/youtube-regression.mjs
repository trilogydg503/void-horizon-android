// YouTube regression check for Horizon Shield (Layer 1, offline, no network).
//
// Asks the Shield engine itself (Ghostery's match / getCosmeticsFilters) about the
// cases in youtube-cases.json, with YouTube watch-page context, and checks that
//   - every ad/tracking case is still blocked, by the rule the case names;
//   - YouTube's own traffic (watch page, player JS, video segments, thumbnails) is allowed;
//   - the scriptlets and hiding rules for a watch page are still applied;
//   - each named rule line is still present in the named bundled list.
//
// Rule sets:
//   bundled  the engine.bin that ships in the app (app/src/main/assets/shield), checked
//            against the committed lists in tools/shield/lists.
//   cached   EasyList/EasyPrivacy from a cache folder (default
//            test-results/youtube-canary/lists-cache, filled by
//            tools/canary/Update-ListCache.ps1), recombined with the bundled uBO subset by
//            the same recipe and checks as the in-app updater (src/update-worker.js).
//
//   node youtube-regression.mjs                  bundled + cached (cached NOT RUN if absent)
//   node youtube-regression.mjs --lists <dir>    bundled + that folder
//   node youtube-regression.mjs --json <file>    also write the results as JSON
// Exit code 0 = every evaluated set passed, 1 = a case failed, 2 = usage/input error.
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { CosmeticFilter, FiltersEngine, NetworkFilter, Request } from "@ghostery/adblocker";
import { parse } from "tldts-experimental";
import { composeEngine, composeText } from "./src/engine-compose.js";
import { canaryFailures, checkList } from "./src/list-update.js";
import { prepareList } from "./src/list-text.js";

const here = dirname(fileURLToPath(import.meta.url));
export const REPO = resolve(here, "..", "..");
export const DEFAULT_CACHE = join(REPO, "test-results", "youtube-canary", "lists-cache");
const MAIN = join(REPO, "app", "src", "main", "assets", "shield");
const UBO_TITLE = "uBlock filters (YouTube subset)";
const LIST_FILES = { EasyList: "easylist.txt", EasyPrivacy: "easyprivacy.txt" };
const read = (p) => readFileSync(p, "utf8").replace(/^﻿/, "");

export function loadCases(path = join(here, "youtube-cases.json")) {
  const cases = JSON.parse(read(path));
  const ids = [...cases.network, ...cases.cosmetic].map((c) => c.id);
  if (new Set(ids).size !== ids.length) throw new Error("youtube-cases.json: duplicate case id");
  return cases;
}

function lines(text) {
  return text.split(/\r?\n/);
}

const SOURCES = () => JSON.parse(read(join(here, "lists", "SOURCES.json"))).lists;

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
}

/**
 * EasyList/EasyPrivacy from a cache folder, prepared exactly like an in-app update:
 * strict header/title check, trusted scriptlets stripped, recombined with the bundled
 * uBO subset and resources, canaries required. Returns null when the folder has no lists.
 */
export function cachedSet(dir = DEFAULT_CACHE) {
  if (!Object.values(LIST_FILES).every((f) => existsSync(join(dir, f)))) return null;
  const info = JSON.parse(read(join(MAIN, "engine-info.json")));
  const ubo = read(join(MAIN, "update", "ubo-youtube-subset.txt"));
  const resources = read(join(MAIN, "update", "resources.json"));
  const listTexts = { [UBO_TITLE]: ubo };
  const texts = [];
  const versions = [];
  for (const [title, file] of Object.entries(LIST_FILES)) {
    const checked = checkList(new Uint8Array(readFileSync(join(dir, file))), title, null);
    if (!checked.ok) throw new Error(`${dir}\\${file}: refused like an in-app update (${checked.reason})`);
    listTexts[title] = checked.text;
    texts.push(prepareList(checked.text).text);
    versions.push({ title, version: checked.header.version });
  }
  // With the bundled uBlock filters list, as an in-app update of only these two lists would be.
  const ublock = SOURCES().find((s) => s.title === "uBlock filters");
  const ublockText = prepareList(read(join(here, "lists", ublock.file)), ublock).text;
  const { engine } = composeEngine(composeText([...texts, ublockText, ubo], null), resources, info.resourcesSha256);
  const attribution = attributionEngine(texts, info);
  const canaries = canaryFailures(engine, info.update.canaries, Request);
  if (canaries.length) throw new Error(`cached lists fail the update canaries: ${canaries.map((c) => c.url).join(", ")}`);
  let fetched = null;
  if (existsSync(join(dir, "cache.json"))) fetched = JSON.parse(read(join(dir, "cache.json"))).fetched || null;
  return { name: "cached", engine, attribution, listTexts, versions, fetched, dir };
}

/** The rule line is in the named list (and, for uBO, right under its origin comment). */
function provenanceProblem(set, c) {
  const text = set.listTexts[c.list];
  if (text === undefined) return `unknown list "${c.list}"`;
  const all = lines(text);
  const at = all.indexOf(c.rule);
  if (at < 0) return `rule no longer in ${c.list}: ${c.rule}`;
  if (c.origin && !all.some((line, i) => line === c.rule && all[i - 1] === `! ${c.origin}`)) {
    return `rule is in ${c.list} but not under "! ${c.origin}"`;
  }
  return null;
}

const pageContext = (cases, c) => {
  const url = cases.pages[c.page];
  if (!url) throw new Error(`${c.id}: unknown page "${c.page}"`);
  const { hostname, domain } = parse(url);
  return { url, hostname, domain };
};

function evaluateNetwork(set, cases, c) {
  const page = pageContext(cases, c).url;
  const result = set.engine.match(Request.fromRawDetails({ url: c.url, sourceUrl: page, type: c.type }));
  const blocked = result.match === true;
  const used = result.filter ? result.filter.toString() : null;
  const out = { id: c.id, kind: "network", expect: c.expect, actual: blocked ? "block" : "allow", filter: used,
    exception: result.exception ? result.exception.toString() : null, list: c.list || null, rule: c.rule || null };
  if (c.expect === "unsupported") {
    // In our lists, but the engine drops it at parse time (e.g. $method, GAP-SH-1).
    const parses = NetworkFilter.parse(c.rule) !== null;
    const missing = provenanceProblem(set, c);
    out.ok = !parses && !missing;
    if (parses) out.problem = `${c.gap}: the engine now loads this rule; promote the case to "block"`;
    else if (missing) out.problem = missing;
    else if (blocked) out.drift = `${c.gap} rule still unsupported; this request is blocked by ${used}`;
    return out;
  }
  if (c.expect === "allow") {
    out.ok = !blocked;
    if (!out.ok) out.problem = `YouTube request now blocked by ${used}`;
    return out;
  }
  if (!blocked) {
    out.ok = false;
    out.problem = `lost coverage: no longer blocked (was ${c.list}: ${c.rule})` +
      (out.exception ? `; exception ${out.exception}` : "");
    return out;
  }
  const expected = NetworkFilter.parse(c.rule)?.toString();
  const named = (set.attribution || set.engine).match(Request.fromRawDetails({ url: c.url, sourceUrl: page, type: c.type }));
  const namedBy = named.filter ? named.filter.toString() : null;
  out.ok = true;
  if (expected === undefined) out.drift = `recorded rule does not parse: ${c.rule}`;
  else if (named.match !== true) out.drift = `blocked only by ${used}; ${c.list} no longer blocks it (${c.rule})`;
  else if (namedBy !== expected) out.drift = `still blocked, but by ${namedBy} instead of ${c.rule}`;
  const missing = provenanceProblem(set, c);
  if (missing) out.drift = out.drift ? `${out.drift}; ${missing}` : missing;
  return out;
}

function evaluateCosmetic(set, cases, c) {
  const { url, hostname, domain } = pageContext(cases, c);
  const filter = CosmeticFilter.parse(c.rule);
  const out = { id: c.id, kind: c.kind, list: c.list, rule: c.rule, origin: c.origin || null };
  if (!filter) {
    out.ok = false;
    out.problem = `recorded rule does not parse: ${c.rule}`;
    return out;
  }
  const rules = set.engine.getCosmeticsFilters({
    url, hostname, domain,
    getBaseRules: false, getInjectionRules: c.kind === "scriptlet", getExtendedRules: true,
    getRulesFromDOM: false, getRulesFromHostname: true,
  });
  if (c.kind === "scriptlet") {
    const script = filter.getScript(set.engine.resources.getScriptlet.bind(set.engine.resources));
    out.ok = script !== undefined && rules.scripts.includes(script);
    if (!out.ok) out.problem = script === undefined
      ? `scriptlet resource missing for ${c.rule}`
      : `lost coverage: scriptlet not injected on ${hostname} (${c.list}: ${c.rule})`;
  } else {
    const selector = filter.getSelector();
    const css = rules.styles + "\n" + JSON.stringify(rules.extended || []);
    const hides = (s) => css.includes(s) || css.includes(JSON.stringify(s).slice(1, -1));
    out.ok = hides(selector);
    // BUG-121: the list's own newer form of this rule. Exact line, in the list and applied; a drift
    // note for refreshed lists, so the bundled set (where drift fails) still needs the recorded rule.
    const newer = !out.ok && c.replacement ? CosmeticFilter.parse(c.replacement) : null;
    if (newer && hides(newer.getSelector()) && !provenanceProblem(set, { ...c, rule: c.replacement })) {
      out.ok = true;
      out.drift = `hidden by the list's replacement rule ${c.replacement} instead of ${c.rule}`;
      return out;
    }
    if (!out.ok) out.problem = `lost coverage: "${selector}" not hidden on ${hostname} (${c.list}: ${c.rule})`;
  }
  if (out.ok) {
    const missing = provenanceProblem(set, c);
    if (missing) out.drift = missing;
  }
  return out;
}

/**
 * Evaluates every case. Bundled set: a drifted provenance is a failure (the committed case
 * file must match the committed lists). Cached set: drift is reported but still covered.
 */
export function evaluate(set, cases = loadCases()) {
  const results = [
    ...cases.network.map((c) => evaluateNetwork(set, cases, c)),
    ...cases.cosmetic.map((c) => evaluateCosmetic(set, cases, c)),
  ];
  const strict = set.name === "bundled";
  const failed = results.filter((r) => !r.ok || (strict && r.drift));
  return { set: set.name, versions: set.versions, fetched: set.fetched || null, total: results.length,
    failed: failed.length, results };
}

export function summaryLines(report) {
  const out = [`${report.set}: ${report.total - report.failed}/${report.total} cases pass  ` +
    report.versions.map((v) => `${v.title} ${v.version}`).join(", ") + (report.fetched ? `  (fetched ${report.fetched})` : "")];
  const strict = report.set === "bundled";
  for (const r of report.results) {
    if (!r.ok) out.push(`  FAIL ${r.id}: ${r.problem}`);
    else if (r.drift) out.push(`  ${strict ? "FAIL" : "note"} ${r.id}: ${r.drift}`);
  }
  return out;
}

function main(argv) {
  let listsDir = DEFAULT_CACHE;
  let jsonPath = null;
  for (let i = 0; i < argv.length; i++) {
    if (argv[i] === "--lists" && argv[i + 1]) listsDir = resolve(argv[++i]);
    else if (argv[i] === "--json" && argv[i + 1]) jsonPath = resolve(argv[++i]);
    else {
      console.error("usage: node youtube-regression.mjs [--lists <dir>] [--json <file>]");
      return 2;
    }
  }
  const cases = loadCases();
  const reports = [evaluate(bundledSet(), cases)];
  let cached;
  try {
    cached = cachedSet(listsDir);
  } catch (e) {
    console.error(`cached: ERROR ${e.message}`);
    return 2;
  }
  if (cached) reports.push(evaluate(cached, cases));
  for (const report of reports) for (const line of summaryLines(report)) console.log(line);
  if (!cached) console.log(`cached: NOT RUN (no lists in ${listsDir}; run tools\\canary\\Update-ListCache.ps1)`);
  if (jsonPath) writeFileSync(jsonPath, JSON.stringify({ cached: cached ? "run" : "not-run", reports }, null, 2) + "\n");
  return reports.every((r) => r.failed === 0) ? 0 : 1;
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exitCode = main(process.argv.slice(2));
}
