package com.voidhorizon.browser.shield

import android.content.Context
import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject
import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.WebExtension

data class PageProtection(
    val tabId: Int, val generation: Int, val url: String, val site: String,
    val private: Boolean, val off: Boolean, val blocked: Int, val capped: Boolean,
)

class ShieldPage {
    var state: PageProtection? by mutableStateOf(null)
        internal set
}

/** BUG-113: Shield's answer for a page-opened window. Unavailable never opens it. */
enum class PopupCheck { ALLOW, BLOCK, UNAVAILABLE }

/** Trusted controls travel only through the bundled background port. Content can bind a page, never set policy. */
class ShieldController(context: Context) {
    private val preferences = context.getSharedPreferences("shield-sites-v1", Context.MODE_PRIVATE)
    private val main = Handler(Looper.getMainLooper())
    private var extension: WebExtension? = null
    private var port: WebExtension.Port? = null
    private val sessions = mutableMapOf<GeckoSession, ShieldPage>()
    private val bindings = mutableMapOf<GeckoSession, Int>()
    private val states = mutableMapOf<Int, PageProtection>()
    private var nextRequest = 0
    private var pendingRequest: Int? = null
    /** Slice 10a: open CHECKs for app image fetches (asked address, callback), at most [MAX_CHECKS]. */
    private val checks = mutableMapOf<Int, Pair<String, (FetchCheck) -> Unit>>()
    /** BUG-113: open POPUP checks, at most [MAX_POPUPS]. */
    private val popups = mutableMapOf<Int, (PopupCheck) -> Unit>()

    /**
     * BUG-113: Shield asks to close a page-opened tab whose first navigation matched a pop-up rule.
     * The tab manager decides (true = it closed that session's tab). Unset: nothing is closed.
     */
    var closePopupTab: ((GeckoSession) -> Boolean)? = null

    var changing: Boolean by mutableStateOf(false)
        private set
    var error: String? by mutableStateOf(null)
        private set
    var connected: Boolean by mutableStateOf(false)
        private set

    /** Slice 8: opt-in, in-memory decisions for one tab; cleared whenever the port changes. */
    val inspector = RequestInspector { send(it) }

    fun bind(session: GeckoSession): ShieldPage = sessions.getOrPut(session) { ShieldPage() }.also {
        extension?.let { installSessionDelegate(session, it) }
    }

    fun unbind(session: GeckoSession) {
        sessions.remove(session)
        bindings.remove(session)?.let { states.remove(it) }
        extension?.let {
            session.webExtensionController.setMessageDelegate(it, null, "horizon")
            session.webExtensionController.setTabDelegate(it, null)
        }
    }

    fun attach(extension: WebExtension) {
        this.extension = extension
        sessions.keys.forEach { installSessionDelegate(it, extension) }
    }

    private fun valid(sender: WebExtension.MessageSender) = sender.webExtension.id == ID

