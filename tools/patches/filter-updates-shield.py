"""In-app filter list updates, extension side (owner approval 2026-10-14: easylist.to,
automatic while the app is open + Check now).

background.js: the engine in use becomes a swappable `current` chosen at startup by
updates.js (stored update -> previous -> bundled); UPDATE / UPDATE_TEST control-port
commands. build.mjs: shared engine recipe (src/engine-compose.js), canary gate,
update plan in engine-info.json, bundled updater inputs, worker bundle. Manifests:
"storage" permission, Shield 0.5.0. package.json: run update.test.mjs.
"""
from patch_support import apply

BG = "tools/shield/src/background.js"
BUILD = "tools/shield/build.mjs"

READY_OLD = """ready.then(
  async ({ blocker, info }) => {
    // READY waits for the scriptlet registrations, so the first gated navigation has them.
    const scriptlets = await refreshScriptlets(blocker, info.scriptletHosts || []);
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: info.networkFilters + info.cosmeticFilters,
      lists: info.lists.map((l) =>
        l.scriptlets && scriptlets.error ? { ...l, version: `${l.version} · scriptlets unavailable` } : l),
      scriptletHosts: scriptlets.hosts,
    });
  },
  (err) => report({ event: "FAILED", reason: String(err) })
);
"""

READY_NEW = """let scriptletError = null;
const listLabels = (state) => state.lists.map((l) =>
  l.scriptlets && scriptletError ? { ...l, version: `${l.version} · scriptlets unavailable` } : l);

ready.then(
  async ({ blocker, info, state }) => {
    // READY waits for the scriptlet registrations, so the first gated navigation has them.
    const scriptlets = await refreshScriptlets(blocker, info.scriptletHosts || []);
    scriptletError = scriptlets.error || null;
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: state.ruleCount,
      lists: listLabels(state),
      scriptletHosts: scriptlets.hosts,
      filters: state,
    });
  },
  (err) => report({ event: "FAILED", reason: String(err) })
);

// In-app list updates (updates.js). Started only by the app's control port; one at a time.
async function activate(blocker, state) {
  // New scriptlet registrations first; a failure keeps the previous (same bundled uBO) set.
  const scriptlets = await refreshScriptlets(blocker, current.info.scriptletHosts || []);
  if (!scriptlets.error) scriptletError = null;
  current = { ...current, blocker, state };
}

let updater = null;
ready.then(({ info }) => {
  updater = new ListUpdater({ info, loadAsset, getActive: () => current, activate });
}, () => {});

function filtersReport(event, request, extra) {
  report({ event, request, ...extra, filters: current?.state || null,
    ruleCount: current?.state.ruleCount || 0, lists: current ? listLabels(current.state) : [] });
}

async function runUpdate(command) {
  if (!updater) return filtersReport("UPDATE_RESULT", command.request, { outcome: "failed", reason: "starting" });
  const result = await updater.run({ channel: command.channel === "fixture" ? "fixture" : "live",
    scenario: command.scenario, timeoutMs: command.timeoutMs });
  filtersReport("UPDATE_RESULT", command.request, result);
}

// Debug builds only (fixture sources in engine-info): reset, damage or reload stored updates.
async function runTestHook(command) {
  if (!updater?.fixtureAllowed() || updater.busy) return filtersReport("UPDATE_TEST_RESULT", command.request, { ok: false });
  let ok = false;
  try {
    if (command.action === "corrupt") ok = await updater.corruptFixture(command.slot);
    else if (command.action === "reset" || command.action === "reload") {
      ok = command.action === "reload" || await updater.resetFixture();
      if (ok) {
        updater.busy = true;
        try {
          const loaded = await loadStartupEngine(current.info, loadAsset);
          await activate(loaded.blocker, loaded.state);
        } finally {
          updater.busy = false;
        }
      }
    }
  } catch {
    ok = false;
  }
  filtersReport("UPDATE_TEST_RESULT", command.request, { ok });
}
"""

