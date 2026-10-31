// YouTube Y3: how old are the bundled uBlock Origin YouTube rules, and what would refreshing
// them change? Developer tool only; the app never runs it.
//
// update-ubo.ps1 pins two inputs: the uBlock filter files at a uBlockOrigin/uAssets commit
// (owner decision 2026-10-31) and the scriptlet resources at the Ghostery release commit of the
// engine. This check asks `git ls-remote` for uAssets master and, when it moved, reads its filter
// files (raw.githubusercontent.com, the host update-ubo.ps1 uses) and prints the YouTube rules a
// refresh would add or remove, plus any scriptlet the pinned resources lack. It also asks
// registry.npmjs.org (already used by `npm ci`) for the latest Ghostery release and says whether
// that release's resources.json differs. Bounded and read-only: nothing under lists/ is written.
//
// Usage (tools\shield):  node ubo-freshness.mjs [--offline]
// Exit codes: 0 up to date (or --offline), 2 uAssets moved or newer Ghostery release, 1 error.
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const MIRROR = "https://raw.githubusercontent.com/ghostery/adblocker";
const UASSETS = "https://github.com/uBlockOrigin/uAssets";
const UASSETS_RAW = "https://raw.githubusercontent.com/uBlockOrigin/uAssets";
const REGISTRY = "https://registry.npmjs.org/@ghostery%2fadblocker/latest";
// update-ubo.ps1's filter files, in list order (resources.json is compared by hash only).
export const FILTER_FILES = [
  "filters.txt",
  "filters-2020.txt", "filters-2021.txt", "filters-2022.txt", "filters-2023.txt",
  "filters-2024.txt", "filters-2025.txt", "filters-2026.txt",
  "quick-fixes.txt", "unbreak.txt",
];
const MAX_BYTES = 5 * 1024 * 1024;

/** -1, 0 or 1 for plain x.y.z versions; anything else throws. */
export function compareVersions(a, b) {
  const parse = (v) => {
    if (!/^\d+\.\d+\.\d+$/.test(v)) throw new Error(`not a release version: ${v}`);
    return v.split(".").map(Number);
  };
  const [x, y] = [parse(a), parse(b)];
  for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  return 0;
}

/** The rule lines of a generated subset (comments and the header are dropped). */
export const subsetRules = (text) => text.split(/\r?\n/).filter((l) => l.trim() && !l.startsWith("!"));

export function diffRules(before, after) {
  const old = new Set(before);
  const now = new Set(after);
  return { added: after.filter((r) => !old.has(r)), removed: before.filter((r) => !now.has(r)) };
}

/** The files filters.txt includes; a new one may need adding to update-ubo.ps1. */
export const includesOf = (text) => text.split(/\r?\n/).filter((l) => l.startsWith("!#include ")).map((l) => l.slice(10).trim());

export const daysSince = (isoDate, now = new Date()) => Math.floor((now - new Date(`${isoDate}T00:00:00Z`)) / 86_400_000);

async function fetchText(url) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 60_000);
  try {
    const response = await fetch(url, { redirect: "error", signal: controller.signal, headers: { accept: "*/*" } });
    if (!response.ok) throw new Error(`${url}: HTTP ${response.status}`);
    const chunks = [];
    let size = 0;
    for await (const chunk of response.body) {
      size += chunk.length;
      if (size > MAX_BYTES) throw new Error(`${url}: larger than ${MAX_BYTES} bytes`);
      chunks.push(chunk);
    }
    return new TextDecoder("utf-8", { fatal: true }).decode(Buffer.concat(chunks));
  } finally {
    clearTimeout(timer);
  }
}

/** The commit uAssets master points at, from `git ls-remote` (bounded to 60 s). */
export function parseLsRemote(output) {
  const match = output.trim().match(/^([0-9a-f]{40})\s+refs\/heads\/master$/);
  if (match === null) throw new Error("git ls-remote: unexpected answer for uAssets master");
  return match[1];
}

