// Horizon Shield pop-up rules (BUG-113; desktop BUG-141 parity).
//
// EasyList and uBlock filters name pop-up ad servers with `$popup` rules. Ghostery 2.20.1 has no
// `popup` request type and drops every such line when it parses a list, so none of them ran. This
// module takes those rules out of each prepared list text and rewrites them as `$subdocument` rules
// for a second, network-only engine. That engine is asked only about page-opened windows (the app's
// onNewSession and a fresh pop-up tab's first navigation), never about ordinary requests, so the
// rewrite cannot block a real frame.
//
// Why `subdocument`: Ghostery treats a main_frame request as first-party, so `$popup,third-party`
// would never match. `subdocument` keeps party (`third-party`) and opener scoping (`domain=`) with
// their list meaning, judged against the opener page.
//
// Pure text processing: list content is data, never executed.
import { FiltersEngine, Request } from "@ghostery/adblocker";

/** Changes the rewritten rule format: part of the update composition hash. */
export const POPUP_RECIPE = "popup-1";
/** The request type every rewritten rule uses (see above). */
export const POPUP_RULE_TYPE = "subdocument";
/** Upper bound for one engine's pop-up rule text (bundled ~80 KB). */
export const MAX_POPUP_BYTES = 1024 * 1024;

/** Content-type options; a pop-up rule's own types are replaced by the single pop-up type. */
const CONTENT_TYPES = new Set([
  "all", "image", "media", "object", "object-subrequest", "other", "ping", "beacon", "script", "css", "stylesheet",
  "frame", "subdocument", "xhr", "xmlhttprequest", "websocket", "font", "doc", "document", "popup", "popunder",
  "webrtc", "genericblock", "generichide", "elemhide", "specifichide", "ghide", "shide", "ehide",
]);

/** Options that make a rule something other than block/allow; such pop-up lines are skipped. */
const NOT_BLOCK_OR_ALLOW = /^(csp|redirect|redirect-rule|removeparam|queryprune|replace|header|permissions|urltransform|uritransform|rewrite|empty|mp4)(=|$)/;

/** Cosmetic and scriptlet separators: such lines are never network rules. */
const COSMETIC = /#[@?$%]?#|#\+js|#@\+js|\$\$|\$@\$/;

/** Network-only parse: the pop-up engine never needs cosmetics, CSP or scriptlets. */
export const POPUP_CONFIG = Object.freeze({
  loadNetworkFilters: true, loadExceptionFilters: true, loadCosmeticFilters: false,
  loadGenericCosmeticsFilters: false, loadExtendedSelectors: false, loadCSPFilters: false,
  loadPreprocessors: false, enableHtmlFiltering: false, debug: false,
});

/** `domain=`/`from=` naming at least one site positively (not only `~excluded` ones). */
function namesOpenerSite(option) {
  const match = /^(?:domain|from)=(.+)$/.exec(option);
  return match !== null && match[1].split("|").some((site) => site !== "" && !site.startsWith("~"));
}

/** Rewrites one list line, or returns null when it is not a usable `$popup` rule. */
export function popupRule(raw) {
  const line = String(raw).trim();
  if (line === "" || line.startsWith("!") || line.startsWith("[") || COSMETIC.test(line)) return null;
  const dollar = line.lastIndexOf("$");
  if (dollar < 0) return null;
  const options = line.slice(dollar + 1).split(",").map((option) => option.trim());
  if (!options.includes("popup")) return null;
  const kept = [];
  for (const option of options) {
    if (option === "" || NOT_BLOCK_OR_ALLOW.test(option)) return null;
    if (!CONTENT_TYPES.has(option.replace(/^~/, ""))) kept.push(option);
  }
  // No address pattern ("$popup,third-party,domain=site.example") means "pop-ups opened from these
  // sites": it must name an opener site, or it would refuse every pop-up anywhere.
  if (dollar === 0 && !kept.some(namesOpenerSite)) return null;
  return `${line.slice(0, dollar)}$${[...kept, POPUP_RULE_TYPE].join(",")}`;
}

/**
 * Every usable `$popup` rule of an already prepared list text (list-text.js has resolved `!#if`
 * and removed uBlock filters' YouTube rules), rewritten for the pop-up engine.
 */
export function popupFilterText(text) {
  const rules = [];
  for (const line of String(text || "").split("\n")) {
    const rule = popupRule(line);
    if (rule !== null) rules.push(rule);
  }
  return { text: rules.join("\n"), count: rules.length };
}

/**
 * One Shield set's pop-up rule text, in the same order as its main engine: each prepared list, then
 * the debug fixture rules (`extraText`, debug builds only). Shared by build.mjs and the update worker.
 */
export function composePopupText(texts, extraText) {
  const parts = texts.map((t) => popupFilterText(t));
  const extra = extraText ? popupFilterText(extraText) : { text: "", count: 0 };
  const text = [...parts, extra].map((p) => p.text).filter(Boolean).join("\n");
  if (text.length > MAX_POPUP_BYTES) throw new Error("popup rules too large");
  return { text, counts: parts.map((p) => p.count), rules: parts.reduce((n, p) => n + p.count, 0) + extra.count };
}

/** The pop-up engine for one Shield set; empty text gives an engine that refuses nothing. */
export function buildPopupEngine(text) {
  return FiltersEngine.parse(String(text || ""), POPUP_CONFIG);
}

/** Shows an engine rule in list terms: the internal pop-up type reads as `popup` again. */
export function popupRuleLabel(rule) {
  if (!rule) return null;
  const dollar = rule.lastIndexOf("$");
  if (dollar < 0) return rule;
  const options = rule.slice(dollar + 1).split(",").map((o) => (o === POPUP_RULE_TYPE || o === "frame" ? "popup" : o));
  return `${rule.slice(0, dollar)}$${options.join(",")}`;
}

const httpUrl = (value) => {
  try { return ["http:", "https:"].includes(new URL(value).protocol); } catch { return false; }
};

/**
 * May a page at `opener` open a window at `target`? Only http(s) targets opened from an http(s)
 * page are judged; anything else (about:blank, a blank opener) is left to the later navigation.
 */
export function popupDecision(engine, opener, target) {
  if (!engine || !httpUrl(opener) || !httpUrl(target)) return { block: false };
  const result = engine.match(Request.fromRawDetails({ url: target, sourceUrl: opener, type: "sub_frame" }));
  return result.match === true
    ? { block: true, rule: popupRuleLabel(result.filter ? result.filter.toString() : null) }
    : { block: false };
}

// The pop-up engine that belongs to each main engine object (bundled, stored or just updated), so
// every path that hands an engine around (startup, update, revert) carries its pop-up rules along.
const popupEngines = new WeakMap();
/**
 * BUG-115: a .onion/.i2p address, which the app never loads (it needs a separate network). A private tab's
 * refused window to one opens as a hidden throwaway session; background.js cancels its first request here
 * so the name is never looked up.
 */
export function separateNetworkTarget(url) {
  try {
    const parsed = new URL(url);
    if (!/^(https?|wss?):$/.test(parsed.protocol)) return false;
    const host = parsed.hostname.toLowerCase().replace(/\.$/, "");
    return host.endsWith(".onion") || host.endsWith(".i2p");
  } catch {
    return false;
  }
}

export function attachPopupEngine(blocker, engine) {
  popupEngines.set(blocker, engine);
  return blocker;
}
export const popupEngineFor = (blocker) => popupEngines.get(blocker) || null;
