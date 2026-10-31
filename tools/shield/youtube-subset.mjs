// Selects the YouTube rules from uBlock Origin filter files (BUG-005).
//
// Owner decision 2026-10-12 (option A): bundle uBlock Origin's scriptlet
// resources plus the YouTube-relevant uBlock filters. This module is the
// "YouTube-relevant" part. It is pure and deterministic:
//
//  - uBO's !#if/!#else/!#endif blocks are resolved at build time for this
//    app's fixed environment (UBO_ENV), using Ghostery's own evaluator.
//  - Cosmetic/scriptlet rules are kept when a *positive* domain is a YouTube
//    host, and their domain list is narrowed to YouTube entries only, so a
//    shared rule never starts applying to another site.
//  - Network rules are kept when their domain=/from= option names a YouTube
//    host (narrowed the same way), or, without such an option, when the
//    request pattern itself targets a YouTube or googlevideo.com host.
//  - Generic rules (no domain) are never taken from these files.
//  - The input is uBlockOrigin/uAssets as published (owner decision 2026-10-31). Scriptlet rules
//    are rewritten by ubo-scriptlets.mjs into the percent-encoded form Ghostery reads, and rules
//    that need HTML filtering (`$replace=`, `##^`) are left out: this app keeps it off
//    (ENGINE_CONFIG.enableHtmlFiltering), so the engine would store them and never use them.
import { evaluatePreprocessor } from "@ghostery/adblocker";
import { toGhosteryScriptlet } from "./ubo-scriptlets.mjs";

export const YOUTUBE_SITES = ["youtube.com", "youtubekids.com", "youtube-nocookie.com"];

/** Concrete hosts that receive registered MAIN-world scriptlets at runtime. */
export const YOUTUBE_HOSTS = [
  "youtube.com", "www.youtube.com", "m.youtube.com", "music.youtube.com", "tv.youtube.com",
  "youtubekids.com", "www.youtubekids.com",
  "youtube-nocookie.com", "www.youtube-nocookie.com",
];

/** uBO preprocessor environment for this app: Gecko engine, phone, MV2, no HTML filtering. */
export const UBO_ENV = new Map([
  ["env_firefox", true],
  ["env_mobile", true],
  ["env_chromium", false],
  ["env_mv3", false],
  ["cap_html_filtering", false],
  ["ext_ubol", false],
]);

export const isYouTubeHost = (host) =>
  YOUTUBE_SITES.some((site) => host === site || host.endsWith("." + site));

const NETWORK_HOST = /^(?:@@)?(?:\|\|)?(?:[a-z0-9-]+\.)*(?:youtube\.com|youtubekids\.com|youtube-nocookie\.com|googlevideo\.com)[\^/|]/;
const NETWORK_REGEX_HOST = /^(?:@@)?\/.*(?:youtube\\\.com|googlevideo\\\.com)/;
const COSMETIC_SEPARATOR = /#@?[?$%]?#/;
const HTML_COSMETIC = /^#@?#\^/;
const HTML_REPLACE = /[$,]replace=/;

function narrowDomains(entries, separator) {
  const positive = entries.filter((d) => !d.startsWith("~") && isYouTubeHost(d));
  if (positive.length === 0) return null;
  return entries.filter((d) => isYouTubeHost(d.replace(/^~/, ""))).join(separator);
}

/** Returns the rule rewritten to YouTube-only scope, or null when it is not a YouTube rule. */
export function selectRule(line) {
  const cosmetic = line.match(COSMETIC_SEPARATOR);
  if (cosmetic && !line.startsWith("/") && !line.startsWith("|") && !line.startsWith("@@")) {
    const domains = line.slice(0, cosmetic.index);
    if (domains === "" || HTML_COSMETIC.test(line.slice(cosmetic.index))) return null;
    const narrowed = narrowDomains(domains.split(","), ",");
    return narrowed === null ? null : toGhosteryScriptlet(narrowed + line.slice(cosmetic.index));
  }
  if (HTML_REPLACE.test(line)) return null;
  const optionsAt = line.startsWith("/") || line.startsWith("@@/") ? line.lastIndexOf("/$") + 1 : line.lastIndexOf("$");
  const pattern = optionsAt > 0 ? line.slice(0, optionsAt) : line;
  const options = optionsAt > 0 ? line.slice(optionsAt + 1).split(",") : [];
  const scoped = options.findIndex((o) => o.startsWith("domain=") || o.startsWith("from="));
  if (scoped >= 0) {
    const [name, value] = options[scoped].split("=");
    const narrowed = narrowDomains(value.split("|"), "|");
    if (narrowed === null) return null;
    const rewritten = [...options];
    rewritten[scoped] = `${name}=${narrowed}`;
    return `${pattern}$${rewritten.join(",")}`;
  }
  return NETWORK_HOST.test(pattern) || NETWORK_REGEX_HOST.test(pattern) ? line : null;
}

/**
 * @param files [{ name, text }] in list order
 * @returns {{ text: string, rules: number, perFile: Record<string, number> }}
 */
export function extractYouTubeRules(files, env = UBO_ENV) {
  const out = [];
  const perFile = {};
  for (const { name, text } of files) {
    const stack = []; // each entry: does this branch apply?
    let count = 0;
    text.split(/\r?\n/).forEach((raw, index) => {
      const line = raw.trim();
      if (line.startsWith("!#if ")) {
        stack.push(evaluatePreprocessor(line.slice(5).replace(/\s+/g, ""), env));
        return;
      }
      if (line === "!#else") {
        if (stack.length) stack[stack.length - 1] = !stack[stack.length - 1];
        return;
      }
      if (line === "!#endif") {
        stack.pop();
        return;
      }
      if (line === "" || line.startsWith("!") || line.startsWith("[")) return;
      if (!stack.every(Boolean)) return;
      const rule = selectRule(line);
      if (rule === null) return;
      out.push(`! ${name}:${index + 1}`, rule);
      count++;
    });
    if (stack.length !== 0) throw new Error(`${name}: unbalanced !#if/!#endif`);
    perFile[name] = count;
  }
  const rules = Object.values(perFile).reduce((a, b) => a + b, 0);
  return { text: out.join("\n") + "\n", rules, perFile };
}
