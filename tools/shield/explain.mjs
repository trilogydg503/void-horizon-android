// Explains a Horizon Shield decision for one request against a shipped engine.
//   node explain.mjs <url> <sourceUrl> <type> [main|debug]
// Prints whether it is blocked and the filter (and exception) responsible.
import { readFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { FiltersEngine, Request } from "@ghostery/adblocker";

const [url, sourceUrl, type, variant = "debug"] = process.argv.slice(2);
if (!url || !sourceUrl || !type) {
  console.error("usage: node explain.mjs <url> <sourceUrl> <type> [main|debug]");
  process.exit(2);
}
const here = dirname(fileURLToPath(import.meta.url));
const bin = join(resolve(here, "..", ".."), "app", "src", variant, "assets", "shield", "engine.bin");
const engine = FiltersEngine.deserialize(new Uint8Array(readFileSync(bin)));
const result = engine.match(Request.fromRawDetails({ url, sourceUrl, type }));
console.log(`${result.match ? "BLOCKED" : "allowed"} (${variant} engine)`);
if (result.filter) console.log(`filter:    ${result.filter.toString()}`);
if (result.exception) console.log(`exception: ${result.exception.toString()}`);
