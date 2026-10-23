package com.voidhorizon.browser

import android.media.session.MediaController
import android.media.session.PlaybackState
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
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

/**
 * Lock-screen / media-card controls (owner request 2026-10-13), driven through a real
 * MediaController on the app's platform session, as the system UI does. Fixture:
 * media_controls_fixtures.py (/media-controls.html, 8711/8712), a quiet 60 s tone; each
 * page event is reflected in its title "mc <run> <event> t=<seconds>".
 */
@RunWith(AndroidJUnit4::class)
class MediaControlsTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val run = "mc${SystemClock.uptimeMillis() % 1_000_000}"

    @After
    fun stopMedia() {
        compose.runOnIdle { app.media().stop() }
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's full-width Play button: a user gesture. */
    private fun tapPlay() {
        val location = IntArray(2)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    /** Opens the fixture, starts it with a real tap and returns a controller on the app's media session. */
    private fun play(handlers: Boolean): MediaController {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711/media-controls.html?run=$run&handlers=${if (handlers) 1 else 0}") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title == "mc $run idle" && !app.tab().loading }
        SystemClock.sleep(500) // let the page paint before the gesture (BUG-020)
        tapPlay()
        compose.waitUntil(timeoutMillis = 20_000) { app.media().playing && MediaPlaybackService.running }
        // BUG-023: inspect the notification actually posted by this app, without
        // notification-listener privileges or interacting with other apps.
        compose.waitUntil(10_000) {
            context.getSystemService(android.app.NotificationManager::class.java).activeNotifications.any {
                it.notification.smallIcon?.resId == R.drawable.ic_stat_void_horizon
            }
        }
        return compose.runOnIdle { MediaController(context, app.media().sessionToken) }
    }

    /** The media time (s) in the page's latest event title. */
    private fun shownTime(): Int = Regex(" t=(\\d+) ").find(app.tab().title)?.groupValues?.get(1)?.toInt() ?: -1

    /** How often the page reported [event] (a count per event type survives quick event bursts). */
    private fun count(event: String): Int = Regex(" $event=(\\d+)").find(app.tab().title)?.groupValues?.get(1)?.toInt() ?: 0

    /** Runs [action] and waits until the page reports [event] once more; returns the media time then. */
    private fun after(event: String, action: () -> Unit): Int {
        val before = count(event)
        action()
        compose.waitUntil(timeoutMillis = 10_000) { count(event) > before }
        return shownTime()
    }

    private fun MediaController.waitFor(check: (PlaybackState) -> Boolean) {
        compose.waitUntil(timeoutMillis = 10_000) { playbackState?.let(check) == true }
    }

    private fun PlaybackState.has(action: Long) = actions and action != 0L
    private fun PlaybackState.custom() = customActions.map { it.action }

    @Test
    fun pageTracksAreOfferedAndReachOnlyThePage() {
        val controller = play(handlers = true)
        controller.waitFor { it.has(PlaybackState.ACTION_SKIP_TO_NEXT) && it.has(PlaybackState.ACTION_SKIP_TO_PREVIOUS) }
        val state = controller.playbackState!!
        assertTrue(state.has(PlaybackState.ACTION_SEEK_TO))
        // The track slots are the page's; only Stop is a custom action, and no slot is reserved empty.
        assertEquals(listOf(MediaPlaybackService.ACTION_STOP), state.custom())
        assertFalse(controller.extras?.getBoolean("android.media.playback.ALWAYS_RESERVE_SPACE_FOR.ACTION_SKIP_TO_NEXT") ?: false)

        after("nexttrack") { controller.transportControls.skipToNext() }
        after("previoustrack") { controller.transportControls.skipToPrevious() }
        assertEquals(30, after("seekto") { controller.transportControls.seekTo(30_000) })
        assertTrue(app.media().playing)
    }

    @Test
    fun withoutTracksTheSlotsSkipTenSecondsAndStopReallyStops() {
        val controller = play(handlers = false)
        controller.waitFor { it.has(PlaybackState.ACTION_SEEK_TO) }
        val state = controller.playbackState!!
        assertFalse(state.has(PlaybackState.ACTION_SKIP_TO_NEXT) || state.has(PlaybackState.ACTION_SKIP_TO_PREVIOUS))
        assertEquals(
            listOf(MediaPlaybackService.ACTION_REWIND, MediaPlaybackService.ACTION_FORWARD, MediaPlaybackService.ACTION_STOP),
            state.custom(),
        )

        val start = after("seeked") { controller.transportControls.seekTo(20_000) }
        assertTrue("seek bar to 20 s landed at $start", start in 19..21)
        val forward = after("seeked") { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null) }
        assertTrue("forward from $start landed at $forward", forward in start + 9..start + 12)
        val back = after("seeked") { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_REWIND, null) }
        assertTrue("back from $forward landed at $back", back in forward - 11..forward - 8)

        after("pause") { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_STOP, null) }
        compose.waitUntil(timeoutMillis = 10_000) { !app.media().active && !MediaPlaybackService.running }

        // BUG-025: an inactive controller must not retain PLAYING or page metadata.
        controller.waitFor { it.state == PlaybackState.STATE_STOPPED && it.actions == 0L }
        assertTrue(controller.playbackState!!.customActions.isEmpty())
        assertEquals(null, controller.metadata)

        // A stale controller after Stop restarts nothing.
        val stopped = app.tab().title
        controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null)
        controller.transportControls.skipToNext()
        controller.transportControls.play()
        SystemClock.sleep(2_000)
        assertEquals(stopped, app.tab().title)
        assertFalse(app.media().playing || MediaPlaybackService.running)
    }
}