    fun connect(candidate: WebExtension.Port, event: (JSONObject) -> Unit) {
        if (candidate.name != "horizon" || !valid(candidate.sender) || candidate.sender.session != null ||
            candidate.sender.environmentType != WebExtension.MessageSender.ENV_TYPE_EXTENSION) {
            candidate.disconnect()
            return
        }
        port?.disconnect()
        port = candidate
        connected = true
        inspector.reset()
        failChecks()
        // BUG-076: a working reconnection replaces the previous port's disconnect notice.
        if (error == DISCONNECTED) error = null
        // BUG-083: generations count per Shield instance; a restarted one starts again from 1.
        states.clear()
        candidate.setDelegate(object : WebExtension.PortDelegate {
            override fun onPortMessage(message: Any, source: WebExtension.Port) {
                if (source !== port) return
                val json = message as? JSONObject ?: return
                when (json.optString("event")) {
                    "STATE" -> decode(json.optJSONObject("page"))?.let { update(it) }
                    "REQUEST" -> inspector.onEvent(json)
                    "POPUP_RESULT" -> popups.remove(json.optInt("request", -1))?.invoke(
                        when (json.optString("decision")) {
                            "allow" -> PopupCheck.ALLOW
                            "block" -> PopupCheck.BLOCK
                            else -> PopupCheck.UNAVAILABLE
                        })
                    "CHECK_RESULT" -> checks.remove(json.optInt("request", -1))?.let { (asked, done) ->
                        done(FetchCheck.parse(json.optString("decision"), json.optString("url").takeIf { json.has("url") }, asked))
                    }
                    "MODE_RESULT" -> {
                        if (json.optInt("request", -1) != pendingRequest) return
                        pendingRequest = null
                        changing = false
                        if (json.optBoolean("ok")) {
                            val sites = json.optJSONArray("offSites") ?: return
                            if (sites.length() > 512) return
                            val values = (0 until sites.length()).map { sites.optString(it) }.toSet()
                            preferences.edit().putStringSet("off", values).apply()
                        } else { error = "The page changed or the site choice could not be applied. Try again." }
                    }
                    else -> event(json)
                }
            }

            override fun onDisconnect(source: WebExtension.Port) {
                if (source !== port) return
                port = null
                connected = false
                inspector.reset()
                failChecks()
                changing = false
                pendingRequest = null
                error = DISCONNECTED
            }
        })
        candidate.postMessage(JSONObject().put("command", "INIT").put(
            "offSites", JSONArray(preferences.getStringSet("off", emptySet()).orEmpty().sorted()),
        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", savedSelection.json())
            .put("youtubeAds", savedYouTubeAds))
        bindings.values.toSet().forEach { candidate.postMessage(JSONObject().put("command", "SNAPSHOT").put("tabId", it)) }
    }

    /** Sends a trusted control command to Shield's background; false when not connected. */
    fun send(command: JSONObject): Boolean {
        val channel = port ?: return false
        channel.postMessage(command)
        return true
    }

    /**
     * Slice 10a: may the app fetch [url] for [page]? Shield decides it as the page's own image
     * request. [done] runs once on the main thread; no answer within 5 s means Unavailable.
     */
    fun check(page: PageProtection, url: String, done: (FetchCheck) -> Unit) {
        val channel = port
        if (channel == null || checks.size >= MAX_CHECKS) return done(FetchCheck.Unavailable)
        val request = ++nextRequest
        checks[request] = url to done
        channel.postMessage(JSONObject().put("command", "CHECK").put("request", request).put("tabId", page.tabId)
            .put("generation", page.generation).put("private", page.private).put("url", url))
        main.postDelayed({ checks.remove(request)?.second?.invoke(FetchCheck.Unavailable) }, 5_000)
    }

    /**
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
    }

    /** Balanced or Strict for every tab, private ones included; sent in INIT before the first page. */
    val savedStrict: Boolean get() = preferences.getBoolean(KEY_STRICT, false)

    fun saveStrict(strict: Boolean) = preferences.edit().putBoolean(KEY_STRICT, strict).apply()

    val savedSelection: ListSelection get() = ListSelection.decode(runCatching {
        JSONObject(preferences.getString("listSelection", "")!!)
    }.getOrNull()) ?: ListSelection()

    fun saveConfiguration(strict: Boolean, selection: ListSelection) {
        require(selection.valid && (!strict || selection.fanboy))
        preferences.edit().putBoolean(KEY_STRICT, strict).putString("listSelection", selection.json().toString()).apply()
    }

    /** YouTube Y2: "Remove YouTube video ads"; on unless the user turned it off. Sent in INIT. */
    val savedYouTubeAds: Boolean get() = preferences.getBoolean(KEY_YOUTUBE_ADS, true)

    fun saveYouTubeAds(on: Boolean) = preferences.edit().putBoolean(KEY_YOUTUBE_ADS, on).apply()

    fun setMode(page: PageProtection, off: Boolean) {
        val channel = port ?: return
        if (page.private || page.site.isEmpty() || changing) return
        val current = states[page.tabId] ?: return
        if (current.generation != page.generation || current.site != page.site) return
        error = null
        changing = true
        val request = ++nextRequest
        pendingRequest = request
        channel.postMessage(JSONObject().put("command", "MODE").put("request", request)
            .put("tabId", page.tabId).put("generation", page.generation).put("site", page.site).put("off", off))
        main.postDelayed({
            if (pendingRequest == request) {
                pendingRequest = null
                changing = false
                error = "Shield did not acknowledge the site choice. Check the status before retrying."
            }
        }, 5_000)
    }

    private fun update(page: PageProtection) {
        // Private snapshots are retained only while the specific live session is bound.
        if (page.private && page.tabId !in bindings.values) return
        if (states.size >= 128 && page.tabId !in states) {
            // BUG-082: never-bound tabs (failed loads, downloads) used to fill the map for good.
            val bound = bindings.values.toSet()
            states.keys.firstOrNull { it !in bound }?.let { states.remove(it) } ?: return
        }
        val previous = states[page.tabId]
        if (previous != null && page.generation < previous.generation) return
        states[page.tabId] = page
        bindings.forEach { (session, id) -> if (id == page.tabId) sessions[session]?.state = page }
    }

    private fun installSessionDelegate(session: GeckoSession, ext: WebExtension) {
        session.webExtensionController.setMessageDelegate(ext, object : WebExtension.MessageDelegate {
            override fun onMessage(nativeApp: String, message: Any, sender: WebExtension.MessageSender): GeckoResult<Any>? {
                if (nativeApp != "horizon" || !valid(sender) || sender.session !== session || !sender.isTopLevel ||
                    sender.environmentType != WebExtension.MessageSender.ENV_TYPE_CONTENT_SCRIPT) return null
                val json = message as? JSONObject ?: return null
                if (json.optString("event") != "BIND") return null
                val page = decode(json.optJSONObject("page")) ?: return null
                if (page.url != sender.url || page.private != session.settings.usePrivateMode) return null
                bindings[session] = page.tabId
                val latest = states[page.tabId]?.takeIf { it.generation >= page.generation } ?: page
                update(latest)
                // BIND travels through the content process. Refresh after binding so private
                // counts emitted before this callback need not be cached while unbound.
                port?.postMessage(JSONObject().put("command", "SNAPSHOT").put("tabId", page.tabId))
                return null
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
    }

    private fun decode(json: JSONObject?): PageProtection? {
        json ?: return null
        val id = json.optInt("tabId", -1)
        val generation = json.optInt("generation", -1)
        val count = json.optInt("blocked", -1)
        val url = json.optString("url")
        val site = json.optString("site")
        if (id < 0 || generation < 0 || count !in 0..4096 || url.length > 16_384 || site.length > 253) return null
        if (!url.startsWith("http://") && !url.startsWith("https://")) return null
        return PageProtection(id, generation, url, site, json.optBoolean("private"),
            json.optBoolean("off"), count, json.optBoolean("capped"))
    }

    companion object {
        const val ID = "horizon-shield@voidhorizon.browser"
        private const val KEY_STRICT = "strict"
        private const val KEY_YOUTUBE_ADS = "youtubeAds"
        private const val MAX_CHECKS = 4
        private const val MAX_POPUPS = 8
        const val DISCONNECTED = "Shield controls disconnected. Site status is unavailable."
    }
}
