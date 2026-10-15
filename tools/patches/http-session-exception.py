"""Owner-approved session-scoped HTTP exception and no pre-consent HTTP timeout probe."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('    private var failedUrl: String? = null',
         '    private var failedUrl: String? = null\n\n    /** Trusted HTTPS-only warning document; never a normal history visit. */\n    var httpWarning: Boolean by mutableStateOf(false)\n        private set'),
        ('        if (!open) return\n        permissions.navigate("") // BUG-032: reject old-document consent synchronously.',
         '        if (!open) return\n        httpWarning = false\n        notice = null\n        permissions.navigate("") // BUG-032: reject old-document consent synchronously.'),
        ('            if (session === this@BrowserTab.session && url != null) {\n                // BUG-022:',
         '            if (session === this@BrowserTab.session && url != null) {\n                if (httpWarning || url.startsWith("data:")) return\n                // BUG-022:'),
        ('''            if (session === this@BrowserTab.session) {
                loading = false
                failedUrl = uri
                notice = TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)
            }
            // BUG-015: halt and explain in trusted UI; no engine error page, no certificate/HTTPS-only bypass.
            return null''', '''            if (!open || session !== this@BrowserTab.session) return null
            loading = false
            failedUrl = uri
            notice = TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)
            val page = HttpErrorPage.forFailure(uri, error.code, isPrivate)
            httpWarning = page != null
            if (page != null) {
                // The engine owns the capability and applies its origin/session permission only
                // after a real tap in this local error document. No native bridge or TLS bypass.
                url = uri.orEmpty()
                return GeckoResult.fromValue(page)
            }
            return null'''),
        ('            if (session === this@BrowserTab.session) {\n                permissions.navigate("") // No consent for an uncommitted target',
         '            if (session === this@BrowserTab.session) {\n                if (!url.startsWith("data:")) httpWarning = false\n                permissions.navigate("") // No consent for an uncommitted target'),
        ('                this@BrowserTab.title = title.orEmpty()',
         '                if (title == HttpErrorPage.TITLE) return\n                this@BrowserTab.title = title.orEmpty()'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/LoadFailure.kt", [
        (' * No variant offers a way past a certificate or HTTPS-only failure.',
         ' * Certificates never offer a bypass. HTTPS-only errors may show a trusted local HTTP warning.'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('                        Toolbar(tab, tabs)\n                        ShieldStrip(engine, tab)',
         '                        Toolbar(tab, tabs)\n                        if (!tab.httpWarning && tab.url.startsWith("http://")) {\n                            Text(stringResource(R.string.connection_http), Modifier.padding(horizontal = 12.dp).testTag("connection_http"),\n                                color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodyMedium)\n                        }\n                        ShieldStrip(engine, tab)'),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('    <string name="notice_load_no_https">This site doesn\\\'t offer a secure (HTTPS) connection, so VOID HORIZON didn\\\'t load it. Opening insecure HTTP sites isn\\\'t available.</string>',
         '    <string name="notice_load_no_https">The HTTPS connection failed. The page below explains the option to allow unencrypted HTTP for this site for this browser session.</string>\n    <string name="connection_http">Not secure · HTTP connection is not encrypted</string>'),
    ]),
    ("app/src/main/assets/gecko/engine-prefs.json", [
        ('  "prefs": [',
         '  "prefs": [\n    {\n      "name": "dom.security.https_only_mode_send_http_background_request",\n      "value": false,\n      "why": "No anonymous HTTP timeout probe before explicit HTTP consent. HTTPS failure may take longer; owner-approved HTTP exception scope 2026-10-15.",\n      "defined_in": ["modules/libpref/init/StaticPrefList.yaml"]\n    },'),
    ]),
])
