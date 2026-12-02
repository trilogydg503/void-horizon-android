package com.voidhorizon.browser

import android.app.Application
import androidx.annotation.MainThread
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.SearchSettings
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.media.MediaPlayback
import com.voidhorizon.browser.profile.BookmarkStore
import com.voidhorizon.browser.profile.HistoryStore
import com.voidhorizon.browser.profile.SessionStore
import java.io.File

/**
 * Owns the browser engine and tabs for the main process. Gecko's child
 * processes also run this Application class, so nothing engine-related
 * happens in onCreate — the engine is created lazily by the first Activity.
 */
class VoidHorizonApp : Application() {
    private var engine: BrowserEngine? = null
    private var tabs: TabManager? = null
    private var media: MediaPlayback? = null
    private var bookmarks: BookmarkStore? = null
    private var history: HistoryStore? = null
    private var downloads: DownloadController? = null

    @MainThread
    fun engine(): BrowserEngine = engine ?: BrowserEngine.create(this).also { engine = it }

    /** For test tooling: never creates the tab manager (or the engine). */
    @MainThread
    fun tabsOrNull(): TabManager? = tabs

    @MainThread
    fun tabs(): TabManager = tabs ?: TabManager(engine(), SearchSettings(this), media(), downloads(), SessionStore(File(filesDir, "profile")), history()).also {
        tabs = it
        // BUG-116: only the app's own tab manager closes Shield-refused pop-ups (not a test's second manager).
        engine().protection.closePopupTab = it::closeRefusedPopup
    }

    /** The selected tab. */
    @MainThread
    fun tab(): BrowserTab = tabs().selected

    @MainThread
    fun media(): MediaPlayback = media ?: MediaPlayback(this).also { media = it }

    @MainThread
    fun downloads(): DownloadController = downloads ?: DownloadController(this).also { downloads = it }

    @MainThread
    fun bookmarks(): BookmarkStore = bookmarks ?: BookmarkStore(File(filesDir, "profile")).also { bookmarks = it }

    @MainThread
    fun history(): HistoryStore = history ?: HistoryStore(File(filesDir, "profile")).also { history = it }

    /** For the media service: never creates the bridge, so a stray service start plays nothing. */
    fun mediaOrNull(): MediaPlayback? = media
}
