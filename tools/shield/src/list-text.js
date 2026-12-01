// One list-text recipe for the build (build.mjs, Node) and the in-app updater (update-worker.js).
// Pure and deterministic; Node-tested in list-text.test.mjs. Applied to every list except the
// generated YouTube subset, which youtube-subset.mjs already prepares the same way.
//
// - uBO `!#if` / `!#else` / `!#endif` blocks are resolved for this app (Gecko on a phone, MV2, no
//   HTML filtering; UBO_ENV). Ghostery would otherwise keep every conditional rule.
// - HTML-filtering rules (`##^`, `$replace=`) are left out: HTML filtering is off.
// - EasyList-style procedural rules with a site prefix, `site#?#…` / `site#@?#…`, become `##` /
//   `#@#` (desktop BUG-142); Ghostery parses only uBO's spelling and the content script applies them.
// - Scriptlet rules (`##+js(…)`): every argument is re-encoded with encodeURIComponent
//   (ubo-scriptlets.mjs), so list text is only ever data for the bundled scriptlet code; a rule that
//   cannot be converted is dropped. `trusted-` scriptlets come only from uBO's own lists (`trusted`).
// - `excludeYouTube` (the full uBlock filters list): YouTube rules come only from the reviewed YouTube
//   subset, and generic scriptlets skip the YouTube family, which "Remove YouTube video ads" governs.
import { evaluatePreprocessor } from "@ghostery/adblocker";
import { parseUboArgs, toGhosteryScriptlet } from "../ubo-scriptlets.mjs";
import { isYouTubeHost, UBO_ENV, YOUTUBE_SITES } from "../youtube-subset.mjs";

/** Part of each engine's composition hash: a stored update made with another recipe is not used. */
export const LIST_RECIPE = "list-text-1";

const COSMETIC_SEPARATOR = /#@?[?$%]?#/;
const HTML_COSMETIC = /^#@?#\^/;
const HTML_REPLACE = /[$,]replace=/;
const PROCEDURAL = /^#(@?)\?#/;
const SCRIPTLET_BODY = /^#@?#\+js\(/;
const NETWORK_YOUTUBE = /^(?:@@)?(?:\|\|)?(?:[a-z0-9-]+\.)*(?:youtube\.com|youtubekids\.com|youtube-nocookie\.com|googlevideo\.com)[\^/|]/;
const NETWORK_REGEX_YOUTUBE = /^(?:@@)?\/.*(?:youtube\\\.com|googlevideo\\\.com)/;
const YOUTUBE_ENTITY = /^(?:[a-z0-9-]+\.)*youtube(?:kids|-nocookie)?\.\*$/;
const NOT_YOUTUBE = YOUTUBE_SITES.map((site) => `~${site}`).join(",");

/** A domain-list entry (no `~`) that names a YouTube host or a `youtube.*` entity. */
export const isYouTubeEntry = (entry) => isYouTubeHost(entry) || YOUTUBE_ENTITY.test(entry);

/** Removes positive YouTube entries; null when the rule named sites and only YouTube ones remain. */
function withoutYouTube(entries, separator) {
  const positive = entries.filter((d) => !d.startsWith("~"));
  const kept = entries.filter((d) => d.startsWith("~") || !isYouTubeEntry(d));
  if (positive.length > 0 && !kept.some((d) => !d.startsWith("~"))) return null;
  return kept.join(separator);
}

function cosmetic(line, at, options, stats) {
  let domains = line.slice(0, at);
  let body = line.slice(at);
  if (HTML_COSMETIC.test(body)) { stats.html++; return null; }
  if (PROCEDURAL.test(body) && domains !== "") {
    body = body.replace(PROCEDURAL, "#$1#");
    stats.procedural++;
  }
  if (options.excludeYouTube && domains !== "") {
    const narrowed = withoutYouTube(domains.split(","), ",");
    if (narrowed === null) { stats.youtube++; return null; }
    domains = narrowed;
  }
  if (!SCRIPTLET_BODY.test(body)) return domains + body;
  // Generic scriptlets of a list that excludes YouTube skip the YouTube family.
  if (options.excludeYouTube && domains === "" && body.startsWith("##")) domains = NOT_YOUTUBE;
  const list = body.slice(body.indexOf("+js(") + 4, -1);
  const name = list.trim() === "" ? "" : (parseUboArgs(list)[0] || "");
  if (/^trusted-/i.test(name) && !options.trusted) { stats.trusted++; return null; }
  try {
    return toGhosteryScriptlet(domains + body);
  } catch {
    stats.scriptlets++;
    return null;
  }
}

function network(line, options, stats) {
  if (HTML_REPLACE.test(line)) { stats.html++; return null; }
  if (!options.excludeYouTube) return line;
  const optionsAt = line.startsWith("/") || line.startsWith("@@/") ? line.lastIndexOf("/$") + 1 : line.lastIndexOf("$");
  const pattern = optionsAt > 0 ? line.slice(0, optionsAt) : line;
  const parts = optionsAt > 0 ? line.slice(optionsAt + 1).split(",") : [];
  const scoped = parts.findIndex((o) => o.startsWith("domain=") || o.startsWith("from="));
  if (scoped >= 0) {
    const [name, value = ""] = parts[scoped].split("=");
    const narrowed = withoutYouTube(value.split("|"), "|");
    if (narrowed === null) { stats.youtube++; return null; }
    const rewritten = [...parts];
    rewritten[scoped] = `${name}=${narrowed}`;
    return `${pattern}$${rewritten.join(",")}`;
  }
  if (NETWORK_YOUTUBE.test(pattern) || NETWORK_REGEX_YOUTUBE.test(pattern)) { stats.youtube++; return null; }
  return line;
}

/**
 * @param text one list as published
 * @param options { trusted, excludeYouTube } from the bundled list metadata (never from the list)
 * @returns {{ text: string, stats: object }} the rules to compile, one per line, and what was changed
 * @throws Error("unbalanced") for an `!#if` without `!#endif`
 */
export function prepareList(text, { trusted = false, excludeYouTube = false } = {}) {
  const options = { trusted: trusted === true, excludeYouTube: excludeYouTube === true };
  const stats = { conditional: 0, html: 0, procedural: 0, trusted: 0, scriptlets: 0, youtube: 0 };
  const out = [];
  const stack = [];
  for (const raw of text.split("\n")) {
    const line = raw.trim();
    if (line.startsWith("!#if ")) { stack.push(evaluatePreprocessor(line.slice(5).replace(/\s+/g, ""), UBO_ENV)); continue; }
    if (line === "!#else") { if (stack.length) stack[stack.length - 1] = !stack[stack.length - 1]; continue; }
    if (line === "!#endif") { stack.pop(); continue; }
    if (line === "" || line.startsWith("!") || line.startsWith("[")) continue;
    if (!stack.every(Boolean)) { stats.conditional++; continue; }
    const separator = line.match(COSMETIC_SEPARATOR);
    const isCosmetic = separator && !line.startsWith("/") && !line.startsWith("|") && !line.startsWith("@@");
    const rule = isCosmetic ? cosmetic(line, separator.index, options, stats) : network(line, options, stats);
    if (rule !== null) out.push(rule);
  }
  if (stack.length !== 0) throw new Error("unbalanced");
  return { text: out.join("\n"), stats };
}
