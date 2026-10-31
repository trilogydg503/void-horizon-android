package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.assertIsOff
import androidx.compose.ui.test.assertIsOn
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.shield.ShieldController
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoView
import org.mozilla.geckoview.WebExtensionController.EnableSource
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * YouTube Y2: "Remove YouTube video ads". The debug engine registers the YouTube scriptlets for the
 * fixture host too, so /scriptlet.html (YouTube's three CSPs, inline player data) shows whether they
 * ran. Server audit: tools/fixtures/verify_youtube_video_ads.py. Needs ports 8711/8712.
 */
@RunWith(AndroidJUnit4::class)
class YouTubeVideoAdsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val updates get() = app.engine().updates
    private val protection get() = app.engine().protection
    private var ownerChoice = true

    private val removed = "set=absent prune=absent video=kept/kept"
    private val untouched = "set=present prune=present video=kept/kept"

    @Before fun ready() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && protection.connected && updates.lists != null }
        ownerChoice = protection.savedYouTubeAds
        youtubeAds(true)
    }

    @After fun cleanup() {
        compose.runOnIdle { if (app.media().active) app.media().stop() }
        youtubeAds(ownerChoice)
    }

    private fun youtubeAds(on: Boolean) {
        assertTrue(compose.runOnIdle { updates.setYouTubeAds(on) })
        compose.waitUntil(30_000) { !updates.switchingYouTubeAds }
        assertTrue(updates.youtubeAdsResult.toString(), updates.youtubeAdsResult!!.ok)
        assertEquals(on, updates.lists!!.youtubeAds)
        assertEquals(on, protection.savedYouTubeAds)
    }

    // The fixture title names its run, so a previous page's title is never mistaken for this one.
    private fun load(run: String): String {
        compose.runOnIdle { app.tab().submit("http://localhost:8711/scriptlet.html?run=$run") }
        compose.waitUntil(20_000) { app.tab().title.startsWith("scriptlet $run: ") && !app.tab().loading }
        return app.tab().title.removePrefix("scriptlet $run: ")
    }

    @Test fun panelSwitchIsOnByDefaultTurnsOffAndIsReadOnlyInPrivateTabs() {
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_youtube_ads").performScrollTo().assertIsOn()
        compose.onNodeWithTag("shield_youtube_ads").performClick()
        compose.waitUntil(30_000) { !updates.switchingYouTubeAds && updates.lists?.youtubeAds == false }
        compose.onNodeWithTag("shield_youtube_ads").performScrollTo().assertIsOff()
        assertEquals(false, protection.savedYouTubeAds)
        FailureCapture.capture("youtube-video-ads-panel", compose, compose.activity)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        val private = compose.runOnIdle { app.tabs().newTab(true)!! }
        try {
            compose.onNodeWithTag("shield_panel_open").performClick()
            compose.onNodeWithTag("shield_youtube_ads").performScrollTo().assertIsNotEnabled()
            compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        } finally { compose.runOnIdle { app.tabs().close(private) } }
    }

    @Test fun offStopsTheScriptletsInNormalAndPrivateTabsAndSurvivesAShieldRestart() {
        assertEquals(removed, load("ytads-on"))
        youtubeAds(false)
        assertEquals(untouched, load("ytads-off"))
        val private = compose.runOnIdle { app.tabs().newTab(true)!! }
        try {
            assertEquals(untouched, load("ytads-private-off"))
        } finally { compose.runOnIdle { app.tabs().close(private) } }
        // A fresh background has no in-memory choice: it must take the saved INIT before READY.
        val extension = await { app.engine().runtime.webExtensionController.list() }.single { it.id == ShieldController.ID }
        val disabled = await { app.engine().runtime.webExtensionController.disable(extension, EnableSource.USER) }
        try {
            compose.waitUntil(15_000) { !protection.connected }
        } finally { await { app.engine().runtime.webExtensionController.enable(disabled, EnableSource.USER) } }
        compose.waitUntil(30_000) { protection.connected && app.engine().shield is ShieldStatus.Active && updates.lists?.youtubeAds == false }
        assertEquals(untouched, load("ytads-restart-off"))
        youtubeAds(true)
        assertEquals(removed, load("ytads-backon"))
    }

    @Test fun switchingDoesNotReloadThePageOrStopUserStartedMedia() {
        compose.runOnIdle { app.tab().submit("http://localhost:8711/media-bg.html?run=ytads-media") }
        compose.waitUntil(20_000) { app.tab().title == "media ytads-media" && !app.tab().loading }
        val location = IntArray(2)
        val view = compose.runOnIdle { gecko(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        youtubeAds(false)
        youtubeAds(true)
        // The server audit requires two distinct 2-second ticks before Stop.
        SystemClock.sleep(6_000)
        assertTrue(app.media().playing && MediaPlaybackService.running)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running }
    }

    private fun gecko(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { gecko(view.getChildAt(it)) }
        else -> null
    }

    private fun <T> await(call: () -> GeckoResult<T>): T {
        val latch = CountDownLatch(1)
        var value: T? = null
        var failure: Throwable? = null
        compose.runOnUiThread { call().accept({ value = it; latch.countDown() }, { failure = it; latch.countDown() }) }
        assertTrue(latch.await(20, TimeUnit.SECONDS))
        failure?.let { throw AssertionError(it) }
        return value!!
    }
}
