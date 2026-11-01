package com.voidhorizon.browser

import android.graphics.Color
import android.media.MediaMetadata
import android.media.session.MediaController
import android.media.session.PlaybackState
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** The shipped MAIN-world fallback is injected by the DEBUG manifest, never by the fixture page. */
@RunWith(AndroidJUnit4::class)
class YouTubeMediaControlsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val run = "ytc${SystemClock.uptimeMillis() % 1_000_000}"
    private val created = mutableListOf<BrowserTab>()
    private var original: BrowserTab? = null

    @After fun cleanup() {
        compose.runOnIdle {
            app.media().stop()
            created.forEach { app.tabs().close(it) }
            original?.takeIf { it in app.tabs().tabs }?.let { app.tabs().select(it) }
        }
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    private fun tapPlay() {
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60 * view.resources.displayMetrics.density).toInt().coerceAtMost(bitmap.height - 1)
                val ready = bitmap.getPixel(bitmap.width / 8, y) == Color.rgb(11, 61, 46)
                bitmap.recycle()
                ready
            }
        }
        val location = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(location) }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60 * view.resources.displayMetrics.density
        val now = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(now, now, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(now, now + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    private fun play(): Pair<BrowserTab, MediaController> {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val tab = compose.runOnIdle {
            original = app.tab()
            app.tabs().newTab()!!.also { created += it }
        }
        compose.runOnIdle { tab.submit("localhost:8711/youtube-controls.html?run=$run") }
        compose.waitUntil(20_000) { tab.title == "ytc $run idle" && !tab.loading }
        tapPlay()
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        // BUG-094: playing locally is not proof the server received its report.
        // The fixture publishes this only after the complete successful response.
        compose.waitUntil(10_000) { Regex(" reportedPlaying=[1-9][0-9]*").containsMatchIn(tab.title) }
        val controller = compose.runOnIdle {
            MediaController(InstrumentationRegistry.getInstrumentation().targetContext, app.media().sessionToken)
        }
        compose.waitUntil(10_000) {
            controller.playbackState?.actions?.and(PlaybackState.ACTION_SEEK_TO) != 0L &&
                controller.metadata?.getLong(MediaMetadata.METADATA_KEY_DURATION) == 60_000L
        }
        return tab to controller
    }

    private fun seeked(tab: BrowserTab, action: () -> Unit): Int {
        fun count() = Regex(" seeked=(\\d+)").find(tab.title)?.groupValues?.get(1)?.toInt() ?: 0
        val before = count()
        action()
        compose.waitUntil(10_000) { count() > before }
        return Regex(" t=(\\d+)").find(tab.title)!!.groupValues[1].toInt()
    }

    @Test fun youtubeFallbackSeeksThePlayingTabWhileAnotherTabIsSelected() {
        val (tab, controller) = play()
        val state = controller.playbackState!!
        assertFalse(state.actions and (PlaybackState.ACTION_SKIP_TO_NEXT or PlaybackState.ACTION_SKIP_TO_PREVIOUS) != 0L)
        assertEquals(listOf(MediaPlaybackService.ACTION_REWIND, MediaPlaybackService.ACTION_FORWARD, MediaPlaybackService.ACTION_STOP),
            state.customActions.map { it.action })
        val start = seeked(tab) { controller.transportControls.seekTo(20_000) }
        compose.runOnIdle { app.tabs().newTab()!!.also { created += it } }
        val forward = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null) }
        assertTrue("10 s forward: $start -> $forward", forward in start + 9..start + 12)
        val back = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_REWIND, null) }
        assertTrue("10 s back: $forward -> $back", back in forward - 11..forward - 8)
        assertTrue(app.media().playing)
        assertFalse(app.tab().started) // selected blank tab never receives the seek
        // BUG-029: repeat reversals immediately after each engine seek acknowledgement.
        repeat(6) {
            val base = seeked(tab) { controller.transportControls.seekTo(20_000) }
            val next = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null) }
            val previous = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_REWIND, null) }
            assertTrue("rapid forward $base -> $next", next in base + 9..base + 12)
            assertTrue("rapid reverse $next -> $previous", previous in next - 11..next - 8)
        }

        controller.transportControls.pause()
        compose.waitUntil(10_000) { !app.media().playing }
        seeked(tab) { controller.transportControls.seekTo(35_000) }
        SystemClock.sleep(500)
        assertFalse("Seeking must not start paused playback", app.media().playing)
        controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_STOP, null)
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running && controller.playbackState?.state == PlaybackState.STATE_STOPPED }
        controller.transportControls.play()
        controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null)
        SystemClock.sleep(1_000)
        assertFalse(app.media().active || app.media().playing || MediaPlaybackService.running)
    }

    @Test fun closingTheYouTubePlayerReleasesControlsAndAStaleControllerCannotRestartIt() {
        val (tab, controller) = play()
        compose.runOnIdle { app.tabs().close(tab) }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running && controller.playbackState?.actions == 0L }
        assertEquals(PlaybackState.STATE_STOPPED, controller.playbackState!!.state)
        assertEquals(null, controller.metadata)
        controller.transportControls.play()
        controller.transportControls.seekTo(30_000)
        SystemClock.sleep(1_000)
        assertFalse(app.media().playing || MediaPlaybackService.running)
    }
}
