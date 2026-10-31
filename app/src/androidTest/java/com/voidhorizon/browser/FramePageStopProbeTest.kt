package com.voidhorizon.browser

import android.os.SystemClock
import android.util.Log
import androidx.test.core.app.ActivityScenario
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Test
import org.junit.runner.RunWith

/**
 * BUG-035 probe: does a fixture page whose cross-site (127.0.0.1) frame needs a content process
 * ever fail to finish loading? Loops the process situations seen before the historical timeout:
 * a frame process being torn down, a frame process left in a background tab, a private session
 * ending, and an Activity relaunch between loads. Full runs execute each scenario once; selecting
 * this class explicitly (`--class-name com.voidhorizon.browser.FramePageStopProbeTest`) repeats
 * each one (about 170 loads in total). `verify_frame_probe.py` audits the server side.
 *
 * On a stall it logs (tag [TAG]) tab state and this package's process/freezer state; no page
 * address, title text or other content. The fixture server log shows per run whether the
 * frame's own image (`/ok/frame-inner.gif?run=<id>`) was requested.
 */
@RunWith(AndroidJUnit4::class)
class FramePageStopProbeTest {
    private val instrumentation = InstrumentationRegistry.getInstrumentation()
    private val app get() = instrumentation.targetContext.applicationContext as VoidHorizonApp
    private val nonce = System.currentTimeMillis().toString(36)
    private var stalls = 0
    private var loads = 0
    private val stress = InstrumentationRegistry.getArguments().getString("class").orEmpty()
        .contains("FramePageStopProbeTest")

    private fun times(repeats: Int) = if (stress) repeats else 1

    private fun <T> main(block: () -> T): T {
        var result: Result<T>? = null
        instrumentation.runOnMainSync { result = runCatching(block) }
        return result!!.getOrThrow()
    }

    private fun waitFor(timeoutMs: Long, condition: () -> Boolean): Boolean {
        val end = SystemClock.uptimeMillis() + timeoutMs
        while (SystemClock.uptimeMillis() < end) {
            if (main(condition)) return true
            SystemClock.sleep(40)
        }
        return false
    }

    private fun ready() = check(waitFor(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }) {
        "Shield/navigation not ready"
    }

    private fun url(run: String) = "http://localhost:8711/cold.html?run=$run"

    private fun done(tab: BrowserTab, target: String) = tab.url == target && !tab.loading && tab.title.isNotEmpty()

    /** Starts [tab] on the cold fixture (two 127.0.0.1 frames) and reports whether it finished. */
    private fun load(tab: BrowserTab, run: String, label: String): Boolean {
        val target = url(run)
        main { tab.load(target) }
        loads++
        if (waitFor(15_000) { done(tab, target) }) return true
        stalls++
        val state = main {
            "label=$label run=$run urlMatch=${tab.url == target} loading=${tab.loading} progress=${tab.progress} " +
                "titleLength=${tab.title.length} notice=${tab.notice?.javaClass?.simpleName} private=${tab.isPrivate} " +
                "tabs=${app.tabs().tabs.size}"
        }
        Log.w(TAG, "STALL $state")
        processes("STALL $label")
        val late = waitFor(30_000) { done(tab, target) }
        Log.w(TAG, "STALL $label finishedWithinFurther30s=$late")
        if (!late) main { tab.stop() }
        return false
    }

    /** This package's processes and their freezer/oom state; read-only shell queries. */
    private fun processes(label: String) {
        val pkg = instrumentation.targetContext.packageName
        val ps = shell("ps -A -o PID,S,NAME").lines().filter { pkg in it }
        ps.forEach { Log.w(TAG, "$label ps $it") }
        shell("dumpsys activity processes $pkg").lines()
            .filter { "ProcessRecord{" in it || "isFrozen" in it || "curAdj=" in it || "curProcState" in it }
            .take(120).forEach { Log.w(TAG, "$label am ${it.trim()}") }
    }

    private fun shell(command: String): String {
        val descriptor = instrumentation.uiAutomation.executeShellCommand(command)
        return android.os.ParcelFileDescriptor.AutoCloseInputStream(descriptor).bufferedReader().use { it.readText() }
    }

