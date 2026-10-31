// Converts uBlock Origin scriptlet rules (as written in uBlockOrigin/uAssets) into the form the
// Ghostery engine reads without ambiguity (owner decision 2026-10-31: uAssets is the direct
// build-time source for the uBO filter files).
//
// uBO splits `##+js(name, arg, …)` arguments with its own rules (quotes, `\,` escapes, trimmed
// whitespace). Ghostery's parser is different (it tracks regexps and `{…}` nesting) and then runs
// decodeURIComponent on every argument. Ghostery's own uBO mirror therefore stores each argument
// percent-encoded. This module does the same: it splits the arguments exactly like uBO's
// ArglistParser and writes each one with encodeURIComponent, so the engine receives the same
// strings uBO would pass to the scriptlet.
const SEPARATOR = ",";
const QUOTES = new Set(['"', "'", "`"]);
const ODD_TRAILING_ESCAPE = /(?:^|[^\\])(?:\\\\)*\\$/;
const TRAILING_ESCAPES = /\\+$/;

const leftSpace = (s) => s.length - s.trimStart().length;

/** Index of the next `char` in `text` from `from` that is not escaped by an odd run of `\`. */
function nextUnescaped(text, char, from) {
  let at = from;
  let escaped = false;
  while (at < text.length) {
    const pos = text.indexOf(char, at);
    if (pos === -1) return { end: text.length, escaped };
    if (!ODD_TRAILING_ESCAPE.test(text.slice(0, pos))) return { end: pos, escaped };
    escaped = true;
    at = pos + 1;
  }
  return { end: text.length, escaped };
}

/** uBO's normalizeArg: `\<char>` becomes `<char>`; an even run of `\` before it is kept. */
function unescapeChar(s, char) {
  let out = "";
  let pos;
  while ((pos = s.lastIndexOf(char)) !== -1) {
    out = s.slice(pos + 1) + out;
    s = s.slice(0, pos);
    const tail = TRAILING_ESCAPES.exec(s);
    if (tail !== null && tail[0].length % 2 === 1) s = s.slice(0, -1);
    out = char + out;
  }
  return s + out;
}

/** Splits a scriptlet argument list like uBO does. The first entry is the scriptlet name. */
export function parseUboArgs(list) {
  const args = [];
  let beg = 0;
  while (beg < list.length) {
    const quoteBeg = beg + leftSpace(list.slice(beg));
    const quote = list[quoteBeg];
    if (QUOTES.has(quote)) {
      const { end, escaped } = nextUnescaped(list, quote, quoteBeg + 1);
      if (end !== list.length) {
        const after = end + 1 + leftSpace(list.slice(end + 1));
        if (after === list.length || list[after] === SEPARATOR) {
          const raw = list.slice(quoteBeg + 1, end);
          args.push(escaped ? unescapeChar(raw, quote) : raw);
          beg = after === list.length ? after : after + 1;
          continue;
        }
      }
    }
    const { end, escaped } = nextUnescaped(list, SEPARATOR, quoteBeg);
    const raw = list.slice(quoteBeg, end).trimEnd();
    args.push(escaped ? unescapeChar(raw, SEPARATOR) : raw);
    beg = end < list.length ? end + 1 : end;
  }
  return args;
}

const SCRIPTLET = /^([^#]*#@?#)\+js\((.*)\)$/;

/** True for a uBO scriptlet rule (`##+js(…)` or the `#@#+js(…)` exception). */
export const isScriptletRule = (rule) => SCRIPTLET.test(rule);

/**
 * Returns the rule with its scriptlet arguments percent-encoded for Ghostery, or the rule
 * unchanged when it is not a scriptlet rule. An exception without arguments (`#@#+js()`) stays.
 */
export function toGhosteryScriptlet(rule) {
  const match = rule.match(SCRIPTLET);
  if (match === null) return rule;
  const [, prefix, list] = match;
  if (list.trim() === "") return rule;
  const [name, ...args] = parseUboArgs(list);
  if (name === "" || /[\s%,()]/.test(name)) throw new Error(`bad scriptlet name: ${rule}`);
  return `${prefix}+js(${[name, ...args.map((a) => encodeURIComponent(a))].join(", ")})`;
}

/** The scriptlet name a rule calls, or null (not a scriptlet rule, or an argument-less exception). */
export function scriptletName(rule) {
  const match = rule.match(SCRIPTLET);
  if (match === null || match[2].trim() === "") return null;
  return parseUboArgs(match[2])[0];
}

/**
 * Scriptlet names the rules call that the resources do not provide, looked up the way Ghostery's
 * Resources.getRawScriptlet does (`.js` appended, names and aliases, `.fn` helpers never callable).
 * A rule whose scriptlet is missing would silently do nothing, so the build refuses it.
 */
export function unresolvedScriptlets(rules, resourcesJson) {
  const known = new Set(JSON.parse(resourcesJson).scriptlets.flatMap((s) => [s.name, ...s.aliases]));
  const missing = new Set();
  for (const rule of rules) {
    const name = scriptletName(rule);
    if (name === null) continue;
    const key = name.endsWith(".js") ? name : `${name}.js`;
    if (name.endsWith(".fn") || !known.has(key)) missing.add(name);
  }
  return [...missing];
}