ENGINE_CONFIG_OLD = """export const ENGINE_CONFIG = {
  loadNetworkFilters: true,
  loadExceptionFilters: true,
  loadCosmeticFilters: true,
  loadGenericCosmeticsFilters: true,
  loadExtendedSelectors: true,
  loadPreprocessors: true,
  // Only onBeforeRequest is wired; CSP filters would need onHeadersReceived.
  loadCSPFilters: false,
  enableHtmlFiltering: false,
  enablePushInjectionsOnNavigationEvents: false,
  enableMutationObserver: true,
  integrityCheck: true,
  debug: false,
};
"""

BUILD_ENGINE_OLD = """function buildEngine(name, lists, extraText, ubo, scriptletHosts) {
  const text = lists.map((l) => l.text).join("\\n") + (extraText ? "\\n" + extraText : "");
  const engine = WebExtensionBlocker.parse(text, ENGINE_CONFIG);
  engine.updateResources(ubo.resources, ubo.resourcesSha256);
  const bytes = engine.serialize();
  const { networkFilters, cosmeticFilters } = parseFilters(text, ENGINE_CONFIG);
  const info = {
    ruleset: name,
    lists: lists.map((l) => ({ title: l.title, version: l.version, sha256: l.sha256, ...(l.scriptlets ? { scriptlets: true } : {}) })),
    networkFilters: networkFilters.length,
    cosmeticFilters: cosmeticFilters.length,
    engine: `@ghostery/adblocker ${ghosteryVersion} (engine format ${ENGINE_VERSION})`,
    scriptlets: true,
    redirectResources: true,
    resourcesSha256: ubo.resourcesSha256,
    scriptletHosts,
    engineSha256: sha256(bytes),
  };
  return { bytes, info };
}
"""

BUILD_ENGINE_NEW = """// Canary requests every engine (bundled or downloaded) must block/allow; see src/list-update.js.
const CANARIES = JSON.parse(read(join(here, "update-canaries.json"))).canaries;

/**
 * What the in-app updater needs to rebuild this engine from newer EasyList/EasyPrivacy:
 * the bundled inputs (uBO subset, resources, debug extra), their composition hash (a stored
 * update made from other inputs is not used) and the approved download sources.
 */
function updatePlan(lists, extraText, ubo, fixtureSources) {
  const composition = sha256(Buffer.from(JSON.stringify({
    engineFormat: ENGINE_VERSION, config: ENGINE_CONFIG, order: lists.map((l) => l.title),
    ubo: ubo.list.sha256, resources: ubo.resourcesSha256, extra: extraText ? sha256(Buffer.from(extraText)) : null,
  })));
  return {
    composition,
    inputs: { uboSubset: "update/ubo-youtube-subset.txt", resources: "update/resources.json",
      extra: extraText ? "update/extra.txt" : null },
    sources: lists.filter((l) => l.url).map((l) => ({ title: l.title, url: l.url })),
    ...(fixtureSources ? { fixtureSources } : {}),
    canaries: CANARIES,
  };
}

function buildEngine(name, lists, extraText, ubo, scriptletHosts, fixtureSources) {
  const composed = composeEngine(composeText(lists.map((l) => l.text), extraText), ubo.resources, ubo.resourcesSha256);
  const failed = canaryFailures(composed.engine, CANARIES, Request);
  if (failed.length) throw new Error(`${name}: canaries failed: ${failed.map((c) => c.url).join(", ")}`);
  const bytes = composed.bytes;
  const info = {
    ruleset: name,
    lists: lists.map((l) => ({ title: l.title, version: l.version, sha256: l.sha256,
      ...(l.expiresHours ? { expiresHours: l.expiresHours } : {}), ...(l.scriptlets ? { scriptlets: true } : {}) })),
    networkFilters: composed.networkFilters,
    cosmeticFilters: composed.cosmeticFilters,
    engine: `@ghostery/adblocker ${ghosteryVersion} (engine format ${ENGINE_VERSION})`,
    scriptlets: true,
    redirectResources: true,
    resourcesSha256: ubo.resourcesSha256,
    scriptletHosts,
    update: updatePlan(lists, extraText, ubo, fixtureSources),
    engineSha256: sha256(bytes),
  };
  return { bytes, info };
}
"""

