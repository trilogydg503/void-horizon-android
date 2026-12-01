// Pure rules for in-app filter list updates (no browser APIs; Node-tested in
// update.test.mjs). Downloaded lists are data: they are size-bounded, decoded
// strictly, header-checked, never older than what is active, stripped of
// "trusted" scriptlets, and the resulting engine must pass the build's canaries
// before it can replace working rules.

import { canaryList } from "./list-selection.js";
import { MAX_POPUP_BYTES } from "./popup-filters.js";

export const MAX_LIST_BYTES = 8 * 1024 * 1024;
export const MAX_ENGINE_BYTES = 48 * 1024 * 1024;
export const DEFAULT_TIMEOUT_MS = 60_000;
export const RECORD_SCHEMA = 1;
const DAY = 24 * 60 * 60 * 1000;

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
/** `[Sat, ]28 Nov 2026 16:29[:06] (+0000|UTC|GMT)`, as desktop's list-format.ts. */
const MODIFIED = /^(?:[A-Z][a-z]{2}, )?(\d{1,2}) ([A-Z][a-z]{2}) (\d{4}) (\d{2}):(\d{2})(?::\d{2})? (?:\+0000|UTC|GMT)$/;

/** `! Last modified:` → the list's 12-digit version (UTC), or null. */
export function modifiedVersion(value) {
  const m = MODIFIED.exec(value || "");
  if (!m) return null;
  const month = MONTHS.indexOf(m[2]) + 1;
  if (month === 0) return null;
  const version = `${m[3]}${String(month).padStart(2, "0")}${m[1].padStart(2, "0")}${m[4]}${m[5]}`;
  return Number.isNaN(versionTime(version)) ? null : version;
}

/**
 * Reads a list header. `adblock-plus` (EasyList family): first line `[Adblock Plus …]` and a 12-digit
 * `! Version:`. `ublock` (uBlock filters): first line `! Title: …`, version = `! Last modified:` in UTC.
 * Both may have `! Expires:`. Returns { title, version, expiresHours, format } or null.
 */
export function parseHeader(text) {
  const lines = text.slice(0, 8192).split(/\r?\n/).slice(0, 40);
  const first = (lines[0] || "").trim();
  const format = /^\[Adblock Plus \d+(\.\d+)?\]$/.test(first) ? "adblock-plus" : first.startsWith("! Title: ") ? "ublock" : null;
  if (!format) return null;
  let title = null, version = null, modified = null, expiresHours = null;
  for (const raw of lines) {
    const line = raw.trim();
    let m;
    if (title === null && (m = /^! Title: (.{1,100})$/.exec(line))) title = m[1].trim();
    else if (version === null && (m = /^! Version: (\d{12})$/.exec(line))) version = m[1];
    else if (modified === null && (m = /^! Last modified: (.{1,60})$/.exec(line))) modified = m[1].trim();
    else if (expiresHours === null && (m = /^! Expires: (\d{1,3}) (day|days|hour|hours)\b/i.exec(line))) {
      expiresHours = Number(m[1]) * (m[2].toLowerCase().startsWith("day") ? 24 : 1);
    }
  }
  if (format === "ublock" && version === null) version = modifiedVersion(modified);
  if (!title || !version) return null;
  return { title, version, expiresHours, format };
}

/** `yyyyMMddHHmm` (UTC, EasyList's version format) → epoch ms, or NaN. */
export function versionTime(version) {
  const m = /^(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})$/.exec(version || "");
  if (!m) return NaN;
  const [y, mo, d, h, mi] = m.slice(1).map(Number);
  const t = Date.UTC(y, mo - 1, d, h, mi);
  const back = new Date(t);
  return back.getUTCMonth() === mo - 1 && back.getUTCDate() === d && h < 24 && mi < 60 ? t : NaN;
}

/** Update interval from a list's Expires header: default 4 days, clamped to 1–7 days. */
export function expiresMs(hours) {
  if (!Number.isFinite(hours) || hours <= 0) return 4 * DAY;
  return Math.min(7 * DAY, Math.max(DAY, hours * 60 * 60 * 1000));
}

/**
 * uBO "trusted" scriptlets (set cookies/storage, replace page text…) are allowed only
 * from the bundled first-party uBO subset. Downloaded lists lose any such rule.
 */
export function stripUntrusted(text) {
  let removed = 0;
  const kept = text.split("\n").filter((line) => {
    const bad = /#@?#\+js\(\s*trusted-/i.test(line);
    if (bad) removed++;
    return !bad;
  });
  return { text: kept.join("\n"), removed };
}

/** Reads a fetch Response body up to maxBytes; throws Error("too-large") beyond it. */
export async function readBounded(response, maxBytes = MAX_LIST_BYTES) {
  const declared = Number(response.headers.get("content-length"));
  // A gzip body's declared length is compressed; only refuse when even that is over.
  if (Number.isFinite(declared) && declared > maxBytes) throw new Error("too-large");
  const reader = response.body.getReader();
  const chunks = [];
  let total = 0;
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    total += value.byteLength;
    if (total > maxBytes) {
      reader.cancel().catch(() => {});
      throw new Error("too-large");
    }
    chunks.push(value);
  }
  const out = new Uint8Array(total);
  let offset = 0;
  for (const c of chunks) { out.set(c, offset); offset += c.byteLength; }
  return out;
}

/**
 * Checks one downloaded list against its expected title and the active version.
 * Returns { ok, reason?, header?, text? } where reason is a short code.
 */
