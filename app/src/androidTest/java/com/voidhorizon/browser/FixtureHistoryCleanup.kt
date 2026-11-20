package com.voidhorizon.browser

import android.net.Uri
import android.util.Log
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.HistoryStore
import com.voidhorizon.browser.shield.FilterUpdater
import org.junit.runner.Description
import org.junit.runner.Result
import org.junit.runner.notification.RunListener

/**
 * Instrumented tests run in the owner's real profile, and every fixture page they open
 * is a real visit. At the end of a run this removes only entries that the run itself
 * could have created: visited since the run started AND on a test-only address
 * (fixture hosts, the reserved example hosts, the search test's fixed query).
 * It also has OwnerSessionGuard put the owner's saved tabs back (BUG-028).
 * Registered for every run in app/build.gradle.kts. A run killed midway leaves its
 * fixture entries until the next completed run, which cleans up since the killed run's
 * start (BUG-108, InterruptedRunMarker).
 */
class FixtureHistoryCleanup : RunListener() {
    private var started = 0L

    override fun testRunStarted(description: Description?) {
        started = InterruptedRunMarker.begin(System.currentTimeMillis())
        // Before any activity starts: the run never triggers an automatic easylist.to check.
        FilterUpdater.automaticSuspended = true
        com.voidhorizon.browser.engine.BrowserEngine.httpFixturesForTesting =
            InstrumentationRegistry.getArguments().getString("vhHttpFixtures") == "true"
        OwnerSessionGuard.snapshot()
        OwnerDownloadGuard.snapshot()
        OwnerFilterChoiceGuard.snapshot()
        OwnerDownloadSettingGuard.snapshot()
        OwnerPageDisplayGuard.snapshot()
    }

    // BUG-092: all classes share one process. A private tab a failed test left open would stay
    // selected for every later class, so each test ends with none.
    override fun testFinished(description: Description?) {
        closeLeftoverPrivateTabs(description?.displayName)
    }

    override fun testRunFinished(result: Result?) {
        removeTestVisits(started)
        OwnerDownloadGuard.restore()
        OwnerSessionGuard.restore()
        OwnerFilterChoiceGuard.restore()
        OwnerDownloadSettingGuard.restore()
        OwnerPageDisplayGuard.restore()
        OwnerBookmarkGuard.restore()
        InterruptedRunMarker.finish() // Only after every restore above has completed.
    }

    companion object {
        // example.com: the opt-in vhRealSites test's normal tab (BUG-053).
        private val fixtureHosts = setOf("localhost", "127.0.0.1", "a.example.com", "example.com",
            "one.vh-http.invalid", "two.vh-http.invalid", "stale.vh-http.invalid",
            "restart.vh-http.invalid", "slow.vh-http.invalid")
        private const val SEARCH_TEST_QUERY = "void horizon browser"

        fun isTestVisit(url: String): Boolean {
            val uri = Uri.parse(url)
            val host = uri.host?.lowercase() ?: return false
            if (host in fixtureHosts) return true
            val search = host == "duckduckgo.com" || host.endsWith(".duckduckgo.com")
            return search && runCatching { uri.getQueryParameter("q") }.getOrNull() == SEARCH_TEST_QUERY
        }

        /** Uses only an existing tab manager: never starts the engine for a no-Activity test. */
        fun closeLeftoverPrivateTabs(test: String?) {
            val instrumentation = InstrumentationRegistry.getInstrumentation()
            val app = instrumentation.targetContext.applicationContext as VoidHorizonApp
            instrumentation.runOnMainSync {
                val manager = app.tabsOrNull() ?: return@runOnMainSync
                val left = manager.tabs.filter { it.isPrivate }
                left.forEach { manager.close(it) }
                if (left.isNotEmpty()) Log.w("VHTest", "$test left ${left.size} private tab(s) open; closed")
            }
        }

        fun removeTestVisits(since: Long) {
            val instrumentation = InstrumentationRegistry.getInstrumentation()
            val app = instrumentation.targetContext.applicationContext as VoidHorizonApp
            var store: HistoryStore? = null
            instrumentation.runOnMainSync {
                app.tabs().clearRecentlyClosed() // Tests start a new process; never leave fixture undo entries.
                store = app.history().also { history ->
                    history.entries.filter { it.lastVisited >= since && isTestVisit(it.url) }.forEach { history.remove(it.id) }
                }
            }
            store?.awaitWrites()
        }
    }
}
