"""BUG-083 regression: a tab open before Gecko restarts Shield must get its next page's status."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/ShieldReconnectTest.kt", [
    ('''        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active && app.engine().protection.connected }
        try {
''', '''        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active && app.engine().protection.connected }
        // BUG-083: this tab's page states come from the Shield instance that is about to restart.
        // Three loads give it generations above the restarted instance's first one.
        val tab = app.tab()
        repeat(3) { load(tab, "bug083before$it") }
        try {
'''),
    ('''            compose.runOnIdle { assertNull("stale notice after reconnect", app.engine().protection.error) }
''', '''            compose.runOnIdle { assertNull("stale notice after reconnect", app.engine().protection.error) }
            // The restarted Shield counts page generations from zero again; the same tab's next
            // page must still get its status (site line, "Turn off for this site").
            compose.waitUntil(timeoutMillis = 30_000) { app.engine().navigationAllowed }
            load(tab, "bug083after")
'''),
    ('''    private fun shield(): WebExtension =
''', '''    private fun load(tab: com.voidhorizon.browser.browser.BrowserTab, run: String) {
        val url = "http://localhost:8711/cold.html?run=$run"
        compose.runOnIdle { tab.submit(url) }
        compose.waitUntil(timeoutMillis = 20_000) { tab.url == url && !tab.loading }
        compose.waitUntil(timeoutMillis = 15_000) { tab.protection.state?.url == url }
    }

    private fun shield(): WebExtension =
'''),
])])
