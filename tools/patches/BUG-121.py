"""BUG-121: EasyList replaced m.youtube.com##ytm-rich-item-renderer > ad-slot-renderer with a rule hiding the whole
grid item (easylist e006d4e4e9c8, 2026-12-17, #26575). The Layer 1 case compared the old selector only and failed on
current lists although the slot is still hidden. A hide case may now name one exact replacement rule: it must be in
the named list and applied by the engine, is reported as a note, and never satisfies the bundled set."""
from patch_support import apply

apply([
    ("tools/shield/youtube-regression.mjs", [
        ('''    const selector = filter.getSelector();
    const css = rules.styles + "\\n" + JSON.stringify(rules.extended || []);
    out.ok = css.includes(selector) || css.includes(JSON.stringify(selector).slice(1, -1));
''', '''    const selector = filter.getSelector();
    const css = rules.styles + "\\n" + JSON.stringify(rules.extended || []);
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
'''),
    ]),
    ("tools/shield/youtube-cases.json", [
        ('''"rule": "m.youtube.com##ytm-rich-item-renderer > ad-slot-renderer" },''',
         '''"rule": "m.youtube.com##ytm-rich-item-renderer > ad-slot-renderer",
      "replacement": "m.youtube.com##ytm-rich-item-renderer:has(> ad-slot-renderer)" },'''),
        ('''Do not invent endpoints: add a case only''',
         '''A hide case may name 'replacement': the exact newer line its list now uses for the same slot (hide-rich-item-ad-slot: easylist e006d4e4e9c8, 2026-12-17); it counts for refreshed lists only, never for the bundled set. Do not invent endpoints: add a case only'''),
    ]),
    ("tools/shield/youtube-regression.test.mjs", [
        ('''test("GAP-SH-1: the uBO $method rule''', '''test("BUG-121: a list's own replacement hiding rule counts, only when present, and never for the bundled set", () => {
  const c = cases.cosmetic.find((x) => x.id === "hide-rich-item-ad-slot");
  const easylist = readFileSync(join(here, "lists", "easylist.txt"), "utf8").split(/\\r?\\n/);
  assert.ok(easylist.includes(c.rule));
  const run = (change, name) => {
    const dir = mkdtempSync(join(tmpdir(), "vh-yt-cases-"));
    try {
      writeFileSync(join(dir, "easylist.txt"), easylist.flatMap((line) => line === c.rule ? change : [line]).join("\\n"));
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

test("GAP-SH-1: the uBO $method rule'''),
    ]),
])
