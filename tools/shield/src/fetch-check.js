// Slice 10a: Download image / Copy image. GeckoView has no "save image" call, so the app
// fetches the picture itself through Gecko's network stack. That fetch belongs to no tab, so
// Shield decides it first, here, exactly as the tab's own image request would be decided:
// private transport rules, the page's "Off for this site", then the active filter engine with
// the page as the source. A $redirect substitute counts as blocked (never downloaded).
import { privateTransport } from "./private-transport.js";

export const MAX_CHECK_URL = 8192;

/**
 * CHECK {request, tabId, generation, private, url} → CHECK_RESULT fields:
 * {decision: "allow" | "off", url} or {decision: "blocked" | "page-changed" | "invalid" | "unavailable"}.
 * [blocker] is null when Shield has no rules; nothing is allowed then.
 */
export function checkImageFetch(command, policy, blocker) {
  const url = command?.url;
  if (typeof url !== "string" || url.length > MAX_CHECK_URL) return { decision: "invalid" };
  let parsed;
  try { parsed = new URL(url); } catch { return { decision: "invalid" }; }
  if (!["http:", "https:"].includes(parsed.protocol) || parsed.username || parsed.password) {
    return { decision: "invalid" };
  }
  const page = Number.isInteger(command.tabId) ? policy.pages.get(command.tabId) : undefined;
  if (!page || page.generation !== command.generation || page.private !== (command.private === true)) {
    return { decision: "page-changed" };
  }
  const details = { url, type: "image", tabId: -1, requestId: `check-${command.request}`,
    originUrl: page.url, documentUrl: page.url, incognito: page.private };
  const transport = privateTransport(details);
  if (transport?.cancel) return { decision: "blocked" };
  const target = transport?.redirectUrl || url;
  if (!blocker) return { decision: "unavailable" };
  if (policy.disabled(page)) return { decision: "off", url: target };
  const response = blocker.onBeforeRequest(null, { ...details, url: target }) || {};
  if (response.cancel || response.redirectUrl) return { decision: "blocked" };
  return { decision: "allow", url: target };
}
