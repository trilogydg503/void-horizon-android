// Checks release fixture expectations against a Shield engine.bin (e.g. extracted from the
// candidate APK) with the pinned engine in tools/shield/node_modules. Host only; no network.
//   node tools/release/release_shield_controls.mjs <engine.bin> <manifest.json>
// Prints one JSON object; exit 1 when any control disagrees with its expectation.
import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const repo = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const require = createRequire(join(repo, "tools", "shield", "package.json"));
const { WebExtensionBlocker } = require("@ghostery/adblocker-webextension");
const { Request } = require("@ghostery/adblocker");

const [enginePath, manifestPath] = process.argv.slice(2);
if (!enginePath || !manifestPath) {
  console.error("usage: release_shield_controls.mjs <engine.bin> <manifest.json>");
  process.exit(2);
}
const engine = WebExtensionBlocker.deserialize(new Uint8Array(readFileSync(enginePath)));
const manifest = JSON.parse(readFileSync(manifestPath, "utf8").replace(/^﻿/, "")); // PS 5.1 writes a BOM
const results = manifest.controls.map((control) => {
  // Same query shape the page sends, so a rule that inspects the query would be caught.
  const url = `${control.url}?run=check&c=${control.name}`;
  const match = engine.match(Request.fromRawDetails({ url, sourceUrl: `${manifest.page}?run=check`, type: control.type }));
  const actual = match.match ? "blocked" : "allowed";
  return { name: control.name, type: control.type, expect: control.expect, actual, ok: actual === control.expect,
           filter: match.filter ? String(match.filter).slice(0, 120) : null };
});
const failed = results.filter((r) => !r.ok).length;
console.log(JSON.stringify({ engine: enginePath, controls: results.length, failed, results }));
process.exit(failed ? 1 : 0);
