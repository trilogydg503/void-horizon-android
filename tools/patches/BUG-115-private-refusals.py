"""BUG-115 (and BUG-114): a private tab never refuses a page's new window outright, because Gecko then keeps
the private context alive after the last private tab closes.

- An empty new-window address (window.open('')) is about:blank and allowed, as on desktop (BUG-114); the
  page's later navigation of it goes through the normal checks, including Shield's in-tab pop-up refusal.
- Private tab, window to another scheme or to .onion/.i2p: the notice stays on the opener and Gecko gets a
  hidden throwaway session (RefusedWindow) that denies everything and closes itself. .onion/.i2p only while
  Horizon Shield is active, which cancels that window's first request before any lookup; otherwise the old
  refusal remains.
- Shield: a fresh page-opened window's navigation to .onion/.i2p is cancelled (separateNetworkTarget)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''        override fun onLoadRequest(session: GeckoSession, request: LoadRequest): GeckoResult<AllowOrDeny>? =
            if (!open || session !== this@BrowserTab.session) GeckoResult.deny() else
            when (val d = NavigationPolicy.decide(request.uri)) {''',
         '''        override fun onLoadRequest(session: GeckoSession, request: LoadRequest): GeckoResult<AllowOrDeny>? {
            if (!open || session !== this@BrowserTab.session) return GeckoResult.deny()
            val newWindow = request.target == GeckoSession.NavigationDelegate.TARGET_WINDOW_NEW
            // BUG-114: an empty new-window address is about:blank (desktop parity).
            val uri = if (newWindow) request.uri.ifEmpty { "about:blank" } else request.uri
            // BUG-115: a private tab's window is never refused here; onNewSession decides (see RefusedWindow).
            val refuse: GeckoResult<AllowOrDeny>? = if (newWindow && isPrivate) null else GeckoResult.deny()
            return when (val d = NavigationPolicy.decide(uri)) {'''),
        ('''                is NavigationPolicy.Decision.DenySeparateNetwork -> {
                    notice = TabNotice.SeparateNetwork(d.network)
                    GeckoResult.deny()
                }
                is NavigationPolicy.Decision.DenyExternalScheme -> {
                    notice = TabNotice.ExternalSchemeBlocked(d.scheme)
                    GeckoResult.deny()
                }
            }

        override fun onSubframeLoadRequest(''',
         '''                is NavigationPolicy.Decision.DenySeparateNetwork -> {
                    notice = TabNotice.SeparateNetwork(d.network)
                    refuse
                }
                is NavigationPolicy.Decision.DenyExternalScheme -> {
                    notice = TabNotice.ExternalSchemeBlocked(d.scheme)
                    refuse
                }
            }
        }

        override fun onSubframeLoadRequest('''),
        ('''        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {
            if (!open || session !== this@BrowserTab.session) return null
            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {''',
         '''        override fun onNewSession(session: GeckoSession, requested: String): GeckoResult<GeckoSession>? {
            if (!open || session !== this@BrowserTab.session) return null
            val uri = requested.ifEmpty { "about:blank" } // BUG-114
            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {'''),
        ('''                is NavigationPolicy.Decision.DenySeparateNetwork -> notice = TabNotice.SeparateNetwork(d.network)
                is NavigationPolicy.Decision.DenyExternalScheme -> notice = TabNotice.ExternalSchemeBlocked(d.scheme)
            }
            return null
        }''',
         '''                is NavigationPolicy.Decision.DenySeparateNetwork -> {
                    notice = TabNotice.SeparateNetwork(d.network)
                    // BUG-115: Shield cancels this window's first request before any lookup.
                    if (isPrivate && engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active) {
                        return GeckoResult.fromValue(RefusedWindow.create())
                    }
                }
                is NavigationPolicy.Decision.DenyExternalScheme -> {
                    notice = TabNotice.ExternalSchemeBlocked(d.scheme)
                    // BUG-115: another scheme makes no request from the throwaway window; nothing launches.
                    if (isPrivate) return GeckoResult.fromValue(RefusedWindow.create())
                }
            }
            return null
        }'''),
    ]),
    ("tools/shield/src/popup-filters.js", [
        ('''export function attachPopupEngine(''',
         '''/**
 * BUG-115: a .onion/.i2p address, which the app never loads (it needs a separate network). A private tab's
 * refused window to one opens as a hidden throwaway session; background.js cancels its first request here
 * so the name is never looked up.
 */
export function separateNetworkTarget(url) {
  try {
    const parsed = new URL(url);
    if (!/^(https?|wss?):$/.test(parsed.protocol)) return false;
    const host = parsed.hostname.toLowerCase().replace(/\\.$/, "");
    return host.endsWith(".onion") || host.endsWith(".i2p");
  } catch {
    return false;
  }
}

export function attachPopupEngine('''),
    ]),
    ("tools/shield/popup-filters.test.mjs", [
        ('''  buildPopupEngine, composePopupText, popupDecision, popupFilterText, popupRule, popupRuleLabel,
} from "./src/popup-filters.js";''',
         '''  buildPopupEngine, composePopupText, popupDecision, popupFilterText, popupRule, popupRuleLabel,
  separateNetworkTarget,
} from "./src/popup-filters.js";'''),
        ('''test("labels show the rule in list terms again", () => {''',
         '''test("separate-network windows (BUG-115): .onion/.i2p web addresses only", () => {
  for (const url of ["http://example.onion/", "https://abc.example.i2p/x?y=1", "http://EXAMPLE.ONION./",
    "ws://chat.example.i2p/", "https://user:pw@deep.sub.example.onion:8443/"]) {
    assert.equal(separateNetworkTarget(url), true, url);
  }
  for (const url of ["https://onion.example/", "https://example.com/i2p", "https://notonion/",
    "intent://example.onion#Intent;end", "about:blank", "", "not a url", "https://example.onion.com/"]) {
    assert.equal(separateNetworkTarget(url), false, url);
  }
});

test("labels show the rule in list terms again", () => {'''),
    ]),
    ("tools/shield/src/background.js", [
        ('''import { popupDecision, popupEngineFor } from "./popup-filters.js";''',
         '''import { popupDecision, popupEngineFor, separateNetworkTarget } from "./popup-filters.js";'''),
        ('''    const popupOpener = details.type === "main_frame" ? popupNavigation(details) : null;
''', '''    const popupOpener = details.type === "main_frame" ? popupNavigation(details) : null;
    if (popupOpener && separateNetworkTarget(details.url)) {
      // BUG-115: a page-opened window to .onion/.i2p never makes a request (no lookup of the name).
      popupTabs.delete(details.tabId);
      browser.tabs.remove(details.tabId).catch(() => {});
      return { cancel: true };
    }
'''),
    ]),
])
