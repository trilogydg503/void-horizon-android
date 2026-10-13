"""Normal tab address restore; lazy page loads, Shield gate, no engine/media state restore."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ("    private val onDownload: ((WebResponse) -> Unit)? = null,\n", "    private val onDownload: ((WebResponse) -> Unit)? = null,\n    private val onChanged: () -> Unit = {},\n"),
        ("    /** Address-bar submission. */", """    private var restoreUrl: String? = null
    private var restoringAddress: String? = null

    /** Address-only restore: no navigation until selected, no playback/session-state restore. */
    fun prepareRestore(address: String, savedTitle: String) {
        restoreUrl = address.takeIf { it.isNotEmpty() }
        restoringAddress = restoreUrl
        url = address
        title = savedTitle
        started = address.isNotEmpty()
        committedUrl = address
    }

    fun activateRestored() {
        val address = restoreUrl ?: return
        restoreUrl = null
        load(address)
    }

    fun savedAddress(): String = restoreUrl ?: pendingUrl ?: committedUrl.ifEmpty { lastRequestedUrl.orEmpty() }

    /** Address-bar submission. */"""),
        ("        started = true\n        lastRequestedUrl = target", "        restoreUrl = null\n        if (restoringAddress != target) restoringAddress = null\n        started = true\n        lastRequestedUrl = target\n        onChanged()"),
        ("""                // BUG-002: a fresh session reports about:blank; show it as no address.
                this@BrowserTab.url = if (url == "about:blank") "" else url
                committedUrl = this@BrowserTab.url""", """                // BUG-022: initial about:blank can arrive after the selected restore is queued.
                // It does not replace either a selected or background tab's saved address.
                if (restoringAddress != null && url == "about:blank") return
                this@BrowserTab.url = if (url == "about:blank") "" else url
                restoringAddress = null
                committedUrl = this@BrowserTab.url
                onChanged()"""),
        ("            if (session === this@BrowserTab.session) this@BrowserTab.title = title.orEmpty()", "            if (session === this@BrowserTab.session &&\n                !(restoringAddress != null && title.isNullOrEmpty())) {\n                this@BrowserTab.title = title.orEmpty()\n                onChanged()\n            }"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ("import org.mozilla.geckoview.GeckoSession", "import com.voidhorizon.browser.profile.SavedSession\nimport com.voidhorizon.browser.profile.SavedTab\nimport com.voidhorizon.browser.profile.SessionStore\nimport org.mozilla.geckoview.GeckoSession"),
        (" * private tabs and session restore are later slices.", " * private tabs are a later slice. Normal addresses restore lazily without media state."),
        ("    private val downloads: DownloadController? = null,", "    private val downloads: DownloadController? = null,\n    val sessionStore: SessionStore? = null,"),
        ("    init {\n        tabs += selected\n    }", """    private var initializing = true

    init {
        val saved = sessionStore?.restored
        if (saved == null) {
            tabs += selected
        } else {
            saved.tabs.forEachIndexed { index, item ->
                val tab = if (index == 0) selected else create(opener = null, fromPage = false)
                tab.prepareRestore(item.url, item.title)
                tabs += tab
            }
            selected = tabs[saved.selected]
        }
        initializing = false
        selected.activateRestored()
        saveSession()
    }

    /** Called on tab/location/title changes and Activity backgrounding. Never saves private sessions. */
    fun saveSession() {
        if (initializing || tabs.isEmpty()) return
        val normal = tabs.filter { !it.session.settings.usePrivateMode }
        if (normal.isEmpty()) return
        sessionStore?.save(SavedSession(normal.map { SavedTab(it.savedAddress(), it.title) },
            normal.indexOf(selected).coerceAtLeast(0)))
    }"""),
        ("        selected = tab\n        return tab\n", "        selected = tab\n        saveSession()\n        return tab\n"),
        ("        if (tab in tabs) selected = tab", "        if (tab in tabs) {\n            selected = tab\n            tab.activateRestored()\n            saveSession()\n        }"),
        ("            selected = tab.opener?.takeIf { it in tabs } ?: tabs[index.coerceAtMost(tabs.lastIndex)]\n        }", "            selected = tab.opener?.takeIf { it in tabs } ?: tabs[index.coerceAtMost(tabs.lastIndex)]\n            selected.activateRestored()\n        }\n        saveSession()"),
        ("            onDownload = downloads?.let { controller -> controller::offer },", "            onDownload = downloads?.let { controller -> controller::offer },\n            onChanged = ::saveSession,"),
        ("        selected = tab\n        return tab.session", "        selected = tab\n        saveSession()\n        return tab.session"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt", [
        ("import com.voidhorizon.browser.profile.BookmarkStore", "import com.voidhorizon.browser.profile.BookmarkStore\nimport com.voidhorizon.browser.profile.SessionStore"),
        ("TabManager(engine(), SearchSettings(this), media(), downloads())", "TabManager(engine(), SearchSettings(this), media(), downloads(), SessionStore(File(filesDir, \"profile\")))"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [
        ("    override fun onCreate(savedInstanceState: Bundle?)", "    override fun onStop() {\n        (application as VoidHorizonApp).tabs().saveSession()\n        super.onStop()\n    }\n\n    override fun onCreate(savedInstanceState: Bundle?)"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ("                DownloadStatus(downloads)", "                DownloadStatus(downloads)\n                SessionNotice(tabs.sessionStore)"),
    ]),
])