    private fun closeAllBut(keep: BrowserTab) = main {
        app.tabs().tabs.filter { it !== keep }.forEach { app.tabs().close(it) }
        app.tabs().select(keep)
    }

    private fun summary(name: String) {
        Log.w(TAG, "SUMMARY $name loads=$loads stalls=$stalls")
        processes("END $name")
        assertEquals("$name: $stalls of $loads cold-fixture loads never finished", 0, stalls)
    }

    /** A frame process loses its last document (tab closed), then a new page needs that site at once. */
    @Test fun closedFrameTabThenImmediateLoad() {
        ActivityScenario.launch(MainActivity::class.java).use {
            ready()
            val home = main { app.tab() }
            repeat(times(20)) { i ->
                val first = main { app.tabs().newTab()!! }
                load(first, "bug035c$nonce${i}a", "close-first")
                val second = main { app.tabs().close(first); app.tabs().newTab()!! }
                load(second, "bug035c$nonce${i}b", "close-second")
                closeAllBut(home)
            }
            summary("closedFrameTabThenImmediateLoad")
        }
    }

    /** The frame site's process stays only in a background tab (eligible for freezing), then is reused. */
    @Test fun backgroundFrameTabThenLoad() {
        ActivityScenario.launch(MainActivity::class.java).use {
            ready()
            val home = main { app.tab() }
            val pauses = if (stress) listOf(0L, 0L, 0L, 3_000L, 3_000L, 3_000L, 12_000L, 12_000L, 20_000L, 20_000L) else listOf(0L, 3_000L)
            for ((i, pause) in pauses.withIndex()) {
                val background = main { app.tabs().newTab()!! }
                load(background, "bug035b$nonce${i}a", "background-first")
                val foreground = main { app.tabs().newTab()!! }
                if (pause > 0) {
                    SystemClock.sleep(pause)
                    processes("before-reuse pause=$pause")
                }
                load(foreground, "bug035b$nonce${i}b", "background-reuse pause=$pause")
                closeAllBut(home)
            }
            summary("backgroundFrameTabThenLoad")
        }
    }

    /** The same tab leaves the frame site for a frameless page, then needs the site again at once. */
    @Test fun navigateAwayThenBackToFramePage() {
        ActivityScenario.launch(MainActivity::class.java).use {
            ready()
            val home = main { app.tab() }
            val tab = main { app.tabs().newTab()!! }
            repeat(times(20)) { i ->
                load(tab, "bug035n$nonce${i}a", "away-first")
                val plain = "http://localhost:8711/scriptlet.html?run=bug035n$nonce${i}p"
                main { tab.load(plain) }
                waitFor(10_000) { tab.url == plain && !tab.loading }
                load(tab, "bug035n$nonce${i}b", "away-return")
            }
            closeAllBut(home)
            summary("navigateAwayThenBackToFramePage")
        }
    }

    /** The private session ends (its frame processes exit), then a normal tab needs the same site. */
    @Test fun privateSessionEndsThenNormalLoad() {
        ActivityScenario.launch(MainActivity::class.java).use {
            ready()
            val home = main { app.tab() }
            repeat(times(15)) { i ->
                val private = main { app.tabs().newTab(privateMode = true)!! }
                val normal = try {
                    load(private, "bug035p$nonce${i}a", "private-first")
                    main { app.tabs().close(private); app.tabs().newTab()!! }
                } finally { main { app.tabs().close(private) } } // BUG-092: never left open on failure
                load(normal, "bug035p$nonce${i}b", "private-then-normal")
                closeAllBut(home)
            }
            summary("privateSessionEndsThenNormalLoad")
        }
    }

    /**
     * The historical sequence: one test's Activity closes with a page loaded and the next
     * Activity starts a fixture load in the same selected tab right after launch.
     */
    @Test fun activityRelaunchThenImmediateLoad() {
        repeat(times(20)) { i ->
            ActivityScenario.launch(MainActivity::class.java).use {
                ready()
                val tab = main { app.tab() }
                load(tab, "bug035r$nonce${i}", "relaunch")
            }
        }
        summary("activityRelaunchThenImmediateLoad")
    }

    companion object {
        const val TAG = "VHFrameProbe"
    }
}