MAIN_OLD = """writeEngine(mainDir, buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...lists, ubo.list], null, ubo, YOUTUBE_HOSTS));
writeEngine(
  debugDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...lists, ubo.list],
    read(join(here, "lists", "debug-fixture-test.txt")), ubo, [...YOUTUBE_HOSTS, "localhost"])
);
await bundle("background.js", join(mainDir, "background.js"));
await bundle("content.js", join(mainDir, "content.js"));
"""

MAIN_NEW = """const debugExtra = read(join(here, "lists", "debug-fixture-test.txt"));
// Debug-only list fixture server (tools/fixtures/list_update_server.py, port 8714) for updater tests.
const FIXTURE_SOURCES = lists.map((l) => ({ title: l.title, url: `http://localhost:8714/lists/{scenario}/${l.file}` }));
writeEngine(mainDir, buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...lists, ubo.list], null, ubo, YOUTUBE_HOSTS));
writeEngine(
  debugDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...lists, ubo.list],
    debugExtra, ubo, [...YOUTUBE_HOSTS, "localhost"], FIXTURE_SOURCES)
);
writeInput(mainDir, "update/ubo-youtube-subset.txt", ubo.list.text);
writeInput(mainDir, "update/resources.json", ubo.resources);
writeInput(debugDir, "update/extra.txt", debugExtra);
await bundle("background.js", join(mainDir, "background.js"));
await bundle("content.js", join(mainDir, "content.js"));
await bundle("update-worker.js", join(mainDir, "update-worker.js"));
"""

