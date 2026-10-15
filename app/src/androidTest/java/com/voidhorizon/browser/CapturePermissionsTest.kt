package com.voidhorizon.browser

import android.Manifest
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoView

/** No Android dialog is approved by automation and no media leaves the loopback fixture. */
@RunWith(AndroidJUnit4::class)
class CapturePermissionsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } } }

    private fun load(privateMode: Boolean = false, kind: String = "both"): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val run = "capture${SystemClock.uptimeMillis()}"
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8715/?run=$run&kind=$kind") } }
        compose.waitUntil(20_000) { tab.title == "capture $run: ready" && !tab.loading }
        return tab
    }

    @Test fun normalAndPrivatePagesCannotCaptureByDefault() {
        for (privateMode in listOf(false, true)) {
            val tab = load(privateMode)
            assertEquals("http://localhost:8715", tab.permissions.origin)
            tap(60)
            compose.waitUntil(15_000) { tab.title.contains(": denied-") }
            assertFalse(tab.permissions.ask || tab.permissions.active)
            assertNull(tab.permissions.request)
        }
    }

    @Test fun deniedPromptRejectsOnceAndNavigationResetsThePageChoice() {
        val tab = load(kind = "camera")
        compose.onNodeWithTag("permissions_open").performClick()
        compose.onNodeWithTag("permissions_origin").assertIsDisplayed()
        compose.onNodeWithTag("permissions_ask").performClick()
        val calls = mutableListOf<Boolean>()
        compose.runOnIdle {
            tab.permissions.onAndroidPermissionsRequest(tab.session, arrayOf(Manifest.permission.CAMERA), object : GeckoSession.PermissionDelegate.Callback {
                override fun grant() { calls += true }
                override fun reject() { calls += false }
            })
        }
        // Missing Android permission requires a native consent prompt. If already granted by the owner,
        // use a media request instead (the protected default MediaSource is a synthetic camera).
        if (calls == listOf(true)) {
            calls.clear()
            compose.runOnIdle {
                tab.permissions.onMediaPermissionRequest(tab.session, "http://localhost:8715/", arrayOf(object : GeckoSession.PermissionDelegate.MediaSource() {}), null,
                    object : GeckoSession.PermissionDelegate.MediaCallback {
                        override fun grant(video: GeckoSession.PermissionDelegate.MediaSource?, audio: GeckoSession.PermissionDelegate.MediaSource?) { calls += true }
                        override fun reject() { calls += false }
                    })
            }
        }
        compose.onNodeWithTag("capture_deny").performClick()
        assertEquals(listOf(false), calls)
        compose.runOnIdle { tab.permissions.answer(true); tab.reload() }
        compose.waitUntil(15_000) { !tab.permissions.ask && !tab.loading && tab.permissions.origin != null }
        assertEquals(listOf(false), calls)
        assertFalse(tab.permissions.ask)
    }

    @Test fun crossOriginBackgroundAndClosedSessionRequestsRejectWithoutPrompt() {
        val tab = load()
        compose.runOnIdle { tab.permissions.allowAsking() }
        val calls = mutableListOf<Boolean>()
        fun media(uri: String) {
            tab.permissions.onMediaPermissionRequest(tab.session, uri, arrayOf(object : GeckoSession.PermissionDelegate.MediaSource() {}), null,
                object : GeckoSession.PermissionDelegate.MediaCallback {
                    override fun grant(video: GeckoSession.PermissionDelegate.MediaSource?, audio: GeckoSession.PermissionDelegate.MediaSource?) { calls += true }
                    override fun reject() { calls += false }
                })
        }
        compose.runOnIdle {
            media("http://127.0.0.1:8715/")
            media("http://localhost:8716/")
            app.tabs().newTab()!!.also { owned += it }
            media("http://localhost:8715/")
            app.tabs().select(tab)
            tab.close()
            media("http://localhost:8715/")
        }
        assertEquals(listOf(false, false, false, false), calls)
        assertNull(tab.permissions.request)
    }

    @Test fun tabSwitchRejectsPendingConsentAndLateAnswerCannotGrant() {
        val tab = load()
        val calls = mutableListOf<Boolean>()
        compose.runOnIdle {
            tab.permissions.allowAsking()
            tab.permissions.onMediaPermissionRequest(tab.session, "http://localhost:8715/", arrayOf(object : GeckoSession.PermissionDelegate.MediaSource() {}), null,
                object : GeckoSession.PermissionDelegate.MediaCallback {
                    override fun grant(video: GeckoSession.PermissionDelegate.MediaSource?, audio: GeckoSession.PermissionDelegate.MediaSource?) { calls += true }
                    override fun reject() { calls += false }
                })
            assertNotNull(tab.permissions.request)
            app.tabs().newTab()!!.also { owned += it }
            tab.permissions.answer(true)
        }
        assertEquals(listOf(false), calls)
        assertNull(tab.permissions.request)
    }

    @Test fun queuedReloadRejectsConsentBeforeAnyEngineCallback() {
        val tab = load()
        val calls = mutableListOf<Boolean>()
        compose.runOnIdle {
            tab.permissions.allowAsking()
            tab.permissions.onMediaPermissionRequest(tab.session, "http://localhost:8715/", arrayOf(object : GeckoSession.PermissionDelegate.MediaSource() {}), null,
                object : GeckoSession.PermissionDelegate.MediaCallback {
                    override fun grant(video: GeckoSession.PermissionDelegate.MediaSource?, audio: GeckoSession.PermissionDelegate.MediaSource?) { calls += true }
                    override fun reject() { calls += false }
                })
            assertNotNull(tab.permissions.request)
            tab.reload()
            assertEquals("Navigation must reject before returning", listOf(false), calls)
            assertNull(tab.permissions.request)
            tab.permissions.answer(true)
            assertEquals(listOf(false), calls)
        }
    }

    @Test fun backgroundRejectsAResponseAndLocationNotificationsRemainDenied() {
        val tab = load()
        val calls = mutableListOf<Boolean>()
        compose.runOnIdle {
            tab.permissions.allowAsking()
            tab.permissions.onMediaPermissionRequest(tab.session, "http://localhost:8715/", arrayOf(object : GeckoSession.PermissionDelegate.MediaSource() {}), null,
                object : GeckoSession.PermissionDelegate.MediaCallback {
                    override fun grant(video: GeckoSession.PermissionDelegate.MediaSource?, audio: GeckoSession.PermissionDelegate.MediaSource?) { calls += true }
                    override fun reject() { calls += false }
                })
            val runtime = app.engine().captureRuntime
            runtime.foreground = false
            try { tab.permissions.answer(true) } finally { runtime.foreground = true }
        }
        assertEquals(listOf(false), calls)
        // Location follows the page's Ask setting now; with Ask off it and notifications stay denied.
        compose.runOnIdle { tab.permissions.block() }
        tap(420)
        compose.waitUntil(15_000) { tab.title.endsWith(": location-denied-1") }
    }

    private fun find(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { find(view.getChildAt(it)) }
        else -> null
    }

    @Test fun simulatedAndroidDialogCannotRetainTheEngineCallbackAfterInvalidation() {
        val tab = load()
        val context = object : android.content.ContextWrapper(InstrumentationRegistry.getInstrumentation().targetContext) {
            override fun checkPermission(permission: String, pid: Int, uid: Int): Int =
                if (permission == Manifest.permission.RECORD_AUDIO) android.content.pm.PackageManager.PERMISSION_DENIED
                else super.checkPermission(permission, pid, uid)
        }
        val calls = mutableListOf<Boolean>()
        compose.runOnIdle {
            val runtime = com.voidhorizon.browser.permissions.CaptureRuntime(context)
            runtime.foreground = true
            var launched = false
            runtime.launch = { launched = true } // Only a synthetic launcher; no system input.
            val permissions = com.voidhorizon.browser.permissions.CapturePermissions(runtime)
            permissions.isCurrent = { true }
            permissions.sessionIsCurrent = { it === tab.session }
            permissions.navigate("http://localhost:8715/")
            permissions.allowAsking()
            // A synthetic checker makes the test independent of the owner's app authorization.
            permissions.onAndroidPermissionsRequest(tab.session, arrayOf(Manifest.permission.RECORD_AUDIO), object : GeckoSession.PermissionDelegate.Callback {
                override fun grant() { calls += true }
                override fun reject() { calls += false }
            })
            permissions.answer(true)
            assertTrue(launched)
            permissions.invalidate()
            assertEquals(listOf(false), calls)
            runtime.finish(true)
            assertEquals(listOf(false), calls)
        }
    }

    private fun tap(yDp: Int) {
        val view = compose.runOnIdle { find(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val ready = bitmap.getPixel(bitmap.width / 8, (60 * view.resources.displayMetrics.density).toInt()) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle(); ready
            }
        }
        val xy = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(xy) }
        val x = xy[0] + view.width / 2f
        val y = xy[1] + yDp * view.resources.displayMetrics.density
        val down = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }
}
