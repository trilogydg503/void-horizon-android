"""Per-list update canaries (found by FilterUpdateTest "nocanary" on the phone, 2026-12-01).

With uBlock filters bundled, uBlock's own `adsbygoogle.js` redirect rule answers the EasyList canary,
so an EasyList download stripped of its Google ad rules passed the combined-engine canaries and was
applied. Each downloaded (and bundled) list now has to block its own canaries on its own, in a
network-only engine parsed from that list; the combined engine still has to pass every canary."""
from patch_support import apply

apply([
    ("tools/shield/src/list-selection.js", [
        ('''// Explicit disabling changes which list-specific block canaries are applicable; allow checks stay.
export function selectionCanaries(canaries, titles) {
  return canaries.filter(c => {
    if (c.expect === 'allow') return true;
    if (/googlesyndication|doubleclick/.test(c.url)) return titles.includes('EasyList');
    if (/google-analytics|googletagmanager/.test(c.url)) return titles.includes('EasyPrivacy');
    // A future unattributed block check stays required until explicitly reviewed.
    return true;
  });
}''', '''/** The list a block canary belongs to, or null (allow checks and future unattributed checks). */
export function canaryList(c) {
  if (c.expect === 'allow') return null;
  if (/googlesyndication|doubleclick/.test(c.url)) return 'EasyList';
  if (/google-analytics|googletagmanager/.test(c.url)) return 'EasyPrivacy';
  return null;
}
// Explicit disabling changes which list-specific block canaries are applicable; allow checks stay.
export function selectionCanaries(canaries, titles) {
  return canaries.filter(c => {
    const list = canaryList(c);
    // A future unattributed block check stays required until explicitly reviewed.
    return list === null || titles.includes(list);
  });
}'''),
    ]),
    ("tools/shield/src/list-update.js", [
        ('''export const MAX_LIST_BYTES = 8 * 1024 * 1024;
''', '''import { canaryList } from "./list-selection.js";

export const MAX_LIST_BYTES = 8 * 1024 * 1024;
'''),
        ('''/** Canary requests an engine must block/allow; returns the failed canaries. */''',
         '''/** Network rules only: enough to ask one list about its own canaries, at a fraction of a full parse. */
export const LIST_CANARY_CONFIG = Object.freeze({
  loadNetworkFilters: true, loadExceptionFilters: true, loadCosmeticFilters: false,
  loadGenericCosmeticsFilters: false, loadExtendedSelectors: false, loadCSPFilters: false,
  loadPreprocessors: false, enableHtmlFiltering: false, debug: false,
});

/**
 * The block canaries of list `title` that its own prepared `text` no longer blocks. Another list
 * (uBlock filters redirects adsbygoogle.js, for one) must not hide a gutted EasyList download.
 */
export function listCanaryFailures(text, title, canaries, FiltersEngine, Request) {
  const own = (canaries || []).filter((c) => canaryList(c) === title);
  if (own.length === 0) return [];
  return canaryFailures(FiltersEngine.parse(text, LIST_CANARY_CONFIG), own, Request);
}

/** Canary requests an engine must block/allow; returns the failed canaries. */'''),
    ]),
    ("tools/shield/src/update-worker.js", [
        ('''import { Request } from "@ghostery/adblocker";''', '''import { FiltersEngine, Request } from "@ghostery/adblocker";'''),
        ('''import { canaryFailures, checkList, countProblem, MAX_ENGINE_BYTES } from "./list-update.js";''',
         '''import { canaryFailures, checkList, countProblem, listCanaryFailures, MAX_ENGINE_BYTES } from "./list-update.js";'''),
        ('''  const problem = countProblem(composed, job.bundledCounts);
  if (problem) return { ok: false, reason: problem };
''', '''  const problem = countProblem(composed, job.bundledCounts);
  if (problem) return { ok: false, reason: problem };
  // Each list must still block its own canaries by itself (after the rule-count checks, so a
  // truncated download keeps its clearer reason).
  try {
    if (checked.some((c, i) => listCanaryFailures(texts[i], c.title, job.canaries, FiltersEngine, Request).length)) {
      return { ok: false, reason: "canary" };
    }
  } catch {
    return { ok: false, reason: "parse" };
  }
'''),
    ]),
    ("tools/shield/build.mjs", [
        ('''import { ENGINE_VERSION, Request } from "@ghostery/adblocker";''',
         '''import { ENGINE_VERSION, FiltersEngine, Request } from "@ghostery/adblocker";'''),
        ('''import { canaryFailures, parseHeader } from "./src/list-update.js";''',
         '''import { canaryFailures, listCanaryFailures, parseHeader } from "./src/list-update.js";'''),
        ('''  const texts = lists.map((l) => (l.prepared ? l.text : prepareList(l.text, l).text));''',
         '''  const texts = lists.map((l) => (l.prepared ? l.text : prepareList(l.text, l).text));
  lists.forEach((l, i) => {
    const own = listCanaryFailures(texts[i], l.title, CANARIES, FiltersEngine, Request);
    if (own.length) throw new Error(`${name}: ${l.title} alone fails its canaries: ${own.map((c) => c.url).join(", ")}`);
  });'''),
    ]),
    ("tools/shield/update.test.mjs", [
        ('''test("stored records: format, composition, damage and app-shipped newer lists", () => {''',
         '''test("per-list canaries: a gutted EasyList is refused even when uBlock filters covers the URL", () => {
  const i = info("main");
  const ublock = sourceFiles.find((s) => s.title === "uBlock filters");
  const easylist = sourceFiles.find((s) => s.title === "EasyList");
  const gutted = prepareList(listText("easylist.txt").split("\\n").filter((l) => !l.includes("googlesyndication")).join("\\n"), easylist).text;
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

test("stored records: format, composition, damage and app-shipped newer lists", () => {'''),
        ('''  BUNDLED_CHOICE, canaryFailures, checkList, choseBundled, countProblem, expiresMs, MAX_LIST_BYTES,''',
         '''  BUNDLED_CHOICE, canaryFailures, checkList, choseBundled, countProblem, expiresMs, listCanaryFailures, MAX_LIST_BYTES,'''),
    ]),
])
