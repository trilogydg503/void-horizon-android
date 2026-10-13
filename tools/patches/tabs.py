"""Phase 1: multiple tabs.

New files (written directly): browser/TabManager.kt, ui/TabsPanel.kt.
Existing files patched here:
  - BrowserTab: page new-window requests (target=_blank, window.open) open as
    a new tab through the navigation policy (same tab at the limit or without a
    manager); `opener`; close() releases media, Shield binding, the engine
    session and the Shield-ready listener; a closed tab never loads again.
  - BrowserEngine: removeNavigationListener().
  - VoidHorizonApp/MainActivity: the app owns a TabManager; tab() = selected.
  - BrowserScreen: tabs button + switcher; Back from a page-opened tab with no
    history closes it and returns to the opener.
  - Fixture /newtab.html: window.open and target=_blank to the cold Shield page.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
ENGINE = "app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt"
APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"
ACTIVITY = "app/src/main/java/com/voidhorizon/browser/MainActivity.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
STRINGS = "app/src/main/res/values/strings.xml"
FIXTURE = "tools/fixtures/shield_fixture_server.py"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("""    private val media: MediaPlayback,
) {
""",
             """    private val media: MediaPlayback,
    /** Opens a page-requested window as a new tab; null keeps the single-tab behavior (same tab). */
    private val openFromPage: ((BrowserTab) -> GeckoSession?)? = null,
    /** The tab whose page opened this one; Back from its first page returns there. */
    val opener: BrowserTab? = null,
    /** Created for a page's new window: Gecko opens the session and loads the page itself. */
    fromPage: Boolean = false,
) {
"""),
            ("""    var started: Boolean by mutableStateOf(false)
        private set""",
             """    var started: Boolean by mutableStateOf(fromPage)
        private set"""),
            ("""    init {
        session.open(engine.runtime)
        engine.onNavigationAllowed { pendingUrl?.let { load(it) } }
    }
""",
             """    private val onShieldReady: () -> Unit = { pendingUrl?.let { load(it) } }

    /** False once [close] ran; a closed tab never loads or plays again. */
    var open: Boolean = true
        private set

    init {
        // A page-requested window's session is opened by Gecko itself (GeckoView onNewSession contract).
        if (!fromPage) session.open(engine.runtime)
        engine.onNavigationAllowed(onShieldReady)
    }

    /** Releases media, Shield binding and the engine session (TabManager.close); nothing plays afterwards. */
    fun close() {
        if (!open) return
        open = false
        fullScreen = false
        engine.removeNavigationListener(onShieldReady)
        media.release(session)
        engine.protection.unbind(session)
        session.close()
    }
"""),
            ("""    fun load(target: String) {
        started = true""",
             """    fun load(target: String) {
        if (!open) return
        started = true"""),
            ("""            // Single-tab slice: a page's new-window request opens in this tab, through the same policy.
            when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> load(uri)""",
             """            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> {
                    val child = openFromPage?.invoke(this@BrowserTab)
                    if (child != null) return GeckoResult.fromValue(child)
                    load(uri)
                }"""),
        ]),
        (ENGINE, [
            ("""    fun onNavigationAllowed(listener: () -> Unit) {
        readyListeners += listener
    }
""",
             """    fun onNavigationAllowed(listener: () -> Unit) {
        readyListeners += listener
    }

    fun removeNavigationListener(listener: () -> Unit) {
        readyListeners -= listener
    }
"""),
        ]),
        (APP, [
            ("import com.voidhorizon.browser.browser.SearchSettings\n",
             "import com.voidhorizon.browser.browser.SearchSettings\nimport com.voidhorizon.browser.browser.TabManager\n"),
            ("    private var tab: BrowserTab? = null\n",
             "    private var tabs: TabManager? = null\n"),
            ("    fun tab(): BrowserTab = tab ?: BrowserTab(engine(), SearchSettings(this), media()).also { tab = it }\n",
             """    fun tabs(): TabManager = tabs ?: TabManager(engine(), SearchSettings(this), media()).also { tabs = it }

    /** The selected tab. */
    @MainThread
    fun tab(): BrowserTab = tabs().selected
"""),
        ]),
        (ACTIVITY, [
            ("        val tab = app.tab()\n", "        val tabs = app.tabs()\n"),
            ("BrowserScreen(engine = engine, tab = tab, versionName = versionName)",
             "BrowserScreen(engine = engine, tabs = tabs, versionName = versionName)"),
        ]),
        (SCREEN, [
            ("import com.voidhorizon.browser.browser.LoadFailure\n",
             "import com.voidhorizon.browser.browser.LoadFailure\nimport com.voidhorizon.browser.browser.TabManager\n"),
            ("""fun BrowserScreen(engine: BrowserEngine, tab: BrowserTab, versionName: String) {
    BackHandler(enabled = tab.canGoBack) { tab.goBack() }
""",
             """fun BrowserScreen(engine: BrowserEngine, tabs: TabManager, versionName: String) {
    val tab = tabs.selected
    BackHandler(enabled = tab.canGoBack) { tab.goBack() }
    // A tab a page opened returns to its opener once it has no history left.
    BackHandler(enabled = !tab.canGoBack && tab.opener != null) { tabs.close(tab) }
"""),
            ("                Toolbar(tab)\n", "                Toolbar(tab, tabs)\n"),
            ("""private fun Toolbar(tab: BrowserTab) {
    var editing by remember { mutableStateOf(false) }""",
             """private fun Toolbar(tab: BrowserTab, tabs: TabManager) {
    var tabsPanel by remember { mutableStateOf(false) }
    if (tabsPanel) TabsPanel(tabs) { tabsPanel = false }
    var editing by remember { mutableStateOf(false) }"""),
            ("""            NavButton("↻", stringResource(R.string.cd_reload), enabled = tab.started, onClick = tab::reload)
        }
    }
}
""",
             """            NavButton("↻", stringResource(R.string.cd_reload), enabled = tab.started, onClick = tab::reload)
        }
        TabsButton(tabs.tabs.size) {
            keyboard?.hide()
            focus.clearFocus(force = true)
            tabsPanel = true
        }
    }
}

@Composable
private fun TabsButton(count: Int, onClick: () -> Unit) {
    val label = stringResource(R.string.cd_tabs, count)
    TextButton(
        onClick = onClick,
        modifier = Modifier
            .size(48.dp)
            .semantics { contentDescription = label }
            .testTag("tabs_open"),
    ) {
        Text(
            if (count > 99) "∞" else count.toString(),
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier
                .border(1.5.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(6.dp))
                .padding(horizontal = 6.dp, vertical = 1.dp),
        )
    }
}
"""),
            ("import androidx.compose.foundation.background\n",
             "import androidx.compose.foundation.background\nimport androidx.compose.foundation.border\n"),
            ("import androidx.compose.foundation.text.KeyboardActions\n",
             "import androidx.compose.foundation.shape.RoundedCornerShape\nimport androidx.compose.foundation.text.KeyboardActions\n"),
        ]),
        (STRINGS, [
            ("    <string name=\"media_channel\">Media playback</string>\n",
             "    <string name=\"media_channel\">Media playback</string>\n"
             "    <string name=\"cd_tabs\">Open tabs: %1$d</string>\n"
             "    <string name=\"tabs_title\">Tabs (%1$d)</string>\n"
             "    <string name=\"tabs_new\">New tab</string>\n"
             "    <string name=\"tabs_blank\">New tab</string>\n"
             "    <string name=\"tabs_close\">Close tab: %1$s</string>\n"
             "    <string name=\"tabs_limit\">Tab limit reached (%1$d). Close a tab to open another.</string>\n"),
        ]),
        (FIXTURE, [
            ("""def fullscreen_page(run):""",
             """def newtab_page(run):
    \"\"\"Tabs: the top block opens the cold Shield page with window.open; the link below uses target=_blank.\"\"\"
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        f"<title>newtab {run}</title>"
        "<style>body{margin:0;background:#05080b;color:#e6edf1;font:16px sans-serif}"
        "#open{display:block;width:100%;height:220px;font-size:26px;background:#0b3d2e;color:#fff;border:0}"
        "a{display:block;padding:40px 16px;color:#21d4ed;font-size:22px}</style>"
        "</head><body>"
        f"<button id='open' onclick=\\"window.open('{FIRST}/cold.html?run={run}w','_blank')\\">window.open</button>"
        f"<a target='_blank' href='{FIRST}/cold.html?run={run}l'>target=_blank link</a>"
        "</body></html>"
    )


def fullscreen_page(run):"""),
            ("""            if p == "/fullscreen.html":""",
             """            if p == "/newtab.html":
                return self.send(200, "text/html; charset=utf-8", newtab_page(run).encode())
            if p == "/fullscreen.html":"""),
        ]),
    ])
