// uAssets as the direct uBO filter source (owner decision 2026-10-31): the scriptlet argument
// conversion, the HTML-filtering exclusions and the scriptlet-name check. Run: npm test.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { CosmeticFilter, FiltersEngine } from "@ghostery/adblocker";
import { parseUboArgs, scriptletName, toGhosteryScriptlet, unresolvedScriptlets } from "./ubo-scriptlets.mjs";
import { selectRule, YOUTUBE_HOSTS } from "./youtube-subset.mjs";
import { parseLsRemote, subsetRules } from "./ubo-freshness.mjs";

const here = dirname(fileURLToPath(import.meta.url));
const resources = readFileSync(join(here, "lists", "ubo", "resources.json"), "utf8");

test("arguments split like uBO: quotes, \\, escapes, empty and trimmed arguments", () => {
  assert.deepEqual(parseUboArgs("set, a.b, 1"), ["set", "a.b", "1"]);
  assert.deepEqual(parseUboArgs(`trusted-rpfr, '"adSlots"', '"no_ads"', player?`), ["trusted-rpfr", '"adSlots"', '"no_ads"', "player?"]);
  assert.deepEqual(parseUboArgs("x, /a{2\\,4}b/, $1"), ["x", "/a{2,4}b/", "$1"]);
  assert.deepEqual(parseUboArgs("x, a, , propsToMatch, /p/"), ["x", "a", "", "propsToMatch", "/p/"]);
  assert.deepEqual(parseUboArgs("x, 'it\\'s', \"q\""), ["x", "it's", "q"]);
  // A quote that is not the whole argument stays part of it.
  assert.deepEqual(parseUboArgs("x, 'a' b, c"), ["x", "'a' b", "c"]);
  // An even run of backslashes does not escape the comma.
  assert.deepEqual(parseUboArgs("x, a\\\\, b"), ["x", "a\\\\", "b"]);
});

test("conversion gives Ghostery's mirror form (percent-encoded arguments)", () => {
  assert.equal(
    toGhosteryScriptlet(`tv.youtube.com##+js(trusted-replace-xhr-response, '"adPlacements"', '"no_ads"', /playlist\\?list=|\\/player(?:\\?.+)?$|watch\\?[tv]=/)`),
    "tv.youtube.com##+js(trusted-replace-xhr-response, %22adPlacements%22, %22no_ads%22, %2Fplaylist%5C%3Flist%3D%7C%5C%2Fplayer(%3F%3A%5C%3F.%2B)%3F%24%7Cwatch%5C%3F%5Btv%5D%3D%2F)");
  assert.equal(toGhosteryScriptlet("youtube.com##+js(json-prune, a b, c)"), "youtube.com##+js(json-prune, a%20b, c)");
  assert.equal(toGhosteryScriptlet("youtube.com#@#+js()"), "youtube.com#@#+js()");
  assert.equal(toGhosteryScriptlet("youtube.com##.ad"), "youtube.com##.ad");
  assert.throws(() => toGhosteryScriptlet("youtube.com##+js(, a)"));
});

test("the engine passes the uBO arguments unchanged to the scriptlet", () => {
  const raw = `www.youtube.com##+js(trusted-replace-xhr-response, /"adPlacements.*?([A-Z]"\\}|"\\}{2\\,4})\\}\\]\\,/, , /\\/player(?:\\?.+)?$/)`;
  const filter = CosmeticFilter.parse(toGhosteryScriptlet(raw));
  const { name, args } = filter.parseScript();
  assert.equal(name, "trusted-replace-xhr-response");
  assert.deepEqual(args.map((a) => decodeURIComponent(a)), parseUboArgs(raw.slice(raw.indexOf("(") + 1, -1)).slice(1));
  assert.deepEqual(args.map((a) => decodeURIComponent(a)), [`/"adPlacements.*?([A-Z]"\\}|"\\}{2,4})\\}\\],/`, "", "/\\/player(?:\\?.+)?$/"]);
});

test("rules that need HTML filtering are left out of the subset", () => {
  assert.equal(selectRule(`||youtube.com/youtubei/v1/get_watch?$xhr,1p,replace=/"adSlots"/"no_ads"/`), null);
  assert.equal(selectRule("www.youtube.com##^script:has-text(adPlacements)"), null);
  assert.equal(selectRule("||youtube.com/youtubei/v1/get_watch?$xhr,1p"), "||youtube.com/youtubei/v1/get_watch?$xhr,1p");
  assert.equal(selectRule("example.org,www.youtube.com##+js(set, a, 'b c')"), "www.youtube.com##+js(set, a, b%20c)");
});

test("every scriptlet the bundled subset calls exists in the bundled resources", () => {
  const rules = subsetRules(readFileSync(join(here, "lists", "ubo", "youtube-subset.txt"), "utf8"));
  assert.ok(rules.some((r) => scriptletName(r) !== null));
  assert.deepEqual(unresolvedScriptlets(rules, resources), []);
  assert.deepEqual(unresolvedScriptlets(["a.com##+js(no-such-scriptlet, 1)", "a.com##+js(safe-self.fn)"], resources),
    ["no-such-scriptlet", "safe-self.fn"]);
  // Aliases resolve the way the engine resolves them.
  assert.deepEqual(unresolvedScriptlets(["a.com##+js(trusted-rpfr, a, b)", "a.com##+js(set.js, a, 1)"], resources), []);
});

test("a converted alias rule produces the scriptlet in a real engine", () => {
  const engine = FiltersEngine.parse(toGhosteryScriptlet(`www.youtube.com##+js(trusted-rpfr, '"adSlots"', '"no_ads"', player?)`),
    { loadCosmeticFilters: true });
  engine.updateResources(resources, "test");
  const { scripts } = engine.getCosmeticsFilters({ url: "https://www.youtube.com/watch?v=x", hostname: "www.youtube.com",
    domain: "youtube.com", getBaseCosmetics: false, getRulesFromDOM: false, getRulesFromHostname: true });
  assert.equal(scripts.length, 1);
  assert.match(scripts[0], /%22adSlots%22/);
});

test("every scriptlet the shipped engine injects on a YouTube host compiles", () => {
  const engine = FiltersEngine.deserialize(new Uint8Array(readFileSync(join(here, "..", "..", "app", "src", "main", "assets", "shield", "engine.bin"))));
  let total = 0;
  for (const hostname of YOUTUBE_HOSTS) {
    const domain = hostname.split(".").slice(-2).join(".");
    const { scripts } = engine.getCosmeticsFilters({ url: `https://${hostname}/watch?v=x`, hostname, domain,
      getBaseCosmetics: false, getRulesFromDOM: false, getRulesFromHostname: true });
    for (const script of scripts) assert.doesNotThrow(() => new Function(script), `${hostname}: ${script.slice(0, 120)}`);
    total += scripts.length;
  }
  assert.ok(total > 0);
});

test("uAssets master is read from git ls-remote", () => {
  assert.equal(parseLsRemote(`${"c".repeat(40)}\trefs/heads/master\n`), "c".repeat(40));
  assert.throws(() => parseLsRemote(""));
  assert.throws(() => parseLsRemote(`${"c".repeat(40)}\trefs/heads/main\n`));
});
