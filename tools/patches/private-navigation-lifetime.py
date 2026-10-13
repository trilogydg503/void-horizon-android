"""Keep explicit opens from saved content private; reject callbacks from dead sessions."""
from patch_support import apply

BASE = "app/src/main/java/com/voidhorizon/browser/"
apply([
    (BASE + "ui/BookmarksPanel.kt", [("tabs.newTab()?.submit(bookmark.url)", "tabs.newTab(privateMode = tabs.selected.isPrivate)?.submit(bookmark.url)")]),
    (BASE + "ui/HistoryPanel.kt", [("tabs?.newTab()?.submit(entry.url)", "tabs?.let { it.newTab(privateMode = it.selected.isPrivate) }?.submit(entry.url)")]),
    (BASE + "browser/BrowserTab.kt", [
        ("            when (val d = NavigationPolicy.decide(request.uri)) {", "            if (!open || session !== this@BrowserTab.session) GeckoResult.deny() else\n            when (val d = NavigationPolicy.decide(request.uri)) {"),
        ("        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {", "        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {\n            if (!open || session !== this@BrowserTab.session) return null"),
    ]),
])
