// Slice 7b preparation (owner gate before bundling): what a Strict engine would cost.
// Offline only: reads the bundled EasyList/EasyPrivacy/uBO inputs and a local, hash-pinned
// copy of an optional list, builds Balanced and Balanced+optional engines with the same
// recipe as build.mjs, and reports rule counts, serialized size, parse and load times.
//
// Usage: node measure-strict.mjs <optional-list.txt> <expected-sha256> [out.json]
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { performance } from "node:perf_hooks";
import { FiltersEngine } from "@ghostery/adblocker";
import { composeEngine, composeText } from "./src/engine-compose.js";

const here = dirname(fileURLToPath(import.meta.url));
const assets = resolve(here, "..", "..", "app", "src", "main", "assets", "shield");
const read = (p) => readFileSync(p, "utf8").replace(/^﻿/, "");
const [listPath, expected, out] = process.argv.slice(2);
if (!listPath || !/^[0-9a-f]{64}$/.test(expected || "")) {
  console.error("usage: node measure-strict.mjs <optional-list.txt> <expected-sha256> [out.json]");
  process.exit(2);
}
const optionalBytes = readFileSync(listPath);
const actual = createHash("sha256").update(optionalBytes).digest("hex");
if (actual !== expected) {
  console.error(`REFUSED: ${listPath} sha256 ${actual} != ${expected}`);
  process.exit(1);
}
const header = (text) => Object.fromEntries(text.slice(0, 4096).split(/\r?\n/)
  .map((l) => /^! (Title|Version|Expires|Commit): (.+)$/.exec(l.trim())).filter(Boolean).map((m) => [m[1], m[2]]));

const info = JSON.parse(read(join(assets, "engine-info.json")));
const base = [read(join(here, "lists", "easylist.txt")), read(join(here, "lists", "easyprivacy.txt")),
  read(join(assets, info.update.inputs.uboSubset))];
const resources = read(join(assets, info.update.inputs.resources));
const optional = optionalBytes.toString("utf8").replace(/^﻿/, "");

const median = (xs) => [...xs].sort((a, b) => a - b)[Math.floor(xs.length / 2)];
function measure(name, texts) {
  const parse = [];
  let composed;
  for (let i = 0; i < 3; i++) {
    const t = performance.now();
    composed = composeEngine(composeText(texts), resources, info.resourcesSha256);
    parse.push(performance.now() - t);
  }
  const load = [];
  for (let i = 0; i < 7; i++) {
    const t = performance.now();
    FiltersEngine.deserialize(composed.bytes);
    load.push(performance.now() - t);
  }
  return { name, networkFilters: composed.networkFilters, cosmeticFilters: composed.cosmeticFilters,
    engineBytes: composed.bytes.byteLength, parseMsMedian: Math.round(median(parse)), loadMsMedian: Math.round(median(load)) };
}

const balanced = measure("balanced", base);
const strict = measure("strict", [...base, optional]);
const result = {
  host: "PC (Node " + process.version + "); phone numbers need an on-device build",
  optionalList: { file: listPath, sha256: actual, bytes: optionalBytes.byteLength, ...header(optional) },
  balanced, strict,
  delta: {
    networkFilters: strict.networkFilters - balanced.networkFilters,
    cosmeticFilters: strict.cosmeticFilters - balanced.cosmeticFilters,
    engineBytes: strict.engineBytes - balanced.engineBytes,
  },
};
const text = JSON.stringify(result, null, 2);
if (out) writeFileSync(out, text + "\n");
console.log(text);