export function checkList(bytes, expectedTitle, activeVersion, expectedFormat = "adblock-plus") {
  let text;
  try {
    text = new TextDecoder("utf-8", { fatal: true }).decode(bytes).replace(/^﻿/, "");
  } catch { return { ok: false, reason: "not-utf8" }; }
  const header = parseHeader(text);
  if (!header) return { ok: false, reason: "bad-header" };
  // A list keeps its header format: an EasyList file without `! Version:` is never dated another way.
  if (header.format !== expectedFormat) return { ok: false, reason: "bad-header" };
  if (header.title !== expectedTitle) return { ok: false, reason: "wrong-title" };
  if (Number.isNaN(versionTime(header.version))) return { ok: false, reason: "bad-header" };
  if (activeVersion && header.version < activeVersion) return { ok: false, reason: "older", header };
  return { ok: true, header, text, same: activeVersion === header.version };
}

/** Network rules only: enough to ask one list about its own canaries, at a fraction of a full parse. */
export const LIST_CANARY_CONFIG = Object.freeze({
  loadNetworkFilters: true, loadExceptionFilters: true, loadCosmeticFilters: false,
  loadGenericCosmeticsFilters: false, loadExtendedSelectors: false, loadCSPFilters: false,
  loadPreprocessors: false, enableHtmlFiltering: false, debug: false,
});

/**
 * The block canaries of list `title` that its own prepared `text` no longer blocks. Another list
 * (uBlock filters redirects adsbygoogle.js, for one) must not hide a gutted EasyList download.
 */
export function listCanaryFailures(text, title, canaries, FiltersEngine, Request) {
  const own = (canaries || []).filter((c) => canaryList(c) === title);
  if (own.length === 0) return [];
  return canaryFailures(FiltersEngine.parse(text, LIST_CANARY_CONFIG), own, Request);
}

/** Canary requests an engine must block/allow; returns the failed canaries. */
export function canaryFailures(engine, canaries, Request) {
  return (canaries || []).filter((c) => {
    const { match } = engine.match(Request.fromRawDetails({ url: c.url, sourceUrl: c.sourceUrl, type: c.type }));
    return (c.expect === "block") !== (match === true);
  });
}

/** Rule-count bounds relative to the bundled engine: at least half, at most four times. */
export function countProblem(counts, bundled) {
  if (counts.networkFilters < Math.floor(bundled.networkFilters / 2) ||
      counts.cosmeticFilters < Math.floor(bundled.cosmeticFilters / 2)) return "too-few-rules";
  if (counts.networkFilters > bundled.networkFilters * 4 ||
      counts.cosmeticFilters > bundled.cosmeticFilters * 4) return "too-many-rules";
  return null;
}

/**
 * Whether a stored update record may be used at startup instead of the bundled engine.
 * Returns null when usable, or the reason it is skipped. "damaged" is checked by the
 * caller (sha256 + deserialize) because it needs crypto and the engine.
 */
export function recordProblem(record, bundledInfo, engineVersion) {
  if (!record || typeof record !== "object") return "missing";
  if (record.schema !== RECORD_SCHEMA) return "schema";
  if (record.engineFormat !== engineVersion) return "format";
  if (record.composition !== bundledInfo.update?.composition) return "composition";
  // Values read back from extension storage may come from another realm: no instanceof.
  if (Object.prototype.toString.call(record.bytes) !== "[object Uint8Array]" ||
      typeof record.sha256 !== "string") return "damaged";
  if (record.bytes.byteLength > MAX_ENGINE_BYTES) return "damaged";
  // BUG-113: the set's pop-up rules travel with the engine.
  if (typeof record.popup !== "string" || record.popup.length > MAX_POPUP_BYTES ||
      typeof record.popupSha256 !== "string") return "damaged";
  const stored = new Map((record.lists || []).map((l) => [l.title, l.version]));
  for (const source of bundledInfo.update?.sources || []) {
    const bundled = bundledInfo.lists.find((l) => l.title === source.title)?.version;
    const version = stored.get(source.title);
    if (!version) return "damaged";
    // An app update that ships newer lists wins over an older stored download.
    if (bundled && version < bundled) return "bundled-newer";
  }
  return null;
}

/**
 * "Use previous lists" (owner-chosen rollback). `slots` are one channel's stored
 * { current, previous }; a current slot of { choice: "bundled" } records that the bundled
 * lists were chosen over a stored download, so a restart keeps that choice. `usable(record)`
 * says whether a stored record may be used. Returns { record (null = bundled), next slots }
 * or null when there is nothing to go back to. Using it twice returns to the start.
 */
export const BUNDLED_CHOICE = "bundled";
export const choseBundled = (slot) => slot?.choice === BUNDLED_CHOICE;

export function revertPlan(slots, usable) {
  const current = slots?.current;
  const previous = slots?.previous;
  if (choseBundled(current)) {
    return previous && usable(previous) ? { record: previous, next: { current: previous, previous: null } } : null;
  }
  if (!current || !usable(current)) return null;
  if (previous && usable(previous)) return { record: previous, next: { current: previous, previous: current } };
  return { record: null, next: { current: { choice: BUNDLED_CHOICE }, previous: current } };
}

/** Oldest list version time among the updatable lists (for scheduling), or 0. */
export function oldestListTime(lists, sources) {
  const times = (sources || []).map((s) => versionTime(lists.find((l) => l.title === s.title)?.version))
    .filter((t) => Number.isFinite(t));
  return times.length ? Math.min(...times) : 0;
}
