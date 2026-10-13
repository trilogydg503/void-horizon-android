// Site keys use the already locked tldts PSL, including private suffixes.
import { parse } from "tldts-experimental";

export function siteKey(input) {
  try {
    const url = new URL(input);
    if (!['http:', 'https:'].includes(url.protocol)) return null;
    const host = url.hostname.toLowerCase().replace(/\.$/, '');
    if (!host || host.endsWith('.onion') || host.endsWith('.i2p')) return null;
    const parsed = parse(host, { allowPrivateDomains: true, validateHostname: true });
    // Experimental PSL compresses ordinary TLD rules: domain is authoritative,
    // isIcann alone is not. Never create a shared exception for a public suffix.
    if (!parsed.domain && (parsed.isIcann || parsed.isPrivate)) return null;
    return parsed.domain || host; // IP addresses and localhost remain exact-host.
  } catch { return null; }
}

/** Match patterns for normal-browsing Off sites, used to exclude scriptlet registrations. */
export function offMatchPatterns(sites) {
  const patterns = [];
  for (const site of [...sites].sort()) {
    patterns.push(`*://${site}/*`);
    if (site !== 'localhost' && !/^[0-9.]+$/.test(site) && !site.includes(':')) patterns.push(`*://*.${site}/*`);
  }
  return patterns;
}

export class SitePolicy {
  constructor() { this.off = new Set(); this.pages = new Map(); this.generation = 0; }

  initialize(sites) {
    if (!Array.isArray(sites) || sites.length > 512) throw new Error('Invalid site preferences');
    if (sites.some(s => typeof s !== 'string' || siteKey(`https://${s}/`) !== s)) {
      throw new Error('Noncanonical site preference');
    }
    this.off = new Set(sites);
  }

  observe(details) {
    if (details.tabId < 0) return null; // No tab association: keep blocking, do not attribute counts.
    let page = this.pages.get(details.tabId);
    if (details.type === 'main_frame') {
      if (!page || page.requestId !== details.requestId) {
        if (this.pages.size >= 128 && !this.pages.has(details.tabId)) return null;
        page = { tabId: details.tabId, generation: ++this.generation, requestId: details.requestId,
          url: details.url, private: !!details.incognito, seen: new Set(), capped: false };
        this.pages.set(details.tabId, page);
      } else { page.url = details.url; } // Redirect hops retain one document count.
    }
    return page || null;
  }

  disabled(page) {
    return !!page && !page.private && this.off.has(siteKey(page.url));
  }

  sameDocumentUrl(tabId, url) {
    const page = this.pages.get(tabId);
    if (!page || !siteKey(url)) return null;
    try {
      if (new URL(page.url).origin !== new URL(url).origin) return null;
    } catch { return null; }
    page.url = url;
    return page;
  }

  count(page, requestId) {
    if (!page || this.pages.get(page.tabId) !== page || page.seen.has(requestId)) return false;
    if (page.seen.size >= 4096) { page.capped = true; return false; }
    page.seen.add(requestId);
    return true;
  }

  snapshot(page) {
    if (!page) return null;
    return { tabId: page.tabId, generation: page.generation, url: page.url,
      site: siteKey(page.url), private: page.private, off: this.disabled(page),
      blocked: page.seen.size, capped: page.capped };
  }

  setMode(command) {
    const page = this.pages.get(command.tabId);
    if (!page || page.private || page.generation !== command.generation ||
        siteKey(page.url) !== command.site || !command.site || typeof command.off !== 'boolean') return false;
    if (command.off && !this.off.has(command.site) && this.off.size >= 512) return false;
    if (command.off) this.off.add(command.site); else this.off.delete(command.site);
    return true;
  }
}
