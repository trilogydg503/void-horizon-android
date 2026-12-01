package com.voidhorizon.browser.browser

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.media.MediaPlayback
import com.voidhorizon.browser.profile.HistoryStore
import com.voidhorizon.browser.profile.SavedSession
import com.voidhorizon.browser.profile.SavedTab
import com.voidhorizon.browser.profile.SessionStore
import org.mozilla.geckoview.GeckoSession

/**
 * The browser's tabs, owned outside Compose so pages survive recomposition,
 * rotation and Activity recreation. There is always at least one tab.
 *
 * Every tab's session is bound to Horizon Shield before its first navigation
 * (the built-in extension filters runtime-wide; the binding only adds the
 * per-page panel state). Closing a tab releases its media, Shield binding and
 * engine session, so nothing keeps playing from a closed tab. Private tabs share
 * Gecko's temporary private context; only normal addresses restore, without media state.
 */
class TabManager(
    private val engine: BrowserEngine,
    private val searchSettings: SearchSettings,
    private val media: MediaPlayback,
    private val downloads: DownloadController? = null,
    val sessionStore: SessionStore? = null,
    private val history: HistoryStore? = null,
) {
    val tabs = mutableStateListOf<BrowserTab>()

    var selected: BrowserTab by mutableStateOf(create(opener = null, fromPage = false))
        private set

    /** Process-local only; private tabs never contribute or consume this list. */
    var recentlyClosed: List<String> by mutableStateOf(emptyList())
        private set

    fun clearRecentlyClosed() { recentlyClosed = emptyList() }

    fun reopenClosed(address: String? = recentlyClosed.firstOrNull()): BrowserTab? {
        if (selected.isPrivate || !canOpen || address == null || address !in recentlyClosed) return null
        val safe = PageShare.url(address) ?: return null
        val index = recentlyClosed.indexOf(address)
        val tab = newTab() ?: return null
        recentlyClosed = recentlyClosed.toMutableList().also { it.removeAt(index) }
        tab.prepareRestore(safe, "")
        tab.activateRestored()
        saveSession()
        return tab
    }

    private var initializing = true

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
        engine.protection.closePopupTab = ::closeRefusedPopup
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
        // If the last normal tab was closed, replace its saved address with a blank normal tab.
        // Private addresses, titles and selection never reach disk.
        val saved = normal.map { SavedTab(it.savedAddress(), it.title) }.ifEmpty { listOf(SavedTab("", "")) }
        sessionStore?.save(SavedSession(saved, normal.indexOf(selected).coerceAtLeast(0)))
    }

    val canOpen: Boolean get() = tabs.size < MAX_TABS

    /** A new blank tab (New Tab panel; nothing loads until the user submits an address). */
    fun newTab(privateMode: Boolean = false): BrowserTab? {
        if (!canOpen) return null
        val tab = create(opener = null, fromPage = false, privateMode = privateMode)
        tabs += tab
        selected.permissions.invalidate()
        selected.find.close()
        selected.dismissLinkMenu()
        selected = tab
        saveSession()
        return tab
    }

    /**
     * A link or text from another app: always a new normal tab (never private, never replacing a
     * page, so other tabs' playback continues). Links go through the address rules and wait for
     * Shield like any first navigation; shared text waits for the user. At the tab limit the
     * selected tab only shows a notice.
     */
    fun openIncoming(incoming: Incoming): BrowserTab? {
        val tab = newTab(privateMode = false) ?: run { selected.notifyTabLimit(); return null }
        when (incoming) {
            is Incoming.Open -> tab.submit(incoming.url)
            is Incoming.Shared -> tab.offerShared(incoming.text, incoming.isLink)
        }
        return tab
    }

    /**
     * A link or image the user chose to open from a page's long-press menu (Slice 2): a new
     * tab right after [from], not selected. It loads only when selected, like a restored tab,
     * so nothing plays, reaches the network or enters history before the user switches.
     * A private tab opens only private tabs. [address] is already a normalized web address.
     */
    fun openInBackground(address: String, privateMode: Boolean, from: BrowserTab): BrowserTab? {
        if (from !in tabs) return null
        if (!canOpen) { from.notifyOpened(null); return null }
        val mode = privateMode || from.isPrivate
        val tab = create(opener = from.takeIf { it.isPrivate == mode }, fromPage = false, privateMode = mode)
        tab.prepareRestore(address, "")
        tabs.add(tabs.indexOf(from) + 1, tab)
        from.notifyOpened(tab)
        saveSession()
        return tab
    }

    fun select(tab: BrowserTab) {
        if (tab in tabs) {
            if (selected !== tab) {
                selected.permissions.invalidate()
                selected.find.close()
                selected.dismissLinkMenu()
            }
            selected = tab
            tab.activateRestored()
            saveSession()
        }
    }

    /** Closes [tab]; the next tab becomes selected (its opener first, if still open). */
    fun close(tab: BrowserTab) {
        val index = tabs.indexOf(tab)
        if (index < 0) return
        val wasSelected = tab === selected
        val closedAddress = tab.savedAddress()
        tabs.removeAt(index)
        tab.close()
        recentlyClosed = ClosedTabRules.push(recentlyClosed, closedAddress, tab.isPrivate)
        if (tab.isPrivate && tabs.none { it.isPrivate }) downloads?.endPrivateSession()
        if (tabs.isEmpty()) tabs += create(opener = null, fromPage = false)
        if (wasSelected) {
            selected = tab.opener?.takeIf { it in tabs } ?: tabs[index.coerceAtMost(tabs.lastIndex)]
            selected.activateRestored()
        }
        saveSession()
    }

    private fun create(opener: BrowserTab?, fromPage: Boolean, privateMode: Boolean = false): BrowserTab =
        BrowserTab(
            engine, searchSettings, media, openFromPage = ::openFromPage, opener = opener, fromPage = fromPage, isPrivate = privateMode,
            onDownload = downloads?.let { controller -> { response -> controller.offer(response, privateMode) } },
            onChanged = ::saveSession,
            history = history,
        ).also { tab ->
            tab.permissions.isCurrent = { tab.open && tab === selected }
        }

    /**
     * A page asked for a new window (target=_blank, window.open) and the navigation
     * policy allowed it: a new tab right after its opener, selected. Returns the
     * unopened session for Gecko to open, or null at the tab limit (the caller then
     * loads the address in the same tab, as before tabs existed).
     */
    private fun openFromPage(opener: BrowserTab): GeckoSession? {
        if (!canOpen) return null
        val tab = create(opener = opener, fromPage = true, privateMode = opener.isPrivate)
        tabs.add(tabs.indexOf(opener) + 1, tab)
        selected.permissions.invalidate()
        selected.find.close()
        selected.dismissLinkMenu()
        selected = tab
        saveSession()
        return tab.session
    }

    companion object {
        /** GeckoView tabs are heavy (one engine session each); keep memory bounded on a phone. */
        const val MAX_TABS = 32
    }
}
