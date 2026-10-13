package com.voidhorizon.browser

import android.app.NotificationManager
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * BUG-016: user-started page media holds the mediaPlayback foreground service and
 * media notification only while active, and Stop releases both. Uses the fixture
 * page tools/fixtures/shield_fixture_server.py /media-bg.html (ports 8711/8712) and
 * plays a quiet tone briefly. Background survival itself is checked on the phone
 * with the app in the background (HANDOFF), which an instrumented test cannot hold.
 */
@RunWith(AndroidJUnit4::class)
class MediaPlaybackTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's full-width Play button (top of the page): a user gesture. */
    private fun tapPlay() {
        val location = IntArray(2)
        compose.runOnIdle { geckoView(compose.activity.window.decorView)!!.getLocationOnScreen(location) }
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    private fun mediaNotification() =
        context.getSystemService(NotificationManager::class.java).activeNotifications
            .firstOrNull { it.id == MediaPlaybackService.NOTIFICATION_ID }

    private fun mediaNotificationShown() = mediaNotification() != null

    @Test
    fun bug016PlayingMediaHoldsForegroundServiceAndStopReleasesIt() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711/media-bg.html?run=mediatest") }
        compose.waitUntil(timeoutMillis = 20_000) { app.tab().title == "media mediatest" && !app.tab().loading }
        try {
            tapPlay()
            compose.waitUntil(timeoutMillis = 20_000) { app.media().playing && MediaPlaybackService.running }
            compose.waitUntil(timeoutMillis = 5_000) { mediaNotificationShown() }
            // BUG-023: the media card's app-icon slot shows the VOID HORIZON glyph.
            val icon = mediaNotification()!!.notification.smallIcon
            assertEquals(context.packageName, icon.resPackage)
            assertEquals(R.drawable.ic_stat_void_horizon, icon.resId)
        } finally {
            compose.runOnIdle { app.media().stop() }
        }
        compose.waitUntil(timeoutMillis = 10_000) { !MediaPlaybackService.running && !app.media().active }
        assertFalse(app.media().playing)
        // The system removes notifications asynchronously; it must be gone shortly after Stop.
        compose.waitUntil(timeoutMillis = 5_000) { !mediaNotificationShown() }
        assertTrue(app.tab().notice == null)
    }
}