apply([
    (BG, [
        ("// build.mjs serializes from the bundled EasyList + EasyPrivacy. Nothing is\n"
         "// downloaded at runtime: no fromPrebuilt*/fromLists helpers are used.\n",
         "// build.mjs serializes from the bundled EasyList + EasyPrivacy. Newer lists come\n"
         "// only from the approved sources in engine-info.json, through updates.js (validated,\n"
         "// parsed in a worker, swapped atomically); no fromPrebuilt*/fromLists helpers are used.\n"),
        ('import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";\n'
         'import { parse } from "tldts-experimental";\n'
         'import { SitePolicy, offMatchPatterns } from "./site-policy.js";\n',
         'import { parse } from "tldts-experimental";\n'
         'import { SitePolicy, offMatchPatterns } from "./site-policy.js";\n'
         'import { ListUpdater, loadStartupEngine } from "./updates.js";\n'),
        ("        if (ok) ready.then(({ blocker, info }) => refreshScriptlets(blocker, info.scriptletHosts || [])).then(done, done);\n"
         "        else done();\n"
         "      }\n"
         "    });\n",
         "        if (ok) ready.then(() => refreshScriptlets(current.blocker, current.info.scriptletHosts || [])).then(done, done);\n"
         "        else done();\n"
         "      } else if (command?.command === 'UPDATE' && Number.isInteger(command.request)) {\n"
         "        runUpdate(command);\n"
         "      } else if (command?.command === 'UPDATE_TEST' && Number.isInteger(command.request)) {\n"
         "        runTestHook(command);\n"
         "      }\n"
         "    });\n"),
        ('  return kind === "json" ? response.json() : new Uint8Array(await response.arrayBuffer());\n',
         '  if (kind === "json") return response.json();\n'
         '  if (kind === "text") return response.text();\n'
         '  return new Uint8Array(await response.arrayBuffer());\n'),
        ('const ready = Promise.all([loadAsset("engine.bin", "bytes"), loadAsset("engine-info.json", "json"), configuration]).then(\n'
         '  ([bytes, info]) => ({ blocker: WebExtensionBlocker.deserialize(bytes), info })\n'
         ');\n',
         '// The engine in use: { blocker, info, state }. A list update swaps it as one assignment.\n'
         'let current = null;\n'
         'const engineLoad = loadAsset("engine-info.json", "json").then(async (info) => ({ info, ...(await loadStartupEngine(info, loadAsset)) }));\n'
         'const ready = Promise.all([engineLoad, configuration]).then(([loaded]) => { current = loaded; return loaded; });\n'),
        ("    try {\n"
         "      ({ blocker } = await ready);\n"
         "    } catch (e) {\n",
         "    try {\n"
         "      await ready;\n"
         "      ({ blocker } = current); // whichever engine is active now, after any list update\n"
         "    } catch (e) {\n"),
        ("  const { blocker } = await ready;\n"
         "  const page = policy.pages.get(sender.tab?.id);\n",
         "  await ready;\n"
         "  const { blocker } = current;\n"
         "  const page = policy.pages.get(sender.tab?.id);\n"),
        (READY_OLD, READY_NEW),
    ]),
    (BUILD, [
        ("//   app/src/main/assets/shield/content.js        bundled src/content.js\n",
         "//   app/src/main/assets/shield/content.js        bundled src/content.js\n"
         "//   app/src/main/assets/shield/update-worker.js  bundled src/update-worker.js (in-app list updates)\n"
         "//   app/src/main/assets/shield/update/           bundled inputs the updater recombines with new lists\n"),
        ("//   app/src/debug/assets/shield/engine-info.json\n",
         "//   app/src/debug/assets/shield/engine-info.json\n"
         "//   app/src/debug/assets/shield/update/extra.txt debug fixture rules for in-app updates\n"),
        ('import * as esbuild from "esbuild";\n'
         'import { WebExtensionBlocker } from "@ghostery/adblocker-webextension";\n'
         'import { ENGINE_VERSION, parseFilters } from "@ghostery/adblocker";\n'
         'import { extractYouTubeRules, YOUTUBE_HOSTS } from "./youtube-subset.mjs";\n',
         'import * as esbuild from "esbuild";\n'
         'import { ENGINE_VERSION, Request } from "@ghostery/adblocker";\n'
         'import { extractYouTubeRules, YOUTUBE_HOSTS } from "./youtube-subset.mjs";\n'
         'import { composeEngine, composeText, ENGINE_CONFIG } from "./src/engine-compose.js";\n'
         'import { canaryFailures, parseHeader } from "./src/list-update.js";\n'),
        (ENGINE_CONFIG_OLD,
         "export { ENGINE_CONFIG }; // defined in src/engine-compose.js, shared with the in-app updater\n"),
        ("    return { ...s, text };\n",
         "    return { ...s, text, expiresHours: parseHeader(text)?.expiresHours ?? null };\n"),
        (BUILD_ENGINE_OLD, BUILD_ENGINE_NEW),
        ("async function bundle(entry, outfile) {\n",
         "function writeInput(dir, name, text) {\n"
         "  mkdirSync(dirname(join(dir, name)), { recursive: true });\n"
         "  writeFileSync(join(dir, name), text);\n"
         "}\n\n"
         "async function bundle(entry, outfile) {\n"),
        (MAIN_OLD, MAIN_NEW),
    ]),
    ("app/src/main/assets/shield/manifest.json", [
        ('  "version": "0.4.3",\n', '  "version": "0.5.0",\n'),
        ("Ghostery adblocker engine (MPL-2.0) with bundled EasyList + EasyPrivacy and",
         "Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to) and"),
        ('    "geckoViewAddons"\n  ],\n', '    "geckoViewAddons",\n    "storage"\n  ],\n'),
    ]),
    ("app/src/debug/assets/shield/manifest.json", [
        ('  "version": "0.4.3",\n', '  "version": "0.5.0",\n'),
        ("Ghostery adblocker engine (MPL-2.0) with bundled EasyList + EasyPrivacy and",
         "Ghostery adblocker engine (MPL-2.0) with EasyList + EasyPrivacy (bundled; updated in the app from easylist.to) and"),
        ('    "nativeMessaging", "nativeMessagingFromContent", "geckoViewAddons"\n  ],\n',
         '    "nativeMessaging", "nativeMessagingFromContent", "geckoViewAddons", "storage"\n  ],\n'),
    ]),
    ("tools/shield/package.json", [
        ('"test": "node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs"',
         '"test": "node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs update.test.mjs"'),
    ]),
])