async function main() {
  const offline = process.argv.includes("--offline");
  const pinned = JSON.parse(readFileSync(join(here, "package.json"), "utf8")).dependencies["@ghostery/adblocker"];
  const sources = JSON.parse(readFileSync(join(here, "lists", "ubo", "SOURCES.json"), "utf8"));
  if (sources.release !== `v${pinned}`) throw new Error(`lists/ubo resources are ${sources.release}, the engine is v${pinned}: rerun update-ubo.ps1`);
  const current = subsetRules(readFileSync(join(here, "lists", "ubo", "youtube-subset.txt"), "utf8"));
  console.log(`pinned  : uAssets ${sources.filters.commit.slice(0, 12)} fetched ${sources.fetched} (${daysSince(sources.fetched)} days ago); ` +
    `scriptlet resources @ghostery/adblocker ${pinned} (${sources.commit.slice(0, 12)})`);
  console.log(`subset  : ${current.length} YouTube rules (lists/ubo/youtube-subset.txt)`);
  if (offline) return 0;

  let status = 0;
  const head = parseLsRemote(execFileSync("git", ["ls-remote", UASSETS, "refs/heads/master"],
    { encoding: "utf8", timeout: 60_000, windowsHide: true }));
  if (head === sources.filters.commit) {
    console.log(`uAssets : master is the pinned commit (up to date)`);
  } else {
    const { extractYouTubeRules } = await import("./youtube-subset.mjs");
    const { unresolvedScriptlets } = await import("./ubo-scriptlets.mjs");
    const files = [];
    for (const name of FILTER_FILES) {
      const text = await fetchText(`${UASSETS_RAW}/${head}/filters/${name}`);
      if (!/^! Title: /m.test(text.split(/\r?\n/, 15).join("\n"))) throw new Error(`${name}: not an Adblock list header`);
      files.push({ name, text });
    }
    const next = subsetRules(extractYouTubeRules(files).text);
    const { added, removed } = diffRules(current, next);
    const pinnedIncludes = includesOf(readFileSync(join(here, "lists", "ubo", "filters.txt"), "utf8"));
    const newIncludes = includesOf(files[0].text).filter((f) => !pinnedIncludes.includes(f));
    const missing = unresolvedScriptlets(next, readFileSync(join(here, "lists", "ubo", "resources.json"), "utf8"));
    console.log(`uAssets : MOVED to ${head.slice(0, 12)}: ${next.length} YouTube rules, +${added.length} / -${removed.length}`);
    for (const f of newIncludes) console.log(`new include in filters.txt: ${f} (check update-ubo.ps1)`);
    for (const name of missing) console.log(`scriptlet missing from the pinned resources: ${name} (needs a Ghostery bump first)`);
    const show = (rule) => (rule.length > 200 ? `${rule.slice(0, 200)}…` : rule);
    for (const rule of added) console.log(`  + ${show(rule)}`);
    for (const rule of removed) console.log(`  - ${show(rule)}`);
    if (added.length || removed.length || newIncludes.length) {
      console.log(`Next: update-ubo.ps1 -FiltersCommit ${head}, then npm run build, npm test, the phone suite and the YouTube canary.`);
      status = 2;
    }
  }

  const latest = JSON.parse(await fetchText(REGISTRY)).version;
  if (compareVersions(latest, pinned) <= 0) {
    console.log(`engine  : @ghostery/adblocker ${latest} is the pinned release (up to date)`);
  } else {
    const pinnedResources = sources.files.find((f) => f.file === "resources.json").sha256;
    const base = `${MIRROR}/v${latest}/packages/adblocker/assets/ublock-origin`;
    const resources = createHash("sha256").update(await fetchText(`${base}/resources.json`), "utf8").digest("hex");
    console.log(`engine  : NEWER RELEASE v${latest}; its resources.json (scriptlets) is ${resources === pinnedResources ? "unchanged" : "CHANGED"}`);
    console.log("Next: Gecko-style bump of @ghostery/adblocker + update-ubo.ps1 -Commit <that release's commit> -Release " +
      `v${latest} -FiltersCommit ${sources.filters.commit}, then npm run build, npm test, the phone suite and the YouTube canary.`);
    status = 2;
  }
  return status;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then((code) => process.exit(code), (error) => {
    console.error(`ERROR: ${error.message}`);
    process.exit(1);
  });
}
