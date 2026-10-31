// YouTube Y3: how old are the bundled uBlock Origin YouTube rules, and what would the next
// Ghostery release change? Developer tool only; the app never runs it.
//
// The uBO inputs are pinned to the Ghostery mirror at the engine's release commit
// (update-ubo.ps1), so newer uBO YouTube fixes arrive with a newer @ghostery/adblocker release.
// This check asks registry.npmjs.org (already used by `npm ci`) for the latest release and, when
// it is newer, reads that release's uBO filter files from the same mirror update-ubo.ps1 uses
// (raw.githubusercontent.com/ghostery/adblocker/v<version>/...). Bounded and read-only: nothing
// under lists/ is written. It prints the YouTube rules that release would add or remove.
//
// Usage (tools\shield):  node ubo-freshness.mjs [--offline]
// Exit codes: 0 up to date (or --offline), 2 newer Ghostery release, 1 error.
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const MIRROR = "https://raw.githubusercontent.com/ghostery/adblocker";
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

async function main() {
  const offline = process.argv.includes("--offline");
  const pinned = JSON.parse(readFileSync(join(here, "package.json"), "utf8")).dependencies["@ghostery/adblocker"];
  const sources = JSON.parse(readFileSync(join(here, "lists", "ubo", "SOURCES.json"), "utf8"));
  if (sources.release !== `v${pinned}`) throw new Error(`lists/ubo is ${sources.release}, the engine is v${pinned}: rerun update-ubo.ps1`);
  const current = subsetRules(readFileSync(join(here, "lists", "ubo", "youtube-subset.txt"), "utf8"));
  console.log(`pinned  : @ghostery/adblocker ${pinned}, uBO inputs ${sources.commit.slice(0, 12)} fetched ${sources.fetched} (${daysSince(sources.fetched)} days ago)`);
  console.log(`subset  : ${current.length} YouTube rules (lists/ubo/youtube-subset.txt)`);
  if (offline) return 0;

  const latest = JSON.parse(await fetchText(REGISTRY)).version;
  console.log(`latest  : @ghostery/adblocker ${latest} (npm)`);
  if (compareVersions(latest, pinned) <= 0) {
    console.log("status  : up to date");
    return 0;
  }
  const { extractYouTubeRules } = await import("./youtube-subset.mjs");
  const base = `${MIRROR}/v${latest}/packages/adblocker/assets/ublock-origin`;
  const files = [];
  for (const name of FILTER_FILES) {
    const text = await fetchText(`${base}/${name}`);
    if (!/^! Title: /m.test(text.split(/\r?\n/, 15).join("\n"))) throw new Error(`${name}: not an Adblock list header`);
    files.push({ name, text });
  }
  const pinnedResources = sources.files.find((f) => f.file === "resources.json").sha256;
  const resources = createHash("sha256").update(await fetchText(`${base}/resources.json`), "utf8").digest("hex");
  const next = subsetRules(extractYouTubeRules(files).text);
  const { added, removed } = diffRules(current, next);
  const pinnedIncludes = includesOf(readFileSync(join(here, "lists", "ubo", "filters.txt"), "utf8"));
  const newIncludes = includesOf(files[0].text).filter((f) => !pinnedIncludes.includes(f));
  console.log(`status  : NEWER RELEASE v${latest}: ${next.length} YouTube rules, +${added.length} / -${removed.length}`);
  console.log(`resources.json (scriptlets): ${resources === pinnedResources ? "unchanged" : "changed"}`);
  for (const f of newIncludes) console.log(`new include in filters.txt: ${f} (check update-ubo.ps1)`);
  const show = (rule) => (rule.length > 200 ? `${rule.slice(0, 200)}…` : rule);
  for (const rule of added) console.log(`  + ${show(rule)}`);
  for (const rule of removed) console.log(`  - ${show(rule)}`);
  console.log("Next: Gecko-style bump of @ghostery/adblocker + update-ubo.ps1 -Commit <that release's commit> -Release " +
    `v${latest}, then npm run build, npm test, the phone suite and the YouTube canary.`);
  return 2;
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().then((code) => process.exit(code), (error) => {
    console.error(`ERROR: ${error.message}`);
    process.exit(1);
  });
}
