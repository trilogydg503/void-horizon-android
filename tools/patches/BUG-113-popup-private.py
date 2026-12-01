"""BUG-113 private tabs (BUG-115): refusing a private tab's new window (onNewSession -> null) keeps Gecko's
private context alive after the last private tab closes. Private tabs therefore skip the pre-check: the
window opens as a page-opened tab and Horizon Shield refuses its first navigation inside the pop-up and
closes it (the path already used for redirects), which ends the private context normally."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''                    if (engine.shield !is com.voidhorizon.browser.engine.ShieldStatus.Active) {
                        return pageWindow(uri)?.let { GeckoResult.fromValue(it) }
                    }''', '''                    // BUG-115: a refused window in a private tab keeps Gecko's private context alive
                    // after the last private tab closes, so private tabs skip the pre-check. Shield
                    // still refuses a listed pop-up inside the new tab (first navigation and
                    // redirects) and closes that tab.
                    if (engine.shield !is com.voidhorizon.browser.engine.ShieldStatus.Active || isPrivate) {
                        return pageWindow(uri)?.let { GeckoResult.fromValue(it) }
                    }'''),
    ]),
])
