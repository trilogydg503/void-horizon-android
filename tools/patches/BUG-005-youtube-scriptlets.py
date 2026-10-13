"""BUG-005: YouTube video ads — uBO scriptlets as MAIN-world document_start scripts.

Owner decision 2026-10-12 (option A, GPL-3.0 approved): bundle uBlock Origin's
scriptlet/redirect resources (Ghostery format, pinned commit) and the YouTube
subset of uBlock filters (tools/shield/youtube-subset.mjs).

Why not Ghostery's built-in path: on Firefox it injects each scriptlet as a
blob: <script> after a background round trip. YouTube enforces nonce +
strict-dynamic, a host allowlist without blob:, and Trusted Types, and its
player data is inline, so that path is blocked or late. Gecko 158 MV2
contentScripts.register() supports world MAIN + runAt document_start +
excludeMatches + cookieStoreId, so the background registers per-host scriptlet
code from the bundled engine: normal browsing excludes Off sites, private
sessions get their own registration. READY waits for registration so the
first gated navigation is covered. Ghostery's late injection is disabled.
"""
from patch_support import apply

BG = "tools/shield/src/background.js"
BUILD = "tools/shield/build.mjs"
POLICY = "tools/shield/src/site-policy.js"
DEBUG_RULES = "tools/shield/lists/debug-fixture-test.txt"
TEST = "tools/shield/test.mjs"
POLICY_TEST = "tools/shield/policy.test.mjs"
MANIFEST = "app/src/main/assets/shield/manifest.json"
STRINGS = "app/src/main/res/values/strings.xml"
STARTUP_TEST = "app/src/androidTest/java/com/voidhorizon/browser/EngineStartupTest.kt"
FIXTURE = "tools/fixtures/shield_fixture_server.py"

