package com.voidhorizon.browser.browser

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.media.MediaPlayback
import org.mozilla.geckoview.GeckoSession

/**
 * The browser's tabs, owned outside Compose so pages survive recomposition,
 * rotation and Activity recreation. There is always at least one tab.
 *
 * Every tab's session is bound to Horizon Shield before its first navigation
 * (the built-in extension filters runtime-wide; the binding only adds the
 * per-page panel state). Closing a tab releases its media, Shield binding and
 * engine session, so nothing keeps playing from a closed tab. Normal tabs only;
 * private tabs and session restore are later slices.
 */
class TabManager(
    private val engine: BrowserEngine,
    private val searchSettings: SearchSettings,
    private val media: MediaPlayback,
    private val downloads: DownloadController? = null,
) {
    val tabs = mutableStateListOf<BrowserTab>()

    var selected: BrowserTab by mutableStateOf(create(opener = null, fromPage = false))
        private set

    init {
        tabs += selected
    }

    val canOpen: Boolean get() = tabs.size < MAX_TABS

    /** A new blank tab (New Tab panel; nothing loads until the user submits an address). */
    fun newTab(): BrowserTab? {
        if (!canOpen) return null
        val tab = create(opener = null, fromPage = false)
        tabs += tab
        selected = tab
        return tab
    }

    fun select(tab: BrowserTab) {
        if (tab in tabs) selected = tab
    }

    /** Closes [tab]; the next tab becomes selected (its opener first, if still open). */
    fun close(tab: BrowserTab) {
        val index = tabs.indexOf(tab)
        if (index < 0) return
        val wasSelected = tab === selected
        tabs.removeAt(index)
        tab.close()
        if (tabs.isEmpty()) tabs += create(opener = null, fromPage = false)
        if (wasSelected) {
            selected = tab.opener?.takeIf { it in tabs } ?: tabs[index.coerceAtMost(tabs.lastIndex)]
        }
    }

    private fun create(opener: BrowserTab?, fromPage: Boolean): BrowserTab =
        BrowserTab(
            engine, searchSettings, media, openFromPage = ::openFromPage, opener = opener, fromPage = fromPage,
            onDownload = downloads?.let { controller -> controller::offer },
        )

    /**
     * A page asked for a new window (target=_blank, window.open) and the navigation
     * policy allowed it: a new tab right after its opener, selected. Returns the
     * unopened session for Gecko to open, or null at the tab limit (the caller then
     * loads the address in the same tab, as before tabs existed).
     */
    private fun openFromPage(opener: BrowserTab): GeckoSession? {
        if (!canOpen) return null
        val tab = create(opener = opener, fromPage = true)
        tabs.add(tabs.indexOf(opener) + 1, tab)
        selected = tab
        return tab.session
    }

    companion object {
        /** GeckoView tabs are heavy (one engine session each); keep memory bounded on a phone. */
        const val MAX_TABS = 32
    }
}
