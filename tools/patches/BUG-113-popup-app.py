"""BUG-113: Horizon Shield pop-up rules, app side (desktop BUG-141 parity).

- ShieldController.popup(): asks Shield (POPUP / POPUP_RESULT) whether a page may open a window at a
  target. No answer within 3 s, or no Shield connection, is Unavailable: the window is not opened.
- BrowserTab.onNewSession: with Shield active, the decision comes first; a refused window is never
  created (GeckoView treats a null session as "denied"; window.open returns null).
- Shield can close a page-opened tab whose first navigation (or a redirect in it) matched a pop-up rule
  (tabs.remove -> SessionTabDelegate.onCloseTab); TabManager allows that only for a tab opened by a page
  that has not shown a page yet."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
        ('''class ShieldPage {
    var state: PageProtection? by mutableStateOf(null)
        internal set
}''', '''class ShieldPage {
    var state: PageProtection? by mutableStateOf(null)
        internal set
}

/** BUG-113: Shield's answer for a page-opened window. Unavailable never opens it. */
enum class PopupCheck { ALLOW, BLOCK, UNAVAILABLE }'''),
        ('''    private val checks = mutableMapOf<Int, Pair<String, (FetchCheck) -> Unit>>()
''', '''    private val checks = mutableMapOf<Int, Pair<String, (FetchCheck) -> Unit>>()
    /** BUG-113: open POPUP checks, at most [MAX_POPUPS]. */
    private val popups = mutableMapOf<Int, (PopupCheck) -> Unit>()

    /**
     * BUG-113: Shield asks to close a page-opened tab whose first navigation matched a pop-up rule.
     * The tab manager decides (true = it closed that session's tab). Unset: nothing is closed.
     */
    var closePopupTab: ((GeckoSession) -> Boolean)? = null
'''),
        ('''    fun unbind(session: GeckoSession) {
        sessions.remove(session)
        bindings.remove(session)?.let { states.remove(it) }
        extension?.let { session.webExtensionController.setMessageDelegate(it, null, "horizon") }
    }''', '''    fun unbind(session: GeckoSession) {
        sessions.remove(session)
        bindings.remove(session)?.let { states.remove(it) }
        extension?.let {
            session.webExtensionController.setMessageDelegate(it, null, "horizon")
            session.webExtensionController.setTabDelegate(it, null)
        }
    }'''),
        ('''                    "CHECK_RESULT" -> checks.remove(json.optInt("request", -1))?.let { (asked, done) ->''',
         '''                    "POPUP_RESULT" -> popups.remove(json.optInt("request", -1))?.invoke(
                        when (json.optString("decision")) {
                            "allow" -> PopupCheck.ALLOW
                            "block" -> PopupCheck.BLOCK
                            else -> PopupCheck.UNAVAILABLE
                        })
                    "CHECK_RESULT" -> checks.remove(json.optInt("request", -1))?.let { (asked, done) ->'''),
        ('''    /** A port change answers every open CHECK with Unavailable: nothing is fetched on a stale answer. */
    private fun failChecks() {
        val open = checks.values.toList()
        checks.clear()
        open.forEach { (_, done) -> main.post { done(FetchCheck.Unavailable) } }
    }''', '''    /**
     * BUG-113: may the page at [opener] open a window at [target]? Shield judges it with the lists'
     * pop-up rules. [done] runs once on the main thread; no answer within 3 s means Unavailable.
     */
    fun popup(opener: String, target: String, private: Boolean, done: (PopupCheck) -> Unit) {
        val channel = port
        if (channel == null || popups.size >= MAX_POPUPS || opener.length > 16_384 || target.length > 16_384) {
            return done(PopupCheck.UNAVAILABLE)
        }
        val request = ++nextRequest
        popups[request] = done
        channel.postMessage(JSONObject().put("command", "POPUP").put("request", request)
            .put("opener", opener).put("target", target).put("private", private))
        main.postDelayed({ popups.remove(request)?.invoke(PopupCheck.UNAVAILABLE) }, 3_000)
    }

    /** A port change answers every open CHECK with Unavailable: nothing is fetched on a stale answer. */
    private fun failChecks() {
        val open = checks.values.toList()
        checks.clear()
        open.forEach { (_, done) -> main.post { done(FetchCheck.Unavailable) } }
        val waiting = popups.values.toList()
        popups.clear()
        waiting.forEach { done -> main.post { done(PopupCheck.UNAVAILABLE) } }
    }'''),
        ('''                return null
            }
        }, "horizon")
    }''', '''                return null
            }
        }, "horizon")
        // BUG-113: only the bundled Shield may ask to close a tab, and only a refused fresh pop-up closes.
        session.webExtensionController.setTabDelegate(ext, object : WebExtension.SessionTabDelegate {
            override fun onCloseTab(source: WebExtension?, closing: GeckoSession): GeckoResult<AllowOrDeny> {
                if (source?.id == ID && closing === session) {
                    main.post { closePopupTab?.invoke(closing) }
                }
                // The tab manager closes the tab itself; Gecko never closes a session on its own here.
                return GeckoResult.deny()
            }
        })
    }'''),
        ('''import org.mozilla.geckoview.GeckoResult''', '''import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.GeckoResult'''),
        ('''        private const val MAX_CHECKS = 4''', '''        private const val MAX_CHECKS = 4
        private const val MAX_POPUPS = 8'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''    /** The last location the engine committed (BUG-018): a download restores it. */
    private var committedUrl: String = ""
''', '''    /** The last location the engine committed (BUG-018): a download restores it. */
    private var committedUrl: String = ""

    /** Created for a page's new window (target=_blank, window.open). */
    val openedByPage: Boolean = fromPage

    /** BUG-113: no page shown yet (a fresh window may only have its initial about:blank). */
    val beforeFirstPage: Boolean get() = committedUrl.isEmpty() || committedUrl == "about:blank"
'''),
        ('''        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {
            if (!open || session !== this@BrowserTab.session) return null
            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> {
                    val child = openFromPage?.invoke(this@BrowserTab)
                    if (child != null) return GeckoResult.fromValue(child)
                    load(uri)
                }''', '''        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {
            if (!open || session !== this@BrowserTab.session) return null
            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> {
                    if (engine.shield !is com.voidhorizon.browser.engine.ShieldStatus.Active) {
                        return pageWindow(uri)?.let { GeckoResult.fromValue(it) }
                    }
                    // BUG-113: Horizon Shield's pop-up rules decide first, before any tab exists. A
                    // refusal (or no answer) completes with null: Gecko denies the window.
                    val result = GeckoResult<GeckoSession>()
                    engine.protection.popup(committedUrl, uri, isPrivate) { check ->
                        val stillHere = open && session === this@BrowserTab.session && session.isOpen
                        result.complete(if (check == com.voidhorizon.browser.shield.PopupCheck.ALLOW && stillHere) pageWindow(uri) else null)
                    }
                    return result
                }'''),
        ('''    /** Load start/stop and progress: the toolbar's progress bar and loading state. */''',
         '''    /** A page-requested window as a new tab, or this tab at the tab limit (then null). */
    private fun pageWindow(uri: String): GeckoSession? {
        val child = openFromPage?.invoke(this)
        if (child != null) return child
        load(uri)
        return null
    }

    /** Load start/stop and progress: the toolbar's progress bar and loading state. */'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('''    private var initializing = true

    init {''', '''    private var initializing = true

    /**
     * BUG-113: Shield refused a page-opened tab's first navigation (a pop-up rule matched after a
     * redirect or a later location change). Only such a tab, before it showed a page, is closed.
     */
    private fun closeRefusedPopup(session: GeckoSession): Boolean {
        val tab = tabs.firstOrNull { it.session === session } ?: return false
        if (!tab.openedByPage || !tab.beforeFirstPage) return false
        close(tab)
        return true
    }

    init {
        engine.protection.closePopupTab = ::closeRefusedPopup'''),
    ]),
])
