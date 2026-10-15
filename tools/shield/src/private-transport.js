// BUG-050: Gecko intentionally shares HTTPS-only exceptions across normal/private
// and container contexts. Private browsing cannot safely expose that exception UI.
// Enforce this before list readiness and site-Off handling, for all resource types.
export function blocksPrivateTransport(details) {
  if (!details.incognito) return false;
  let url;
  try { url = new URL(details.url); } catch { return true; }
  if (url.protocol !== 'http:' && url.protocol !== 'ws:') return false;
  const host = url.hostname;
  const loopback = host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' ||
    /^127\.\d+\.\d+\.\d+$/.test(host);
  return !loopback;
}
