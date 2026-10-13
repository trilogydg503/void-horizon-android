package com.voidhorizon.browser

import android.os.SystemClock
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.SearchSettings
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.profile.SavedSession
import com.voidhorizon.browser.profile.SavedTab
import com.voidhorizon.browser.profile.SessionStore
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** Process-death phases are invoked individually by Test-SessionRestore.ps1, never by the full suite. */
@RunWith(AndroidJUnit4::class)
class SessionRestoreTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val phased get() = InstrumentationRegistry.getArguments().getString("vhRestorePhase") == "true"

    private fun waitLoaded(tab: BrowserTab, address: String) {
        compose.waitUntil(30_000) { tab.url == address && !tab.loading && tab.protection.state?.url == address }
    }

    @Test fun lazyRestoreLoadsOnlySelectedThenSelectedBackgroundTab() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val temp = File(compose.activity.cacheDir, "session-lazy-test-${System.nanoTime()}").apply { mkdirs() }
        val addresses = listOf("http://localhost:8711/cold.html?run=restorelazy0", "http://localhost:8711/cold.html?run=restorelazy1")
        val store = SessionStore(temp)
        store.save(SavedSession(addresses.mapIndexed { i, url -> SavedTab(url, "Saved $i") }, 1))
        store.awaitWrites()
        val manager = compose.runOnIdle { TabManager(app.engine(), SearchSettings(compose.activity), app.media(),
            sessionStore = SessionStore(temp)) }
        try {
            assertEquals(2, manager.tabs.size)
            assertSame(manager.tabs[1], manager.selected)
            waitLoaded(manager.selected, addresses[1])
            SystemClock.sleep(1500)
            assertEquals("Saved 0", manager.tabs[0].title)
            assertNull(manager.tabs[0].protection.state)
            compose.runOnIdle { manager.select(manager.tabs[0]) }
            waitLoaded(manager.selected, addresses[0])
            compose.runOnIdle { manager.select(manager.tabs[1]) }
            assertFalse(manager.selected.loading)
        } finally {
            compose.runOnIdle { manager.tabs.toList().forEach { it.close() } }
            manager.sessionStore!!.awaitWrites()
            temp.deleteRecursively()
        }
    }

    @Test fun bug019FreshDownloadIsNotASavedPage() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val tabs = app.tabs()
        val prior = tabs.selected
        val fresh = compose.runOnIdle { tabs.newTab()!! }
        try {
            compose.runOnIdle { fresh.submit("localhost:8711/download/tool.apk?run=restoreDownload") }
            compose.waitUntil(20_000) { app.downloads().pending != null }
            compose.runOnIdle { app.downloads().decline(); tabs.saveSession() }
            tabs.sessionStore!!.awaitWrites()
            assertEquals("", fresh.savedAddress())
            assertEquals("", SessionStore(File(compose.activity.filesDir, "profile")).restored!!.tabs.last().url)
            assertFalse(fresh.started)
        } finally {
            compose.runOnIdle { tabs.close(fresh); tabs.select(prior) }
        }
    }

    @Test fun bug022InitialBlankKeepsSelectedAndBackgroundRestoredAddresses() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val tab = compose.runOnIdle { BrowserTab(app.engine(), SearchSettings(compose.activity), app.media()) }
        val address = "http://localhost:8711/cold.html?run=restoreBlank"
        try {
            compose.runOnIdle {
                tab.prepareRestore(address, "Saved title")
                tab.session.navigationDelegate!!.onLocationChange(tab.session, "about:blank", mutableListOf(), false)
                assertEquals(address, tab.url)
                tab.activateRestored()
                // Exercise the selected-tab ordering that failed the full suite.
                tab.session.navigationDelegate!!.onLocationChange(tab.session, "about:blank", mutableListOf(), false)
                tab.session.contentDelegate!!.onTitleChange(tab.session, "")
                assertEquals(address, tab.url)
                assertEquals("Saved title", tab.title)
                assertEquals(address, tab.savedAddress())
            }
            waitLoaded(tab, address)
            assertEquals("Cold load", tab.title)
        } finally { compose.runOnIdle { tab.close() } }
    }

    @Test fun prepareProcessDeath() {
        if (!phased) return
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val tabs = app.tabs()
        val dir = File(compose.activity.filesDir, "profile")
        tabs.sessionStore!!.awaitWrites()
        val backup = File(compose.activity.cacheDir, "vh-restore-original.json")
        check(!backup.exists()) { "Previous restore test backup still exists; recover it first" }
        File(dir, SessionStore.FILE).copyTo(backup)
        val first = tabs.selected
        compose.runOnIdle { tabs.tabs.filter { it !== first }.toList().forEach { tabs.close(it) } }
        for (i in 0..2) {
            val tab = if (i == 0) first else compose.runOnIdle { tabs.newTab()!! }
            val address = "http://localhost:8711/cold.html?run=restoredeath$i"
            compose.runOnIdle { tab.submit(address) }
            waitLoaded(tab, address)
        }
        compose.runOnIdle { tabs.select(tabs.tabs[1]); tabs.saveSession() }
        tabs.sessionStore!!.awaitWrites()
        assertEquals(3, SessionStore(dir).restored!!.tabs.size)
    }

    @Test fun verifyProcessDeath() {
        if (!phased) return
        val tabs = app.tabs()
        assertEquals(3, tabs.tabs.size)
        assertSame(tabs.tabs[1], tabs.selected)
        waitLoaded(tabs.selected, "http://localhost:8711/cold.html?run=restoredeath1")
        SystemClock.sleep(2000)
        assertNull(tabs.tabs[0].protection.state)
        assertNull(tabs.tabs[2].protection.state)
        assertFalse(app.media().playing)
        assertFalse(MediaPlaybackService.running)
        compose.runOnIdle { tabs.select(tabs.tabs[0]) }
        waitLoaded(tabs.selected, "http://localhost:8711/cold.html?run=restoredeath0")
    }

    @Test fun restoredPageDoesNotAutoplay() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val temp = File(compose.activity.cacheDir, "session-autoplay-test-${System.nanoTime()}").apply { mkdirs() }
        val store = SessionStore(temp)
        store.save(SavedSession(listOf(SavedTab("http://localhost:8711/restore-media.html?run=restoreAutoplay", "Media")), 0))
        store.awaitWrites()
        val manager = compose.runOnIdle { TabManager(app.engine(), SearchSettings(compose.activity), app.media(),
            sessionStore = SessionStore(temp)) }
        try {
            waitLoaded(manager.selected, "http://localhost:8711/restore-media.html?run=restoreAutoplay")
            SystemClock.sleep(3000)
            assertFalse("restored page must not play", app.media().playing)
            assertFalse(MediaPlaybackService.running)
        } finally {
            compose.runOnIdle { manager.selected.close() }
            manager.sessionStore!!.awaitWrites()
            temp.deleteRecursively()
        }
    }
}
