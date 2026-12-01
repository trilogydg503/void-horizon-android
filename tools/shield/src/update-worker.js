// Horizon Shield list-update worker (source). Bundled by tools/shield/build.mjs into
// app/src/main/assets/shield/update-worker.js — edit this file, not the bundle.
//
// Runs the CPU-heavy part of a list update off the background script's event
// loop, so request decisions never wait for a parse. Input: the downloaded list
// bytes (already size-bounded by the background) plus the bundled inputs. Output:
// a serialized engine that passed every check, or a short reason code. No network
// access and no storage here; the background activates the result.
import { FiltersEngine, Request } from "@ghostery/adblocker";
import { composeEngine, composeText } from "./engine-compose.js";
import { canaryFailures, checkList, countProblem, listCanaryFailures, MAX_ENGINE_BYTES } from "./list-update.js";
import { prepareList } from "./list-text.js";
import { buildPopupEngine, composePopupText } from "./popup-filters.js";

async function sha256Hex(bytes) {
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

async function run(job) {
  const checked = [];
  for (const list of job.lists) {
    const result = checkList(new Uint8Array(list.buffer), list.title, list.active, list.format);
    if (!result.ok) return { ok: false, reason: result.reason, list: list.title };
    checked.push({ ...result, title: list.title, sha256: await sha256Hex(list.buffer) });
  }
  if (checked.every((c) => c.same)) return { ok: true, outcome: "current" };

  // The build's recipe (list-text.js); options come from the bundled engine-info, never from a list.
  let removed = 0;
  let texts;
  try {
    texts = checked.map((c, i) => {
      const prepared = prepareList(c.text, job.lists[i].prep || {});
      removed += prepared.stats.trusted;
      return prepared.text;
    });
  } catch {
    return { ok: false, reason: "parse" };
  }
  const started = Date.now();
  let composed;
  try {
    composed = composeEngine(composeText([...texts, job.ubo], job.extra), job.resources, job.resourcesSha256);
  } catch {
    return { ok: false, reason: "parse" };
  }
  const problem = countProblem(composed, job.bundledCounts);
  if (problem) return { ok: false, reason: problem };
  // Each list must still block its own canaries by itself (after the rule-count checks, so a
  // truncated download keeps its clearer reason).
  try {
    if (checked.some((c, i) => listCanaryFailures(texts[i], c.title, job.canaries, FiltersEngine, Request).length)) {
      return { ok: false, reason: "canary" };
    }
  } catch {
    return { ok: false, reason: "parse" };
  }
  if (canaryFailures(composed.engine, job.canaries, Request).length) return { ok: false, reason: "canary" };
  if (composed.bytes.byteLength > MAX_ENGINE_BYTES) return { ok: false, reason: "engine-too-large" };
  // BUG-113: the pop-up rules of the same prepared texts. Each list keeps at least half of the
  // pop-up rules it had in the bundled set, so a download cannot quietly drop them.
  let popup;
  try {
    popup = composePopupText(texts, job.extra);
    buildPopupEngine(popup.text);
  } catch {
    return { ok: false, reason: "parse" };
  }
  if (job.lists.some((l, i) => (l.popupRules || 0) >= 20 && popup.counts[i] * 2 < l.popupRules)) {
    return { ok: false, reason: "too-few-rules" };
  }
  const bytes = composed.bytes.slice().buffer; // own, transferable copy
  return {
    ok: true,
    outcome: "updated",
    bytes,
    sha256: await sha256Hex(bytes),
    lists: checked.map((c) => ({ title: c.title, version: c.header.version, sha256: c.sha256, expiresHours: c.header.expiresHours })),
    networkFilters: composed.networkFilters,
    cosmeticFilters: composed.cosmeticFilters,
    removed,
    popup: popup.text,
    popupSha256: await sha256Hex(new TextEncoder().encode(popup.text)),
    popupRules: popup.rules,
    parseMs: Date.now() - started,
  };
}

self.onmessage = async (event) => {
  let result;
  try {
    result = await run(event.data);
  } catch {
    result = { ok: false, reason: "parse" };
  }
  self.postMessage(result, result.bytes ? [result.bytes] : []);
};
