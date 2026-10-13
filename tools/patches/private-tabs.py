"""Private Gecko sessions, explicit UI, persistence exclusion and safe diagnostics."""
from patch_support import apply

BASE = "app/src/main/java/com/voidhorizon/browser/"

apply([
    (BASE + "browser/BrowserTab.kt", [
        ("    fromPage: Boolean = false,", "    fromPage: Boolean = false,\n    /** Immutable session mode, including popups and crash recovery. */\n    val isPrivate: Boolean = false,"),
        (".usePrivateMode(false).build()", ".usePrivateMode(isPrivate).build()"),
    ]),
    (BASE + "browser/TabManager.kt", [
        ("engine session, so nothing keeps playing from a closed tab. Normal tabs only;\n * private tabs are a later slice. Normal addresses restore lazily without media state.",
         "engine session, so nothing keeps playing from a closed tab. Private tabs share\n * Gecko's temporary private context; only normal addresses restore, without media state."),
        ("        if (normal.isEmpty()) return\n        sessionStore?.save(SavedSession(normal.map { SavedTab(it.savedAddress(), it.title) },\n            normal.indexOf(selected).coerceAtLeast(0)))",
         "        // If the last normal tab was closed, replace its saved address with a blank normal tab.\n        // Private addresses, titles and selection never reach disk.\n        val saved = normal.map { SavedTab(it.savedAddress(), it.title) }.ifEmpty { listOf(SavedTab(\"\", \"\")) }\n        sessionStore?.save(SavedSession(saved, normal.indexOf(selected).coerceAtLeast(0)))"),
        ("    fun newTab(): BrowserTab? {", "    fun newTab(privateMode: Boolean = false): BrowserTab? {"),
        ("        val tab = create(opener = null, fromPage = false)\n        tabs += tab", "        val tab = create(opener = null, fromPage = false, privateMode = privateMode)\n        tabs += tab"),
        ("    private fun create(opener: BrowserTab?, fromPage: Boolean): BrowserTab =", "    private fun create(opener: BrowserTab?, fromPage: Boolean, privateMode: Boolean = false): BrowserTab ="),
        ("opener = opener, fromPage = fromPage,", "opener = opener, fromPage = fromPage, isPrivate = privateMode,"),
        ("create(opener = opener, fromPage = true)", "create(opener = opener, fromPage = true, privateMode = opener.isPrivate)"),
    ]),
    (BASE + "ui/TabsPanel.kt", [
        ("            if (!tabs.canOpen) {", "            TextButton(\n                onClick = { if (tabs.newTab(privateMode = true) != null) dismiss() },\n                enabled = tabs.canOpen, modifier = Modifier.testTag(\"tabs_new_private\"),\n            ) { Text(stringResource(R.string.tabs_new_private)) }\n            if (!tabs.canOpen) {"),
        ("        Column(modifier = Modifier.weight(1f)) {\n            Text(label", "        Column(modifier = Modifier.weight(1f)) {\n            if (tab.isPrivate) Text(stringResource(R.string.private_label), color = MaterialTheme.colorScheme.primary)\n            Text(label"),
    ]),
    (BASE + "ui/BrowserScreen.kt", [
        ("    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)", "    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)\n    PrivateWindow(tabs.tabs.any { it.isPrivate })"),
        ("                Toolbar(tab, tabs)", "                if (tab.isPrivate) PrivateTabNotice()\n                Toolbar(tab, tabs)"),
        ("enabled = tab.started && BookmarkRules.acceptableUrl(tab.url),", "enabled = !tab.isPrivate && tab.started && BookmarkRules.acceptableUrl(tab.url),"),
    ]),
    (BASE + "engine/BrowserEngine.kt", [
        (".configFilePath(writeConfig(app, debuggable))", ".configFilePath(writeConfig(app))"),
        ("configFilePath is honoured in all builds (GeckoRuntime 158). Debug\n         * builds also log DNS/HTTP to files/gecko/net.log.moz_log so engine\n         * self-traffic can be verified on the phone.", "configFilePath is honoured in all builds (GeckoRuntime 158). Detailed\n         * network logging is disabled, including debug builds: private URLs must\n         * never reach disk. UID socket sampling remains available for self-traffic."),
        ('''        private fun writeConfig(context: Context, debuggable: Boolean): String {
            val dir = File(context.filesDir, "gecko").apply { mkdirs() }
            val env = if (debuggable) {
                dir.listFiles { f -> f.name.startsWith("net.log") }?.forEach { it.delete() }
                mapOf(
                    "MOZ_LOG" to "timestamp,sync,nsHostResolver:5,nsHttp:3",
                    "MOZ_LOG_FILE" to File(dir, "net.log").absolutePath,
                )
            } else {
                emptyMap()
            }
            val file = File(dir, "engine-config.yaml")
            file.writeText(EngineConfig.render(EnginePrefsAsset.load(context), env))''',
         '''        private fun writeConfig(context: Context): String {
            val dir = File(context.filesDir, "gecko").apply { mkdirs() }
            // Remove only the project's previous debug network logs.
            dir.listFiles { f -> f.name.startsWith("net.log") }?.forEach { it.delete() }
            val file = File(dir, "engine-config.yaml")
            file.writeText(EngineConfig.render(EnginePrefsAsset.load(context), emptyMap()))'''),
    ]),
    (BASE + "media/MediaPlayback.kt", [
        ("    private var owner: GeckoSession? = null", "    private val closedSessions = java.util.WeakHashMap<GeckoSession, Boolean>()\n    private var owner: GeckoSession? = null"),
        ("            control(session, mediaSession)\n            update()", "            if (session in closedSessions) return\n            control(session, mediaSession)\n            update()"),
        ("            title = plain(meta.title)\n            artist = plain(meta.artist)", "            title = if (session.settings.usePrivateMode) context.getString(R.string.private_media) else plain(meta.title)\n            artist = if (session.settings.usePrivateMode) \"\" else plain(meta.artist)"),
        ("            control(session, mediaSession)\n            if (!playing)", "            if (session in closedSessions) return\n            control(session, mediaSession)\n            if (!playing)"),
        ("            pageFeatures[session] = features", "            if (session in closedSessions) return\n            pageFeatures[session] = features"),
        ("            seeksSent[session]?.let { sent ->", "            if (session in closedSessions) return\n            seeksSent[session]?.let { sent ->"),
        ("            fullscreenSession = if (enabled)", "            if (session in closedSessions) return\n            fullscreenSession = if (enabled)"),
        ("    fun release(session: GeckoSession) {\n        pageFeatures", "    fun release(session: GeckoSession) {\n        closedSessions[session] = true\n        pageFeatures"),
        ("            title = \"\"\n            artist = \"\"", "            title = if (session.settings.usePrivateMode) context.getString(R.string.private_media) else \"\"\n            artist = \"\""),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ("    <string name=\"tabs_new\">New tab</string>", "    <string name=\"tabs_new\">New tab</string>\n    <string name=\"tabs_new_private\">New private tab</string>\n    <string name=\"private_label\">Private tab</string>\n    <string name=\"private_disclosure\">No saved tabs or history. Private tabs share temporary cookies and site data, cleared when the last private tab closes. Downloads you save stay on the phone. Sites and your network can still see your activity.</string>\n    <string name=\"private_media\">Playing in a private tab</string>"),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ("from session_fixtures import restore_media_page", "from session_fixtures import restore_media_page\nfrom private_fixtures import private_response"),
        ("        if not third:\n            if p ==", "        if not third:\n            private = private_response(p, query, run, THIRD)\n            if private is not None:\n                return self.send(*private)\n            if p =="),
    ]),
])
