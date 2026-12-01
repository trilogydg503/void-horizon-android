// The shared list-text recipe (src/list-text.js): node --test list-text.test.mjs (part of `npm test`).
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { prepareList } from "./src/list-text.js";
import { modifiedVersion, parseHeader, checkList } from "./src/list-update.js";

const here = dirname(fileURLToPath(import.meta.url));
const lines = (text, options) => prepareList(text, options).text.split("\n").filter(Boolean);

test("uBO !#if blocks follow Gecko on a phone; unbalanced blocks are refused", () => {
  const text = ["!#if env_firefox", "a.com##.ff", "!#else", "a.com##.not-ff", "!#endif",
    "!#if env_chromium", "a.com##.chromium", "!#endif", "!#if env_mobile && !cap_html_filtering", "a.com##.mobile", "!#endif",
    "!#if ext_ubol", "a.com##.ubol", "!#endif"].join("\n");
  assert.deepEqual(lines(text), ["a.com##.ff", "a.com##.mobile"]);
  assert.throws(() => prepareList("!#if env_firefox\na.com##.x"), /unbalanced/);
});

test("HTML filtering rules are left out; comments and headers too", () => {
  assert.deepEqual(lines("! Title: x\n[Adblock Plus 2.0]\na.com##^script:has-text(ad)\n||a.com^$replace=/a/b/\na.com##.keep"),
    ["a.com##.keep"]);
});

test("procedural #?# with a site becomes ## (BUG-142 parity); generic stays as published", () => {
  assert.deepEqual(lines("a.com#?#div:has-text(Sponsored)\nb.com#@?#div:has-text(x)\n#?#div:has-text(y)"),
    ["a.com##div:has-text(Sponsored)", "b.com#@#div:has-text(x)", "#?#div:has-text(y)"]);
});

test("scriptlet arguments are percent-encoded: list text can never become code", () => {
  const [rule] = lines("a.com##+js(set, a, `+alert`1`+`)");
  assert.equal(rule, "a.com##+js(set, a, %60%2Balert%601%60%2B%60)");
  assert.doesNotMatch(rule.slice(rule.indexOf("(")), /[`${}\\]/);
  assert.deepEqual(lines("a.com##+js(aopr, \"x, y\", 'z')"), ["a.com##+js(aopr, x%2C%20y, z)"]);
  // A name the converter refuses is dropped, not passed through.
  const { text, stats } = prepareList("a.com##+js(bad name, x)\na.com##.ok");
  assert.equal(text, "a.com##.ok");
  assert.equal(stats.scriptlets, 1);
});

test("trusted- scriptlets only from a trusted list (uBO's own)", () => {
  const text = "a.com##+js(trusted-set-cookie, k, v)\na.com##+js(set, k, 1)";
  const untrusted = prepareList(text);
  assert.deepEqual(untrusted.text.split("\n"), ["a.com##+js(set, k, 1)"]);
  assert.equal(untrusted.stats.trusted, 1);
  assert.equal(lines(text, { trusted: true }).length, 2);
});

test("excludeYouTube: YouTube rules come only from the subset; shared rules keep other sites", () => {
  const options = { excludeYouTube: true, trusted: true };
  assert.deepEqual(lines([
    "youtube.com##.ad", "m.youtube.com,example.org##.x", "youtube.*##+js(nowoif)", "~youtube.com##.y",
    "||youtube.com/api/stats/ads$xhr", "@@||googlevideo.com/videoplayback$xhr", "||ads.example^$domain=youtube.com|b.com",
    "||ads.example^$domain=youtube.com", "||tracker.example^", "a.com##+js(set, x, 1)",
  ].join("\n"), options), [
    "example.org##.x", "~youtube.com##.y", "||ads.example^$domain=b.com", "||tracker.example^", "a.com##+js(set, x, 1)",
  ]);
  // Without the option (EasyList family) nothing YouTube-specific is removed.
  assert.deepEqual(lines("youtube.com##.ad", {}), ["youtube.com##.ad"]);
});

test("uBlock header: version is Last modified in UTC; formats never mix", () => {
  assert.equal(modifiedVersion("Sat, 28 Nov 2026 16:29:06 +0000"), "202611281629");
  assert.equal(modifiedVersion("1 Dec 2026 09:05 UTC"), "202612010905");
  for (const bad of ["Sat, 28 Nov 2026 16:29:06 +0100", "31 Feb 2026 10:00 UTC", "%timestamp%", ""]) {
    assert.equal(modifiedVersion(bad), null, bad);
  }
  const bundled = readFileSync(join(here, "lists", "ublock-filters.txt"), "utf8");
  const header = parseHeader(bundled);
  assert.equal(header.title, "uBlock filters");
  assert.equal(header.format, "ublock");
  assert.match(header.version, /^\d{12}$/);
  assert.equal(header.expiresHours, 120);
  const bytes = new TextEncoder().encode(bundled);
  assert.equal(checkList(bytes, "uBlock filters", null, "ublock").ok, true);
  assert.equal(checkList(bytes, "uBlock filters", null, "adblock-plus").reason, "bad-header");
  const easylist = new TextEncoder().encode(readFileSync(join(here, "lists", "easylist.txt"), "utf8"));
  assert.equal(checkList(easylist, "EasyList", null, "ublock").reason, "bad-header");
  // A uBlock-style header without a usable date is refused, never dated another way.
  assert.equal(parseHeader("! Title: uBlock filters\n! Last modified: %timestamp%\n"), null);
});

test("the bundled uBlock filters list prepares cleanly and keeps most scriptlets", () => {
  const text = readFileSync(join(here, "lists", "ublock-filters.txt"), "utf8");
  const { text: out, stats } = prepareList(text, { trusted: true, excludeYouTube: true });
  const before = (text.match(/#@?#\+js\(/g) || []).length;
  const after = (out.match(/#@?#\+js\(/g) || []).length;
  assert.ok(after > before * 0.9, `${after} of ${before} scriptlet rules kept`);
  assert.equal(stats.scriptlets, 0, "every uBlock scriptlet rule converts");
  assert.doesNotMatch(out, /(?:^|,)(?:[a-z0-9-]+\.)*youtube\.com(?:,[^#]*)?#@?#\+js/m);
});
