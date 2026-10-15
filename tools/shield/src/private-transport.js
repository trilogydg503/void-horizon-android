// BUG-050: Gecko intentionally shares HTTPS-only exceptions across normal/private
// and container contexts. Private browsing cannot safely expose that exception UI.
// Enforce this before list readiness and site-Off handling, for all resource types.
// BUG-052: ordinary private http:// is redirected to https:// (HTTPS-only behaviour
// without exceptions) instead of refused; ws:// and unparsable URLs are cancelled.
// Returns the blocking response, or null when the request is not affected.
export function privateTransport(details) {
  if (!details.incognito) return null;
  let url;
  try { url = new URL(details.url); } catch { return { cancel: true }; }
  if (url.protocol !== 'http:' && url.protocol !== 'ws:') return null;
  const host = url.hostname;
  const loopback = host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' ||
    /^127\.\d+\.\d+\.\d+$/.test(host);
  if (loopback) return null;
  if (url.protocol === 'ws:') return { cancel: true };
  url.protocol = 'https:';
  return { redirectUrl: url.href };
}
