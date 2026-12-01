"""BUG-113: Horizon Shield applies `$popup` rules (desktop BUG-141 parity), Shield side.

The lists' `$popup` rules (src/popup-filters.js) become a second, network-only engine per Shield set:
bundled as popup*.txt beside each engine (hash in engine-info.json), rebuilt by the update worker from
downloaded lists and stored with the update record. Shield answers the app's POPUP check (onNewSession)
and also judges a fresh page-opened tab's first navigation and its redirect hops; a match cancels it and
asks the app to close that tab. Off for the opener's site turns it off; private tabs keep it."""
from patch_support import apply

apply([
    ("tools/shield/build.mjs", [
        ('''//   app/src/main/assets/shield/engine-info.json
''', '''//   app/src/main/assets/shield/engine-info.json
//   app/src/main/assets/shield/popup*.txt         each engine's $popup rules, rewritten (BUG-113)
'''),
        ('''import { LIST_RECIPE, prepareList } from "./src/list-text.js";''',
         '''import { LIST_RECIPE, prepareList } from "./src/list-text.js";
import { buildPopupEngine, composePopupText, POPUP_RECIPE } from "./src/popup-filters.js";'''),
        ('''    engineFormat: ENGINE_VERSION, config: ENGINE_CONFIG, recipe: LIST_RECIPE, order: lists.map((l) => l.title),''',
         '''    engineFormat: ENGINE_VERSION, config: ENGINE_CONFIG, recipe: LIST_RECIPE, popup: POPUP_RECIPE,
    order: lists.map((l) => l.title),'''),
        ('''  const bytes = composed.bytes;
  const info = {
    ruleset: name,
    lists: lists.map((l) => ({ title: l.title, version: l.version, sha256: l.sha256,
      ...(l.expiresHours ? { expiresHours: l.expiresHours } : {}), ...(l.scriptlets ? { scriptlets: true } : {}) })),''',
         '''  const bytes = composed.bytes;
  // BUG-113: the same prepared texts' $popup rules, for the separate pop-up engine.
  const popup = composePopupText(texts, extraText);
  buildPopupEngine(popup.text);
  const easylist = lists.findIndex((l) => l.title === "EasyList");
  if (easylist >= 0 && popup.counts[easylist] < 1000) throw new Error(`${name}: only ${popup.counts[easylist]} EasyList pop-up rules`);
  const info = {
    ruleset: name,
    lists: lists.map((l, i) => ({ title: l.title, version: l.version, sha256: l.sha256,
      ...(l.expiresHours ? { expiresHours: l.expiresHours } : {}), ...(l.scriptlets ? { scriptlets: true } : {}),
      ...(popup.counts[i] ? { popupRules: popup.counts[i] } : {}) })),'''),
        ('''    engineSha256: sha256(bytes),
  };
  return { bytes, info };
}''', '''    engineSha256: sha256(bytes),
  };
  return { bytes, info, popup };
}'''),
        ('''function writeEngine(dir, balanced, strict) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "engine.bin"), balanced.bytes);
  writeFileSync(join(dir, "engine-strict.bin"), strict.bytes);
  const info = { ...balanced.info, strict: { ...strict.info, mode: "strict", engineFile: "engine-strict.bin" } };''',
         '''function writeEngine(dir, balanced, strict) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "engine.bin"), balanced.bytes);
  writeFileSync(join(dir, "engine-strict.bin"), strict.bytes);
  // BUG-113: each engine's pop-up rules beside it, hash-checked at startup like the engine.
  const popupFile = (file, popup) => {
    writeFileSync(join(dir, file), popup.text);
    return { file, sha256: sha256(Buffer.from(popup.text)), rules: popup.rules };
  };
  const info = { ...balanced.info, popup: popupFile("popup.txt", balanced.popup),
    strict: { ...strict.info, mode: "strict", engineFile: "engine-strict.bin", popup: popupFile("popup-strict.txt", strict.popup) } };'''),
        ('''      info.selectionVariants[`${bits}-${mode}`] = { ...built.info, mode, engineFile,
        selectionKey: bits };''', '''      info.selectionVariants[`${bits}-${mode}`] = { ...built.info, mode, engineFile,
        selectionKey: bits, popup: popupFile(`popup-${bits}-${mode}.txt`, built.popup) };'''),
        ('''    console.log(`${i.ruleset}: ${i.networkFilters} network + ${i.cosmeticFilters} cosmetic filters, ` +
      `${bytes.length} bytes -> ${dir.replace(repo, ".")}`);''',
         '''    console.log(`${i.ruleset}: ${i.networkFilters} network + ${i.cosmeticFilters} cosmetic filters, ` +
      `${bytes.length} bytes -> ${dir.replace(repo, ".")}`);
  }
  for (const { info: i, popup } of [balanced, strict]) {
    console.log(`${i.ruleset}: ${popup.rules} pop-up rules (${popup.text.length} bytes)`);'''),
    ]),
    ("tools/shield/src/update-worker.js", [
        ('''import { prepareList } from "./list-text.js";''',
         '''import { prepareList } from "./list-text.js";
import { buildPopupEngine, composePopupText } from "./popup-filters.js";'''),
        ('''  if (composed.bytes.byteLength > MAX_ENGINE_BYTES) return { ok: false, reason: "engine-too-large" };
  const bytes = composed.bytes.slice().buffer; // own, transferable copy''',
         '''  if (composed.bytes.byteLength > MAX_ENGINE_BYTES) return { ok: false, reason: "engine-too-large" };
  // BUG-113: the pop-up rules of the same prepared texts. Each list keeps at least half of the
  // pop-up rules it had in the bundled set, so a download cannot quietly drop them.
  let popup;
  try {
    popup = composePopupText(texts, job.extra);
    buildPopupEngine(popup.text);
  } catch {
    return { ok: false, reason: "parse" };
  }
  if (job.lists.some((l, i) => (l.popupRules || 0) >= 20 && popup.counts[i] * 2 < l.popupRules)) {
    return { ok: false, reason: "too-few-rules" };
  }
  const bytes = composed.bytes.slice().buffer; // own, transferable copy'''),
        ('''    removed,
    parseMs: Date.now() - started,''', '''    removed,
    popup: popup.text,
    popupSha256: await sha256Hex(new TextEncoder().encode(popup.text)),
    popupRules: popup.rules,
    parseMs: Date.now() - started,'''),
    ]),
    ("tools/shield/src/list-update.js", [
        ('''import { canaryList } from "./list-selection.js";
''', '''import { canaryList } from "./list-selection.js";
import { MAX_POPUP_BYTES } from "./popup-filters.js";
'''),
        ('''  if (record.bytes.byteLength > MAX_ENGINE_BYTES) return "damaged";
  const stored = new Map((record.lists || []).map((l) => [l.title, l.version]));''',
         '''  if (record.bytes.byteLength > MAX_ENGINE_BYTES) return "damaged";
  // BUG-113: the set's pop-up rules travel with the engine.
  if (typeof record.popup !== "string" || record.popup.length > MAX_POPUP_BYTES ||
      typeof record.popupSha256 !== "string") return "damaged";
  const stored = new Map((record.lists || []).map((l) => [l.title, l.version]));'''),
    ]),
    ("tools/shield/src/updates.js", [
        ('''} from "./list-update.js";
''', '''} from "./list-update.js";
import { attachPopupEngine, buildPopupEngine } from "./popup-filters.js";
'''),
        ('''    networkFilters, cosmeticFilters, ruleCount: networkFilters + cosmeticFilters,
  };''', '''    networkFilters, cosmeticFilters, ruleCount: networkFilters + cosmeticFilters,
    popupRules: (record ? record.popupRules : info.popup?.rules) || 0,
  };'''),
        ('''  if (canaryFailures(blocker, info.update.canaries, Request).length) throw new Error("bundled-canary");
  return blocker;
}''', '''  if (canaryFailures(blocker, info.update.canaries, Request).length) throw new Error("bundled-canary");
  // BUG-113: the set's pop-up rules, hash-checked like the engine.
  const popup = info.popup ? await loadAsset(info.popup.file, "bytes") : new Uint8Array(0);
  if (info.popup && await sha256Hex(popup) !== info.popup.sha256) throw new Error("bundled-integrity");
  return attachPopupEngine(blocker, buildPopupEngine(new TextDecoder().decode(popup)));
}'''),
        ('''    if (canaryFailures(blocker, info.update.canaries, Request).length) return { problem: "damaged" };
    return { blocker };''', '''    if (canaryFailures(blocker, info.update.canaries, Request).length) return { problem: "damaged" };
    if (await sha256Hex(new TextEncoder().encode(record.popup)) !== record.popupSha256) return { problem: "damaged" };
    return { blocker: attachPopupEngine(blocker, buildPopupEngine(record.popup)) };'''),
        ('''            prep: { trusted: source.trusted === true, excludeYouTube: source.excludeYouTube === true } });''',
         '''            prep: { trusted: source.trusted === true, excludeYouTube: source.excludeYouTube === true },
            popupRules: this.info.lists.find((l) => l.title === source.title)?.popupRules || 0 });'''),
        ('''        if (await sha256Hex(bytes) !== result.sha256) return { outcome: "failed", reason: "parse" };
        blocker = WebExtensionBlocker.deserialize(bytes);''',
         '''        if (await sha256Hex(bytes) !== result.sha256) return { outcome: "failed", reason: "parse" };
        if (await sha256Hex(new TextEncoder().encode(result.popup)) !== result.popupSha256) return { outcome: "failed", reason: "parse" };
        blocker = attachPopupEngine(WebExtensionBlocker.deserialize(bytes), buildPopupEngine(result.popup));'''),
        ('''        cosmeticFilters: result.cosmeticFilters, appliedAt: Date.now(), removed: result.removed,
      };''', '''        cosmeticFilters: result.cosmeticFilters, appliedAt: Date.now(), removed: result.removed,
        popup: result.popup, popupSha256: result.popupSha256, popupRules: result.popupRules,
      };'''),
    ]),
    ("tools/shield/src/background.js", [
        ('''import { SitePolicy, offMatchPatterns } from "./site-policy.js";''',
         '''import { SitePolicy, offMatchPatterns, siteKey } from "./site-policy.js";
import { popupDecision, popupEngineFor } from "./popup-filters.js";'''),
        ('''      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {''',
         '''      } else if (command?.command === 'POPUP' && Number.isInteger(command.request)) {
        runPopup(command);
      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {'''),
        ('''  policy.pages.delete(id);
  inspection.stop(id);''', '''  policy.pages.delete(id);
  popupTabs.delete(id);
  inspection.stop(id);'''),
        ('''    const page = policy.observe(details);
    if (details.type === "main_frame") publish(page);''',
         '''    // Before observe(): whether this is a fresh page-opened tab's first navigation (BUG-113).
    const popupOpener = details.type === "main_frame" ? popupNavigation(details) : null;
    const page = policy.observe(details);
    if (details.type === "main_frame") publish(page);'''),
        ('''    if (policy.disabled(page)) {
      inspect(details, "off", page);
      return {};
    }
    const response = blocker.onBeforeRequest(browser, details) || {};''',
         '''    if (popupOpener) {
      const refused = refusePopupTab(blocker, details, popupOpener, page);
      if (refused) return refused;
    }
    if (policy.disabled(page)) {
      inspect(details, "off", page);
      return {};
    }
    const response = blocker.onBeforeRequest(browser, details) || {};'''),
        ('''async function runCheck(command) {''', '''// Pop-up rules (BUG-113; desktop BUG-141). The lists' $popup rules live in a separate engine
// (popup-filters.js), asked only about page-opened windows, judged against the opener page:
// - the app asks first (POPUP, from onNewSession), so a matching window is never created;
// - a fresh tab's first navigation from a page (window.open then location=, or a redirect hop
//   inside the pop-up) is judged here; a match is cancelled and the app is asked to close the tab.
// Off for the opener's site turns it off; private tabs keep it.
const popupTabs = new Map(); // tabId -> { requestId, opener } for a fresh tab's first navigation
const POPUP_TABS = 64;

function popupNavigation(details) {
  if (details.tabId < 0) return null;
  const known = popupTabs.get(details.tabId);
  if (known) {
    if (known.requestId === details.requestId) return known.opener; // a redirect hop of that navigation
    popupTabs.delete(details.tabId);
    return null;
  }
  // A tab that already had a navigation is not a fresh pop-up; the app's own loads have no originUrl.
  if (policy.pages.has(details.tabId) || !/^https?:/i.test(details.originUrl || "")) return null;
  if (popupTabs.size >= POPUP_TABS) popupTabs.delete(popupTabs.keys().next().value);
  popupTabs.set(details.tabId, { requestId: details.requestId, opener: details.originUrl });
  return details.originUrl;
}

const openerOff = (opener, incognito) => !incognito && policy.off.has(siteKey(opener));

/** Counts a refused pop-up on its opener page, when that page is still the tab's document. */
function countPopup(opener, incognito, key) {
  for (const p of policy.pages.values()) {
    if (p.url === opener && p.private === incognito) {
      if (policy.count(p, key)) publish(p);
      return;
    }
  }
}

function refusePopupTab(blocker, details, opener, page) {
  if (openerOff(opener, !!details.incognito)) return null;
  const decision = popupDecision(popupEngineFor(blocker), opener, details.url);
  if (!decision.block) return null;
  popupTabs.delete(details.tabId);
  inspect(details, "blocked", page);
  countPopup(opener, !!details.incognito, `popup-tab:${details.requestId}`);
  if (!details.incognito) report({ event: "BLOCK", type: "popup", incognito: false, url: details.url });
  // The app closes only a page-opened tab that has not shown a page yet (TabManager).
  browser.tabs.remove(details.tabId).catch(() => {});
  return { cancel: true };
}

async function runPopup(command) {
  let decision = "unavailable";
  let rule = null;
  try {
    await ready;
    const opener = String(command.opener || "");
    const target = String(command.target || "");
    const incognito = command.private === true;
    if (openerOff(opener, incognito)) {
      decision = "allow";
    } else {
      const d = popupDecision(popupEngineFor(current.blocker), opener, target);
      decision = d.block ? "block" : "allow";
      if (d.block) {
        rule = d.rule || null;
        countPopup(opener, incognito, `popup:${command.request}`);
        if (!incognito) report({ event: "BLOCK", type: "popup", incognito: false, url: target });
      }
    }
  } catch {
    decision = "unavailable";
  }
  report({ event: "POPUP_RESULT", request: command.request, decision, ...(rule ? { rule } : {}) });
}

async function runCheck(command) {'''),
    ]),
    ("tools/shield/lists/debug-fixture-test.txt", [
        ('''127.0.0.1##.vh-card:has-text(Sponsored)
''', '''127.0.0.1##.vh-card:has-text(Sponsored)
! BUG-113 pop-up fixtures (tools/fixtures/popup_fixtures.py): pages on 127.0.0.1:8712 open localhost:8711.
||localhost^*/popup-ad/$popup,third-party
'''),
    ]),
    ("tools/shield/update.test.mjs", [
        ('''    sha256: "x", bytes: new Uint8Array(4), lists };
  assert.equal(recordProblem(good, i, ENGINE_VERSION), null);''',
         '''    sha256: "x", bytes: new Uint8Array(4), lists, popup: "||ads.example^$subdocument", popupSha256: "y" };
  assert.equal(recordProblem(good, i, ENGINE_VERSION), null);
  // BUG-113: a record without its pop-up rules (or with oversized ones) is not used.
  assert.equal(recordProblem({ ...good, popup: undefined }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem({ ...good, popupSha256: undefined }, i, ENGINE_VERSION), "damaged");
  assert.equal(recordProblem({ ...good, popup: "x".repeat(1024 * 1024 + 1) }, i, ENGINE_VERSION), "damaged");'''),
    ]),
    ("tools/shield/package.json", [
        ('''list-text.test.mjs''', '''list-text.test.mjs popup-filters.test.mjs'''),
    ]),
])
