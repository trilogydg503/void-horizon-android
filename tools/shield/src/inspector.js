// Slice 8 request inspector. Opt-in, one tab at a time, nothing stored here.
// Everything that leaves this module is already redacted: a scheme plus a registrable
// site (or a generic label), never credentials, subdomains, port, path, query or fragment.
import { parse } from "tldts-experimental";
import { siteKey } from "./site-policy.js";

const TYPES = new Set(["main_frame", "sub_frame", "stylesheet", "script", "image", "imageset", "font",
  "object", "object_subrequest", "xmlhttprequest", "ping", "beacon", "csp_report", "media", "websocket",
  "web_manifest", "speculative", "xslt", "other"]);
const SCHEMES = new Set(["http", "https", "ws", "wss"]);
export const ACTIONS = new Set(["blocked", "replaced", "allowed", "off", "transport-upgraded",
  "transport-blocked", "unavailable"]);

export function inspectType(type) {
  return TYPES.has(type) ? type : "other";
}

export function inspectTarget(input) {
  let url;
  try { url = new URL(input); } catch { return "unreadable address"; }
  const scheme = url.protocol.slice(0, -1).toLowerCase();
  if (!SCHEMES.has(scheme)) return scheme === "data" || scheme === "blob" ? scheme : "other scheme";
  const host = url.hostname.toLowerCase().replace(/\.$/, "");
  if (host.endsWith(".onion") || host.endsWith(".i2p")) return `${scheme} · separate network`;
  if (host.startsWith("[") || /^[0-9.]+$/.test(host)) return `${scheme} · IP address`;
  if (!host.includes(".")) return `${scheme} · local name`;
  const parsed = parse(host, { allowPrivateDomains: true });
  if (parsed.isIp) return `${scheme} · IP address`;
  if (!parsed.domain || !/^[a-z0-9.-]{1,253}$/.test(parsed.domain)) return `${scheme} · unlisted site`;
  return `${scheme}://${parsed.domain}`;
}

/** First- or third-party relative to the tab's page, by the same site key Shield's controls use. */
function party(details, page) {
  if (details.type === "main_frame") return "first";
  const request = siteKey(details.url.replace(/^ws/, "http"));
  const top = page && siteKey(page.url);
  if (!request || !top) return "unknown";
  return request === top ? "first" : "third";
}

export class Inspection {
  constructor() { this.tabId = null; }

  /** INSPECT {tabId, on}: starts for one tab (replacing any other), or stops. */
  set(command) {
    if (command?.on === true && Number.isInteger(command.tabId) && command.tabId >= 0) this.tabId = command.tabId;
    else if (command?.on === false) this.tabId = null;
  }

  stop(tabId) {
    if (tabId === undefined || tabId === this.tabId) this.tabId = null;
  }

  /** The REQUEST event for this decision, or null when the tab is not being inspected. */
  record(details, action, page) {
    if (this.tabId === null || details.tabId !== this.tabId || !ACTIONS.has(action)) return null;
    const time = Number.isFinite(details.timeStamp) ? Math.round(details.timeStamp) : Date.now();
    return { event: "REQUEST", tabId: details.tabId, t: time, action, type: inspectType(details.type),
      target: inspectTarget(details.url), party: party(details, page) };
  }
}