if __name__ == "__main__":
    apply([
        (BG, [
            ("// Scriptlets (+js) and $redirect resources are NOT loaded in this version.\n",
             "// Scriptlets (+js) and $redirect resources come from bundled uBlock Origin\n"
             "// resources (BUG-005). Scriptlets run as MAIN-world document_start content\n"
             "// scripts registered from the bundled engine, never from downloaded code.\n"),
            ('import { SitePolicy } from "./site-policy.js";\n',
             'import { parse } from "tldts-experimental";\n'
             'import { SitePolicy, offMatchPatterns } from "./site-policy.js";\n'),
            ("""        const ok = policy.setMode(command);
        if (ok) {
          for (const page of policy.pages.values()) publish(page);
        }
        report({ event: 'MODE_RESULT', request: command.request, ok, offSites: [...policy.off].sort() });""",
             """        const ok = policy.setMode(command);
        if (ok) {
          for (const page of policy.pages.values()) publish(page);
        }
        const done = () => report({ event: 'MODE_RESULT', request: command.request, ok, offSites: [...policy.off].sort() });
        // Scriptlet registrations follow the new Off sites before the result, so a Reload sees them.
        if (ok) ready.then(({ blocker, info }) => refreshScriptlets(blocker, info.scriptletHosts || [])).then(done, done);
        else done();"""),
            ("""  if (policy.disabled(page)) return { active: false, styles: '', scripts: [], extended: [] };
  return blocker.onRuntimeMessage(browser, msg, sender);
});""",
             """  if (policy.disabled(page)) return { active: false, styles: '', scripts: [], extended: [] };
  // Scriptlets come from the MAIN-world registrations below. Ghostery's blob: injection
  // would run late, be refused by strict page CSP, or run the same scriptlet twice.
  const response = await blocker.onRuntimeMessage(browser, msg, sender);
  return response && { ...response, scripts: [] };
});

// MAIN-world scriptlets (BUG-005). They must run before the page's own scripts and
// outside its CSP (YouTube: nonce + strict-dynamic + Trusted Types), so each host's
// scriptlets are registered as a document_start content script in the page world.
// Normal browsing excludes the user's Off sites; private sessions keep protection.
let scriptletHandles = [];
let scriptletQueue = Promise.resolve({ hosts: 0 });

function scriptletCode(blocker, host) {
  const { scripts } = blocker.getCosmeticsFilters({
    url: `https://${host}/`, hostname: host, domain: parse(host).domain || host,
    getBaseRules: false, getInjectionRules: true, getExtendedRules: false,
    getRulesFromDOM: false, getRulesFromHostname: true,
  });
  if (!scripts || scripts.length === 0) return null;
  return scripts.map((s) => `try{(function(){${s}\\n})();}catch(e){}`).join("\\n");
}

function refreshScriptlets(blocker, hosts) {
  scriptletQueue = scriptletQueue.then(async () => {
    const plans = hosts.map((host) => ({ host, code: scriptletCode(blocker, host) })).filter((p) => p.code);
    const excludeMatches = offMatchPatterns(policy.off);
    const next = [];
    try {
      for (const { host, code } of plans) {
        const base = { matches: [`*://${host}/*`], js: [{ code }], runAt: "document_start",
          allFrames: true, matchAboutBlank: true, world: "MAIN" };
        next.push(await browser.contentScripts.register({ ...base, cookieStoreId: "firefox-private" }));
        next.push(await browser.contentScripts.register(excludeMatches.length
          ? { ...base, cookieStoreId: "firefox-default", excludeMatches }
          : { ...base, cookieStoreId: "firefox-default" }));
      }
    } catch (e) {
      for (const handle of next) await handle.unregister().catch(() => {});
      return { hosts: 0, error: String(e) }; // Previous registrations stay active.
    }
    const old = scriptletHandles;
    scriptletHandles = next;
    for (const handle of old) await handle.unregister().catch(() => {});
    return { hosts: plans.length };
  });
  return scriptletQueue;
}"""),
            ("""ready.then(
  ({ info }) =>
    report({
      event: "READY",
      ruleset: info.ruleset,
      ruleCount: info.networkFilters + info.cosmeticFilters,
      lists: info.lists,
    }),
  (err) => report({ event: "FAILED", reason: String(err) })
);""",
             """ready.then(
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
);"""),
        ]),
        (POLICY, [
            ("export class SitePolicy {",
             """/** Match patterns for normal-browsing Off sites, used to exclude scriptlet registrations. */
export function offMatchPatterns(sites) {
  const patterns = [];
  for (const site of [...sites].sort()) {
    patterns.push(`*://${site}/*`);
    if (site !== 'localhost' && !/^[0-9.]+$/.test(site) && !site.includes(':')) patterns.push(`*://*.${site}/*`);
  }
  return patterns;
}

export class SitePolicy {"""),
        ]),
        (BUILD, [
            ("//   app/src/debug/assets/shield/engine-info.json\n",
             "//   app/src/debug/assets/shield/engine-info.json\n"
             "//   tools/shield/lists/ubo/youtube-subset.txt    generated uBO YouTube subset (review aid)\n"),
            ('import { ENGINE_VERSION, parseFilters } from "@ghostery/adblocker";\n',
             'import { ENGINE_VERSION, parseFilters } from "@ghostery/adblocker";\n'
             'import { extractYouTubeRules, YOUTUBE_HOSTS } from "./youtube-subset.mjs";\n'),
            ("""function buildEngine(name, lists, extraText) {
  const text = lists.map((l) => l.text).join("\\n") + (extraText ? "\\n" + extraText : "");
  const engine = WebExtensionBlocker.parse(text, ENGINE_CONFIG);
""",
             """// uBlock Origin inputs (BUG-005): pinned Ghostery mirror, hash-checked. Only the
// YouTube subset of the filter files is compiled; resources.json carries the scriptlets.
function loadUbo() {
  const dir = join(here, "lists", "ubo");
  const meta = JSON.parse(read(join(dir, "SOURCES.json")));
  const texts = new Map();
  for (const f of meta.files) {
    const bytes = readFileSync(join(dir, f.file));
    if (sha256(bytes) !== f.sha256) throw new Error(`ubo/${f.file}: sha256 does not match SOURCES.json`);
    texts.set(f.file, bytes.toString("utf8").replace(/^\\uFEFF/, ""));
  }
  const filterFiles = meta.files.filter((f) => f.file.endsWith(".txt")).map((f) => ({ name: f.file, text: texts.get(f.file) }));
  const subset = extractYouTubeRules(filterFiles);
  const text = [
    "! Title: uBlock filters - YouTube subset (generated by tools/shield/youtube-subset.mjs; do not edit)",
    `! Source: ${meta.source}`,
    `! License: ${meta.license}`,
  ].join("\\n") + "\\n" + subset.text;
  return {
    list: { title: "uBlock filters (YouTube subset)", version: `${meta.release} · ${meta.commit.slice(0, 12)}`,
      sha256: sha256(Buffer.from(text)), text, scriptlets: true },
    resources: texts.get("resources.json"),
    resourcesSha256: meta.files.find((f) => f.file === "resources.json").sha256,
    subset,
  };
}

function buildEngine(name, lists, extraText, ubo, scriptletHosts) {
  const text = lists.map((l) => l.text).join("\\n") + (extraText ? "\\n" + extraText : "");
  const engine = WebExtensionBlocker.parse(text, ENGINE_CONFIG);
  engine.updateResources(ubo.resources, ubo.resourcesSha256);
"""),
            ("    lists: lists.map((l) => ({ title: l.title, version: l.version, sha256: l.sha256 })),",
             "    lists: lists.map((l) => ({ title: l.title, version: l.version, sha256: l.sha256, ...(l.scriptlets ? { scriptlets: true } : {}) })),"),
            ("""    scriptlets: false,
    redirectResources: false,
""",
             """    scriptlets: true,
    redirectResources: true,
    resourcesSha256: ubo.resourcesSha256,
    scriptletHosts,
"""),
            ("""const lists = loadLists();
const mainDir = join(repo, "app", "src", "main", "assets", "shield");
const debugDir = join(repo, "app", "src", "debug", "assets", "shield");
writeEngine(mainDir, buildEngine("EasyList + EasyPrivacy", lists));
writeEngine(
  debugDir,
  buildEngine("EasyList + EasyPrivacy + debug fixture rules", lists, read(join(here, "lists", "debug-fixture-test.txt")))
);""",
             """const lists = loadLists();
const ubo = loadUbo();
writeFileSync(join(here, "lists", "ubo", "youtube-subset.txt"), ubo.list.text);
console.log(`uBlock filters YouTube subset: ${ubo.subset.rules} rules ${JSON.stringify(ubo.subset.perFile)}`);
const mainDir = join(repo, "app", "src", "main", "assets", "shield");
const debugDir = join(repo, "app", "src", "debug", "assets", "shield");
writeEngine(mainDir, buildEngine("EasyList + EasyPrivacy + uBlock YouTube", [...lists, ubo.list], null, ubo, YOUTUBE_HOSTS));
writeEngine(
  debugDir,
  buildEngine("EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules", [...lists, ubo.list],
    read(join(here, "lists", "debug-fixture-test.txt")), ubo, [...YOUTUBE_HOSTS, "localhost"])
);"""),
        ]),
        (DEBUG_RULES, [
            ("localhost##.ad-banner",
             "localhost##.ad-banner\n"
             "! BUG-005: scriptlet fixture (tools/fixtures/shield_fixture_server.py /scriptlet.html)\n"
             "localhost##+js(set, ytInitialPlayerResponse.adPlacements, undefined)\n"
             "localhost##+js(json-prune, playerResponse.adPlacements)"),
        ]),
        (TEST, [
            ('import { Request } from "@ghostery/adblocker";\n',
             'import { Request } from "@ghostery/adblocker";\n'
             'import { selectRule, YOUTUBE_HOSTS } from "./youtube-subset.mjs";\n'),
            ("console.log(`${passed} tests passed`);",
             """const scriptsFor = (engine, hostname, domain) =>
  engine.getCosmeticsFilters({
    url: `https://${hostname}/watch?v=x`, hostname, domain,
    getBaseRules: false, getInjectionRules: true, getExtendedRules: false,
    getRulesFromDOM: false, getRulesFromHostname: true,
  }).scripts.join("\\n");
const info = (variant) => JSON.parse(readFileSync(join(repo, "app", "src", variant, "assets", "shield", "engine-info.json"), "utf8"));

test("BUG-005: m.youtube.com gets player-ad scriptlets from the bundled resources", () => {
  const s = scriptsFor(release, "m.youtube.com", "youtube.com");
  assert.match(s, /ytInitialPlayerResponse/);
  assert.match(s, /adPlacements/);
  assert.match(s, /function jsonPrune|jsonPruneFn|json-prune/i);
});
test("BUG-005: scriptlets stay on YouTube (no other site, no generic)", () => {
  assert.equal(scriptsFor(release, "example.com", "example.com"), "");
  assert.equal(scriptsFor(release, "www.google.com", "google.com"), "");
  assert.equal(scriptsFor(release, "localhost", "localhost"), "");
});
test("BUG-005: uBO YouTube network rule blocks m.youtube.com ad.js; video data stays allowed", () => {
  assert.equal(blocked(release, "https://m.youtube.com/s/player/ad.js", "https://m.youtube.com/watch?v=x", "script"), true);
  assert.equal(blocked(release, "https://rr1---sn-abc.googlevideo.com/videoplayback?expire=1760000000&id=x", "https://m.youtube.com/watch?v=x", "xmlhttprequest"), false);
  assert.equal(blocked(release, "https://m.youtube.com/youtubei/v1/player?prettyPrint=false", "https://m.youtube.com/watch?v=x", "xmlhttprequest"), false);
});
test("BUG-005: engine-info declares scriptlets and the exact registration hosts", () => {
  assert.equal(info("main").scriptlets, true);
  assert.deepEqual(info("main").scriptletHosts, YOUTUBE_HOSTS);
  assert.deepEqual(info("debug").scriptletHosts, [...YOUTUBE_HOSTS, "localhost"]);
  assert.equal(info("main").lists.filter((l) => l.scriptlets).length, 1);
});
test("BUG-005: debug fixture scriptlets on localhost only in the debug engine", () => {
  const s = scriptsFor(debug, "localhost", "localhost");
  assert.match(s, /ytInitialPlayerResponse/);
  assert.match(s, /jsonPrune/);
  assert.match(s, /`playerResponse\\\\\\.adPlacements`/);
});
test("BUG-005: subset selection narrows shared rules to YouTube", () => {
  assert.equal(selectRule("example.org,youtube.com##+js(set, a, 1)"), "youtube.com##+js(set, a, 1)");
  assert.equal(selectRule("kissasian.*>>,~google.com,~youtube.com##+js(nowoif)"), null);
  assert.equal(selectRule("youtubedownloader.*##+js(nowoif)"), null);
  assert.equal(selectRule("||x.example^$xhr,domain=a.com|m.youtube.com"), "||x.example^$xhr,domain=m.youtube.com");
  assert.equal(selectRule("||youtube.com/embed/$frame,domain=bestcash2020.com"), null);
  assert.equal(selectRule("||m.youtube.com/*/ad.js$script"), "||m.youtube.com/*/ad.js$script");
  assert.equal(selectRule("##.generic-ad"), null);
});

console.log(`${passed} tests passed`);"""),
        ]),
        (POLICY_TEST, [
            ("import { SitePolicy, siteKey } from './src/site-policy.js';\n",
             """import { SitePolicy, offMatchPatterns, siteKey } from './src/site-policy.js';

test('BUG-005: Off sites become scriptlet exclusion patterns (subdomains for domains, exact for IP/localhost)', () => {
  assert.deepEqual(offMatchPatterns(new Set(['youtube.com', 'localhost', '127.0.0.1'])),
    ['*://127.0.0.1/*', '*://localhost/*', '*://youtube.com/*', '*://*.youtube.com/*']);
  assert.deepEqual(offMatchPatterns(new Set()), []);
});
"""),
        ]),
        (MANIFEST, [
            ('"version": "0.3.4"', '"version": "0.4.0"'),
            ('with bundled EasyList + EasyPrivacy."',
             'with bundled EasyList + EasyPrivacy and uBlock Origin YouTube rules/scriptlets (GPL-3.0)."'),
        ]),
        (STRINGS, [
            ('<string name="shield_mode_balanced">Balanced · EasyList + EasyPrivacy</string>',
             '<string name="shield_mode_balanced">Balanced · EasyList + EasyPrivacy + uBlock YouTube rules</string>'),
        ]),
        (STARTUP_TEST, [
            ('"EasyList + EasyPrivacy + debug fixture rules"',
             '"EasyList + EasyPrivacy + uBlock YouTube + debug fixture rules"'),
        ]),
        (FIXTURE, [
            ("import json\n", "import json\nimport secrets\n"),
            ("""SW_JS = (""",
             """def scriptlet_page(run, nonce):
    \"\"\"BUG-005: YouTube-shaped inline player data, read in the same inline script.

    The page reports whether the ad fields survived. Only a scriptlet that ran
    before this script (document_start, page world) can make them 'absent'.
    \"\"\"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>scriptlet: pending</title>"
        f"<script nonce='{nonce}'>"
        "var ytInitialPlayerResponse = {\\"videoDetails\\":{\\"videoId\\":\\"fixture\\"},"
        "\\"adPlacements\\":[{\\"ad\\":1}],\\"playerAds\\":[{\\"ad\\":1}]};"
        "(function(){"
        "var r=window.ytInitialPlayerResponse||{};"
        "var setState=r.adPlacements?'present':'absent';"
        "var video=r.videoDetails?'kept':'lost';"
        "var p=JSON.parse('{\\"playerResponse\\":{\\"adPlacements\\":[1],\\"videoDetails\\":{\\"videoId\\":\\"fixture\\"}}}');"
        "var prune=p.playerResponse.adPlacements?'present':'absent';"
        "var pvideo=p.playerResponse.videoDetails?'kept':'lost';"
        "var state='set='+setState+' prune='+prune+' video='+video+'/'+pvideo;"
        f"document.title='scriptlet {run}: '+state;"
        f"new Image().src='{THIRD}/ok/scriptlet-report?run={run}&case=scriptlet&state='+encodeURIComponent(state);"
        "})();</script></head><body><p>Scriptlet fixture: see the page title.</p></body></html>"
    )


def scriptlet_csp(nonce):
    \"\"\"YouTube's three enforced policies (2026-10-12), adapted to the fixture host.\"\"\"
    return {"Content-Security-Policy": ", ".join([
        f"script-src 'unsafe-eval' 'self' 'unsafe-inline' {FIRST}",
        f"base-uri 'self';object-src 'none';script-src 'nonce-{nonce}' 'unsafe-inline' 'strict-dynamic' https: http: 'unsafe-eval'",
        "require-trusted-types-for 'script'",
    ])}


SW_JS = ("""),
            ("""        if not third:
            pages = case_pages(run)""",
             """        if not third:
            if p == "/scriptlet.html":
                nonce = secrets.token_urlsafe(16)
                return self.send(200, "text/html; charset=utf-8", scriptlet_page(run, nonce).encode(),
                                 scriptlet_csp(nonce))
            pages = case_pages(run)"""),
        ]),
    ])
