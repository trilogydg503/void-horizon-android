"""Slice 7c: select fixed bundled list recipes before navigation and updates."""
from patch_support import apply

apply([
    ('tools/shield/build.mjs', [
        ('import { canaryFailures, parseHeader } from "./src/list-update.js";',
         'import { canaryFailures, parseHeader } from "./src/list-update.js";\nimport { selectionCanaries } from "./src/list-selection.js";'),
        ('    canaries: CANARIES,', '    canaries: selectionCanaries(CANARIES, lists.map(l => l.title)),'),
        ('canaryFailures(composed.engine, CANARIES, Request)',
         'canaryFailures(composed.engine, selectionCanaries(CANARIES, lists.map(l => l.title)), Request)'),
        ('  writeFileSync(join(dir, "engine-info.json"), JSON.stringify(info, null, 2) + "\\n");', '''  info.selectionVariants = {};
  for (const bits of ["10", "01"]) {
    for (const mode of ["balanced", "strict"]) {
      const set = lists.filter(l => l.title === (bits === "10" ? "EasyList" : "EasyPrivacy") ||
        (mode === "strict" && l.mode === "strict"));
      const extra = dir === debugDir ? debugExtra : null;
      const built = buildEngine(set.map(l => l.title).join(" + ") + " + uBlock YouTube",
        [...set, ubo.list], extra, ubo, dir === debugDir ? [...YOUTUBE_HOSTS, "localhost"] : YOUTUBE_HOSTS,
        dir === debugDir ? fixtureSources(set) : null);
      const engineFile = `engine-${bits}-${mode}.bin`;
      writeFileSync(join(dir, engineFile), built.bytes);
      info.selectionVariants[`${bits}-${mode}`] = { ...built.info, mode, engineFile,
        selectionKey: bits };
    }
  }
  writeFileSync(join(dir, "engine-info.json"), JSON.stringify(info, null, 2) + "\\n");'''),
    ]),
    ('tools/shield/src/updates.js', [
        ('KEYS[channel] + (info.mode === "strict" ? ".strict" : "");',
         'KEYS[channel] + (info.mode === "strict" ? ".strict" : "") + (info.selectionKey ? "." + info.selectionKey : "");'),
        ('await browser.storage.local.remove([KEYS.fixture, `${KEYS.fixture}.strict`, KEYS.channel]);',
         'await browser.storage.local.remove([KEYS.fixture, `${KEYS.fixture}.strict`, KEYS.channel,\n      ...["10", "01"].flatMap(k => [KEYS.fixture + "." + k, KEYS.fixture + ".strict." + k])]);'),
    ]),
    ('tools/shield/src/background.js', [
        ('import { ListUpdater, loadStartupEngine } from "./updates.js";',
         'import { ListUpdater, loadStartupEngine } from "./updates.js";\nimport { DEFAULT_SELECTION, listSelection, selectedRecipe } from "./list-selection.js";'),
        ('          startMode = command.mode === "strict" ? "strict" : "balanced";',
         '          startSelection = listSelection(command.selection);\n          startMode = command.mode === "strict" && startSelection.fanboy ? "strict" : "balanced";'),
        ('let startMode = "balanced";\nconst modeInfo = (info, mode) => (mode === "strict" ? info.strict || null : info);\nasync function loadMode(info, mode) {\n  const target = modeInfo(info, mode);',
         'let startMode = "balanced";\nlet startSelection = DEFAULT_SELECTION;\nconst modeInfo = (info, mode, selection = current?.selection || startSelection) => selectedRecipe(info, mode, selection);\nasync function loadMode(info, mode, selection = current?.selection || startSelection) {\n  const target = modeInfo(info, mode, selection);'),
        ('''// Balanced loads at once, as before; Strict replaces it only when the saved choice asks for it.
const engineLoad = loadAsset("engine-info.json", "json").then(async (info) => ({ info, ...(await loadStartupEngine(info, loadAsset)) }));
const ready = Promise.all([engineLoad, configuration]).then(async ([loaded]) => {
  current = { ...loaded, mode: "balanced", modeFallback: null };
  if (startMode === "strict") {
    const strict = await loadMode(loaded.info, "strict");
    // A Strict engine that cannot start leaves working Balanced rules, reported to the panel.
    if (strict.blocker) current = { ...current, blocker: strict.blocker, state: strict.state, mode: "strict" };
    else current = { ...current, modeFallback: "strict-unavailable" };
  }
  return current;
});''', '''// Metadata may load early; no engine containing a disabled list is ever activated.
const engineLoad = loadAsset("engine-info.json", "json");
const ready = Promise.all([engineLoad, configuration]).then(async ([info]) => {
  let mode = startMode;
  let loaded = await loadMode(info, mode, startSelection);
  let modeFallback = null;
  if (!loaded.blocker && mode === "strict") {
    mode = "balanced";
    modeFallback = "strict-unavailable";
    loaded = await loadMode(info, mode, startSelection);
  }
  if (!loaded.blocker) throw new Error("Selected filter lists did not start");
  current = { ...loaded, info, mode, selection: startSelection, modeFallback };
  return current;
});'''),
        ('const filtersState = () => ({ ...current.state, strictAvailable: !!current.info.strict,',
         'const filtersState = () => ({ ...current.state, selection: current.selection,\n  strictAvailable: current.selection.fanboy && !!current.info.strict,'),
        ('''  const mode = command.mode === "strict" ? "strict" : "balanced";
  const done = (extra) => filtersReport("SHIELD_MODE_RESULT", command.request, extra);''', '''  let mode = command.mode === "strict" ? "strict" : "balanced";
  const done = (extra) => filtersReport("SHIELD_MODE_RESULT", command.request, extra);
  let selection;
  try { selection = listSelection(command.selection ?? current?.selection); }
  catch { return done({ outcome: "failed", reason: "invalid-selection" }); }
  // Disabling Fanboy while Strict is active deliberately returns to Balanced.
  if (!selection.fanboy) {
    if (!command.selection && mode === "strict") return done({ outcome: "failed", reason: "unavailable" });
    mode = "balanced";
  }'''),
        ('  if (mode === current.mode) {',
         '  if (mode === current.mode && JSON.stringify(selection) === JSON.stringify(current.selection)) {'),
        ('const loaded = await loadMode(current.info, mode);',
         'const loaded = await loadMode(current.info, mode, selection);'),
        ('current = { ...current, mode, modeFallback: null };',
         'current = { ...current, mode, selection, modeFallback: null };'),
    ]),
    ('tools/shield/package.json', [
        ('youtube-regression.test.mjs"', 'youtube-regression.test.mjs bundled-integrity.test.mjs list-selection.test.mjs"'),
    ]),
])
