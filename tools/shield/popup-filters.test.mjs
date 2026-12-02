// BUG-113: Horizon Shield pop-up rules (desktop BUG-141 parity).
import { test } from "node:test";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import {
  buildPopupEngine, composePopupText, popupDecision, popupFilterText, popupRule, popupRuleLabel,
  separateNetworkTarget,
} from "./src/popup-filters.js";
import { prepareList } from "./src/list-text.js";

const here = dirname(fileURLToPath(import.meta.url));
const sources = JSON.parse(readFileSync(join(here, "lists", "SOURCES.json"), "utf8")).lists;
const listText = (title) => {
  const s = sources.find((x) => x.title === title);
  return prepareList(readFileSync(join(here, "lists", s.file), "utf8"), s).text;
};

test("rewrites $popup rules to the pop-up type and skips everything else", () => {
  assert.equal(popupRule("||ads.example^$popup"), "||ads.example^$subdocument");
  assert.equal(popupRule("||ads.example^$popup,third-party"), "||ads.example^$third-party,subdocument");
  assert.equal(popupRule("@@||ok.example^$popup"), "@@||ok.example^$subdocument");
  // Its own other types are replaced: the pop-up engine is asked only about pop-ups.
  assert.equal(popupRule("/earn.php?z=$popup,subdocument"), "/earn.php?z=$subdocument");
  assert.equal(popupRule("$popup,third-party,domain=site.example"), "$third-party,domain=site.example,subdocument");
  for (const line of [
    "||ads.example^$script", "||ads.example^", "! ||ads.example^$popup", "site.example##.ad",
    "site.example#?#.ad:has-text(popup)", "||ads.example^$popup,redirect=noop.js", "||ads.example^$popup,csp=x",
    "$popup,third-party", "$popup,domain=~site.example", "||ads.example^$popup,,third-party",
  ]) assert.equal(popupRule(line), null, line);
});

test("separate-network windows (BUG-115): .onion/.i2p web addresses only", () => {
  for (const url of ["http://example.onion/", "https://abc.example.i2p/x?y=1", "http://EXAMPLE.ONION./",
    "ws://chat.example.i2p/", "https://user:pw@deep.sub.example.onion:8443/"]) {
    assert.equal(separateNetworkTarget(url), true, url);
  }
  for (const url of ["https://onion.example/", "https://example.com/i2p", "https://notonion/",
    "intent://example.onion#Intent;end", "about:blank", "", "not a url", "https://example.onion.com/"]) {
    assert.equal(separateNetworkTarget(url), false, url);
  }
});

test("labels show the rule in list terms again", () => {
  assert.equal(popupRuleLabel("||ads.example^$3p,subdocument"), "||ads.example^$3p,popup");
  assert.equal(popupRuleLabel(null), null);
});

test("decisions: target vs opener, third-party, exceptions, opener scoping", () => {
  const engine = buildPopupEngine([
    "||ads.example^$popup,third-party", "||pop.example^$popup", "@@||pop.example/fine^$popup",
    "$popup,third-party,domain=adult.example", "/earn.php?$popup",
  ].map(popupRule).join("\n"));
  const d = (opener, target) => popupDecision(engine, opener, target).block;
  assert.equal(d("https://news.example/", "https://ads.example/x"), true);
  assert.equal(d("https://ads.example/", "https://ads.example/x"), false, "first-party is not third-party");
  assert.equal(d("https://news.example/", "https://pop.example/x"), true);
  assert.equal(d("https://news.example/", "https://pop.example/fine"), false, "exception");
  assert.equal(d("https://adult.example/", "https://anything.example/"), true, "every third-party pop-up from that site");
  assert.equal(d("https://news.example/", "https://anything.example/"), false);
  assert.equal(d("https://news.example/", "https://shop.example/earn.php?z=1"), true);
  // Not judged: a blank window (the later navigation is), a non-web opener or target.
  assert.equal(d("https://news.example/", "about:blank"), false);
  assert.equal(d("about:blank", "https://ads.example/x"), false);
  assert.equal(d("https://news.example/", "javascript:alert(1)"), false);
  assert.equal(popupDecision(null, "https://news.example/", "https://ads.example/").block, false);
  // The engine prints options its own way (`3p`); the label only renames the type back.
  assert.equal(popupDecision(engine, "https://news.example/", "https://ads.example/x").rule, "||ads.example^$popup,3p");
});

test("the bundled lists: EasyList carries the pop-up rules and they block a known pop-up ad server", () => {
  const easylist = popupFilterText(listText("EasyList"));
  assert.ok(easylist.count > 1000, `EasyList pop-up rules: ${easylist.count}`);
  const ublock = popupFilterText(listText("uBlock filters"));
  assert.ok(ublock.count > 20, `uBlock filters pop-up rules: ${ublock.count}`);
  const sample = easylist.text.split("\n").find((r) => /^\|\|[a-z0-9.-]+\.[a-z]{2,}\^\$subdocument$/.test(r));
  assert.ok(sample, "an unconditional ||host^$popup rule in EasyList");
  const host = /^\|\|([^^]+)\^/.exec(sample)[1];
  const engine = buildPopupEngine(composePopupText([listText("EasyList"), listText("uBlock filters")]).text);
  assert.equal(popupDecision(engine, "https://news.example/", `https://${host}/`).block, true, host);
  assert.equal(popupDecision(engine, "https://news.example/", "https://en.wikipedia.org/wiki/Pop-up_ad").block, false);
});

test("composed text: list order, debug extra, size bound", () => {
  const c = composePopupText(["||a.example^$popup", "||b.example^$popup\n||c.example^$popup"], "||x.example^$popup");
  assert.deepEqual(c.counts, [1, 2]);
  assert.equal(c.rules, 4);
  assert.equal(c.text, "||a.example^$subdocument\n||b.example^$subdocument\n||c.example^$subdocument\n||x.example^$subdocument");
  assert.throws(() => composePopupText(["||a.example^$popup\n".repeat(60_000)]), /too large/);
});

for (const variant of ["main", "debug"]) {
  test(`${variant}: every recipe ships its pop-up rules, hash-checked`, () => {
    const dir = join(here, "..", "..", "app", "src", variant, "assets", "shield");
    const info = JSON.parse(readFileSync(join(dir, "engine-info.json"), "utf8"));
    const recipes = [info, info.strict, ...Object.values(info.selectionVariants)];
    assert.equal(recipes.length, 6);
    for (const r of recipes) {
      const bytes = readFileSync(join(dir, r.popup.file));
      assert.equal(createHash("sha256").update(bytes).digest("hex"), r.popup.sha256, r.popup.file);
      const text = bytes.toString("utf8");
      assert.equal(text ? text.split("\n").length : 0, r.popup.rules);
      const hasEasyList = r.lists.some((l) => l.title === "EasyList");
      assert.equal(r.lists.find((l) => l.title === "EasyList")?.popupRules > 1000, hasEasyList);
      const fixture = popupDecision(buildPopupEngine(text), "http://127.0.0.1:8712/popup-case.html",
        "http://localhost:8711/popup-ad/direct").block;
      assert.equal(fixture, variant === "debug", `${r.popup.file}: debug fixture rule only in debug`);
    }
  });
}
