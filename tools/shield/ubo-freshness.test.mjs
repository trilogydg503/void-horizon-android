// YouTube Y3: the pure parts of ubo-freshness.mjs (no network). Run: npm test.
import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { compareVersions, daysSince, diffRules, FILTER_FILES, includesOf, subsetRules } from "./ubo-freshness.mjs";

const here = dirname(fileURLToPath(import.meta.url));

test("release versions compare numerically; anything else is refused", () => {
  assert.equal(compareVersions("2.20.1", "2.20.1"), 0);
  assert.equal(compareVersions("2.21.0", "2.20.1"), 1);
  assert.equal(compareVersions("2.20.10", "2.20.9"), 1);
  assert.equal(compareVersions("2.9.9", "2.20.0"), -1);
  for (const bad of ["2.21", "2.21.0-beta.1", "v2.21.0", ""]) assert.throws(() => compareVersions(bad, "2.20.1"));
});

test("the subset's rules are compared without its comments", () => {
  const text = "! Title: x\n! filters.txt:45\nrule-a\n! quick-fixes.txt:1\nrule-b\n\n";
  assert.deepEqual(subsetRules(text), ["rule-a", "rule-b"]);
  assert.deepEqual(diffRules(["rule-a", "rule-b"], ["rule-b", "rule-c"]), { added: ["rule-c"], removed: ["rule-a"] });
  assert.deepEqual(diffRules(["rule-a"], ["rule-a"]), { added: [], removed: [] });
});

test("the committed subset and filter files are the ones the check compares", () => {
  const rules = subsetRules(readFileSync(join(here, "lists", "ubo", "youtube-subset.txt"), "utf8"));
  assert.equal(rules.length, 39);
  const sources = JSON.parse(readFileSync(join(here, "lists", "ubo", "SOURCES.json"), "utf8"));
  assert.deepEqual(sources.files.map((f) => f.file).filter((f) => f !== "resources.json"), FILTER_FILES);
  assert.ok(includesOf(readFileSync(join(here, "lists", "ubo", "filters.txt"), "utf8")).includes("filters-2026.txt"));
});

test("age is whole days since the fetch date", () => {
  assert.equal(daysSince("2026-10-12", new Date("2026-10-31T12:00:00Z")), 19);
});
