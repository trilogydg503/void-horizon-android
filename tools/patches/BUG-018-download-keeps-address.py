"""BUG-018: a download does not change the tab's page or address.

BUG-003 shows a typed address at once; a download never commits a location, so
the typed download URL stayed in the address bar (and a fresh tab showed a
blank page). The tab now remembers the last committed location and restores it
when the engine hands the response over as a download; a tab that never showed
a page returns to the New Tab panel.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("""    private var lastRequestedUrl: String? = null
""",
             """    private var lastRequestedUrl: String? = null

    /** The last location the engine committed (BUG-018): a download restores it. */
    private var committedUrl: String = ""
"""),
            ("""                // BUG-002: a fresh session reports about:blank; show it as no address.
                this@BrowserTab.url = if (url == "about:blank") "" else url""",
             """                // BUG-002: a fresh session reports about:blank; show it as no address.
                this@BrowserTab.url = if (url == "about:blank") "" else url
                committedUrl = this@BrowserTab.url"""),
            ("""            if (session === this@BrowserTab.session && open && handler != null) {
                handler(response)""",
             """            if (session === this@BrowserTab.session) {
                // BUG-018: a download is not a navigation; keep the shown page and its address.
                url = committedUrl
                loading = false
                if (committedUrl.isEmpty()) started = false
            }
            if (session === this@BrowserTab.session && open && handler != null) {
                handler(response)"""),
        ]),
    ])
