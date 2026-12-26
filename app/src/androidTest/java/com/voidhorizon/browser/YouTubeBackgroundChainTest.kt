package com.voidhorizon.browser

import android.content.Intent
import android.media.session.MediaController
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlayback
import com.voidhorizon.browser.media.MediaPlaybackService
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** Real Gecko hidden-page scheduling; no test-injected playback shim. */
@RunWith(AndroidJUnit4::class)
class YouTubeBackgroundChainTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    private fun waitFor(timeout: Long, condition: () -> Boolean) {
        val until = SystemClock.elapsedRealtime() + timeout
        while (SystemClock.elapsedRealtime() < until) {
            var ready = false
            instrumentation.runOnMainSync { ready = condition() }
            if (ready) return
            SystemClock.sleep(100)
        }
        throw AssertionError("Timed out waiting for background chain")
    }

    @Test fun nextTrackStartsWhileActivityRemainsInBackground() = chain()

    @Test fun idleGuardDoesNotStrandTheNextBackgroundTrack() = chain(idleGuard = true)

    @Test fun explicitStopDoesNotBecomeANextTrack() = chain(idleGuard = true, stop = true)

    @Test fun stopDuringHandoffKeepsTheNextTrackSilent() = chain(stopInHandoff = true)

    @Test fun returningEndsTheHandoff() = chain(returnInHandoff = true)

    @Test fun handoffExpiresWithoutANextTrack() = chain(run = "solo105")

    /** The engine reports this track's end only as a pause, every time. */
    @Test fun bug125AnEndReportedOnlyAsAPauseStillGetsTheNextTrack() = chain(run = "late105")

    @Test fun bug125APageThatPausesMidTrackStaysPaused() = chain(run = "mid105")

    @Test fun bug125AUserPauseNearTheEndIsNotAnEnding() = chain(run = "solo105", pauseNearEnd = true)

    private fun chain(
        idleGuard: Boolean = false,
        stop: Boolean = false,
        stopInHandoff: Boolean = false,
        returnInHandoff: Boolean = false,
        pauseNearEnd: Boolean = false,
        run: String = if (idleGuard) "idle105" else "chain105",
    ) {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val original = app.tab()
        lateinit var tab: BrowserTab
        compose.runOnIdle { tab = app.tabs().newTab()!! }
        try {
            compose.runOnIdle { tab.submit("localhost:8711/youtube-chain.html?run=$run") }
            compose.waitUntil(20_000) { tab.title == "chain $run idle" && !tab.loading }
            // Let the first compositor frame arrive before the trusted fixture touch.
            SystemClock.sleep(700)
            val location = IntArray(2)
            lateinit var gecko: GeckoView
            compose.runOnIdle {
                gecko = view(compose.activity.window.decorView)!!
                gecko.getLocationOnScreen(location)
            }
            val x = location[0] + gecko.width / 2f
            val y = location[1] + 60 * gecko.resources.displayMetrics.density
            val at = SystemClock.uptimeMillis()
            instrumentation.sendPointerSync(MotionEvent.obtain(at, at, MotionEvent.ACTION_DOWN, x, y, 0))
            instrumentation.sendPointerSync(MotionEvent.obtain(at, at + 50, MotionEvent.ACTION_UP, x, y, 0))
            compose.waitUntil(10_000) { app.media().playing && tab.title.endsWith("playing1") }
            if (stop) compose.runOnIdle { app.media().stop() }
            compose.runOnIdle { assertTrue(compose.activity.moveTaskToBack(true)) }
            if (stop) {
                SystemClock.sleep(17_000)
                instrumentation.runOnMainSync {
                    assertTrue(!app.media().active && !MediaPlaybackService.running)
                    assertTrue(!tab.title.endsWith("playing2"))
                }
                return
            }
            if (pauseNearEnd) {
                val card = MediaController(compose.activity, app.media().sessionToken)
                waitFor(12_000) {
                    val state = card.playbackState
                    val near = state != null && app.media().playing &&
                        state.position + SystemClock.elapsedRealtime() - state.lastPositionUpdateTime >= 59_150
                    if (near) app.media().onNotificationAction(MediaPlaybackService.ACTION_PAUSE)
                    near
                }
            }
            if (pauseNearEnd || run == "mid105") {
                waitFor(12_000) { tab.title.endsWith("paused1") }
                SystemClock.sleep(4_000)
                instrumentation.runOnMainSync {
                    assertTrue("a pause was taken for an ending", app.media().active)
                    assertTrue(!app.media().playing && MediaPlaybackService.running)
                    assertTrue(tab.title.endsWith("paused1"))
                }
                return
            }
            waitFor(12_000) { tab.title.endsWith("ended1") }
            waitFor(5_000) { !app.media().active }
            if (stopInHandoff) {
                instrumentation.runOnMainSync {
                    assertTrue(MediaPlaybackService.running)
                    app.media().stop()
                }
                waitFor(20_000) { tab.title.endsWith("paused2") }
                instrumentation.runOnMainSync {
                    assertTrue(!app.media().playing && !MediaPlaybackService.running)
                }
                return
            }
            if (returnInHandoff) {
                instrumentation.runOnMainSync {
                    assertTrue(MediaPlaybackService.running)
                    compose.activity.startActivity(Intent(compose.activity, MainActivity::class.java))
                }
                waitFor(5_000) { !MediaPlaybackService.running }
                return
            }
            if (run == "solo105") {
                val waited = SystemClock.elapsedRealtime()
                waitFor(MediaPlayback.HANDOFF_MS + 5_000) {
                    if (SystemClock.elapsedRealtime() - waited < MediaPlayback.HANDOFF_MS - 5_000) {
                        assertTrue("service dropped early", MediaPlaybackService.running)
                    }
                    !MediaPlaybackService.running
                }
                return
            }
            // BUG-105: Android would refuse a restart outside instrumentation, so it must never stop here.
            waitFor(20_000) {
                assertTrue("service dropped before the next track", MediaPlaybackService.running)
                tab.title.endsWith("playing2") && app.media().playing
            }
            instrumentation.runOnMainSync { assertTrue(!app.engine().captureRuntime.foreground) }
        } finally {
            instrumentation.runOnMainSync {
                app.media().stop()
                app.tabs().close(tab)
                if (original in app.tabs().tabs) app.tabs().select(original)
                compose.activity.startActivity(Intent(compose.activity, MainActivity::class.java))
            }
        }
    }
}
