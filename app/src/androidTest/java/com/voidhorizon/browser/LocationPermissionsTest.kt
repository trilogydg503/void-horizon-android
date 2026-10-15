package com.voidhorizon.browser

import android.Manifest
import android.content.ContextWrapper
import android.content.pm.PackageManager
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.permissions.CapturePermissions
import com.voidhorizon.browser.permissions.CaptureRuntime
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSession.PermissionDelegate
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission
import org.mozilla.geckoview.GeckoView

/** Location consent and stored site-permission records. No Android dialog is approved by automation. */
@RunWith(AndroidJUnit4::class)
class LocationPermissionsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } } }

    private fun load(privateMode: Boolean = false, kind: String = "both"): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        val run = "location${SystemClock.uptimeMillis()}"
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8715/?run=$run&kind=$kind") } }
        compose.waitUntil(20_000) { tab.title == "capture $run: ready" && !tab.loading }
        return tab
    }

    /** Stored records of the site-permission types the app answers itself. */
    private fun records(uri: String, privateMode: Boolean): List<ContentPermission> {
        val result = compose.runOnIdle { app.engine().runtime.storageController.getPermissions(uri, privateMode) }
        return result.poll(5_000).orEmpty().filter { it.permission in APP_ANSWERED }
    }

    private fun stored(uri: String, privateMode: Boolean) = records(uri, privateMode).map { it.permission }

    private fun until(timeout: Long, condition: () -> Boolean): Boolean {
        val deadline = SystemClock.elapsedRealtime() + timeout
        while (!condition()) {
            if (SystemClock.elapsedRealtime() > deadline) return false
            SystemClock.sleep(100)
        }
        return true
    }

    /** A synthetic engine request; the real path is covered by the fixture-page tests. */
    private fun request(uri: String, requester: String, type: String = "geolocation", privateMode: Boolean = false): ContentPermission =
        ContentPermission.fromJson(JSONObject().put("uri", uri).put("thirdPartyOrigin", requester).put("perm", type).put("privateMode", privateMode))!!

    private fun callback(calls: MutableList<Boolean>) = object : PermissionDelegate.Callback {
        override fun grant() { calls += true }
        override fun reject() { calls += false }
    }

    @Test fun bug036DeniedRequestsLeaveNoStoredSitePermission() {
        for (privateMode in listOf(false, true)) {
            // Normal: location + notification button. Private: the top button, because the private
            // notice moves the page down and the lower button can fall outside the app's window.
            val tab = load(privateMode, kind = if (privateMode) "location" else "both")
            tap(if (privateMode) 60 else 420)
            compose.waitUntil(15_000) { tab.title.endsWith(": location-denied-1") }
            // Gecko writes its record after the delegate answers (EXPIRE_NEVER in normal mode).
            var left = stored("http://localhost:8715/", privateMode)
            until(5_000) { left = stored("http://localhost:8715/", privateMode); left.isEmpty() }
            assertEquals("Stored site-permission records, private=$privateMode", emptyList<Int>(), left)
        }
    }

    @Test fun realPageAsksOnlyAfterAskForThisPageAndDenialLeavesNoRecord() {
        for (privateMode in listOf(false, true)) {
            val tab = load(privateMode, kind = "location")
            tap(60)
            compose.waitUntil(15_000) { tab.title.endsWith(": location-denied-1") }
            assertNull("Blocked pages must not prompt", tab.permissions.request)
            // A stored denial would answer the next request inside Gecko without asking the app.
            assertTrue(until(5_000) { stored("http://localhost:8715/", privateMode).isEmpty() })
            compose.runOnIdle { tab.permissions.allowAsking() }
            tap(60)
            // The real engine request (exact origin, private attribute suffix) reaches the app's prompt.
            compose.waitUntil(15_000) { tab.permissions.request?.location == true }
            assertEquals("http://localhost:8715", tab.permissions.request!!.origin)
            compose.runOnIdle { tab.permissions.answer(false) }
            assertNull(tab.permissions.request)
            assertFalse(tab.permissions.active)
            var left = stored("http://localhost:8715/", privateMode)
            until(5_000) { left = stored("http://localhost:8715/", privateMode); left.isEmpty() }
            assertEquals(emptyList<Int>(), left)
        }
    }

    @Test fun framesOtherOriginsOtherTypesBackgroundAndClosedTabsAreDeniedWithoutPrompt() {
        val tab = load(kind = "location")
        compose.runOnIdle { tab.permissions.allowAsking() }
        val results = mutableListOf<GeckoResult<Int>?>()
        compose.runOnIdle {
            val p = tab.permissions
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://127.0.0.1:8715"))
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://localhost:8716"))
            results += p.onContentPermissionRequest(tab.session, request("http://127.0.0.1:8715/", "http://127.0.0.1:8715"))
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", ""))
            for (type in listOf("desktop-notification", "persistent-storage", "xr", "local-network", "loopback-network")) {
                results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://localhost:8715", type))
            }
            assertNull(p.request)
            app.tabs().newTab()!!.also { owned += it }
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://localhost:8715"))
            app.tabs().select(tab)
            tab.close()
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://localhost:8715"))
            assertNull(p.request)
        }
        assertEquals(List(results.size) { ContentPermission.VALUE_DENY }, results.map { it!!.poll(2_000) })
    }

    @Test fun androidStepNeedsThisDocumentsSiteConsentOnceAndApproximateIsEnough() {
        val tab = load(kind = "location")
        var fine = PackageManager.PERMISSION_DENIED
        var coarse = PackageManager.PERMISSION_GRANTED // The owner chose "Approximate".
        val context = object : ContextWrapper(InstrumentationRegistry.getInstrumentation().targetContext) {
            override fun checkPermission(permission: String, pid: Int, uid: Int): Int = when (permission) {
                Manifest.permission.ACCESS_FINE_LOCATION -> fine
                Manifest.permission.ACCESS_COARSE_LOCATION -> coarse
                else -> super.checkPermission(permission, pid, uid)
            }
        }
        val calls = mutableListOf<Boolean>()
        val results = mutableListOf<GeckoResult<Int>?>()
        var launched = 0
        lateinit var runtime: CaptureRuntime
        compose.runOnIdle {
            runtime = CaptureRuntime(context).apply { foreground = true; launch = { launched++ } } // No system input.
            val p = CapturePermissions(runtime)
            p.isCurrent = { true }
            p.sessionIsCurrent = { it === tab.session }
            p.navigate("http://localhost:8715/?run=x")
            val fineOnly = arrayOf(Manifest.permission.ACCESS_FINE_LOCATION)
            // Without this document's site consent the Android step is refused.
            p.onAndroidPermissionsRequest(tab.session, fineOnly, callback(calls))
            p.allowAsking()
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/?run=x", "http://localhost:8715"))
            assertTrue(p.request!!.location)
            p.answer(true)
            assertEquals("Approximate is already held; no Android dialog", 0, launched)
            assertTrue(p.active)
            p.onAndroidPermissionsRequest(tab.session, fineOnly, callback(calls)) // Gecko's step after ALLOW.
            p.onAndroidPermissionsRequest(tab.session, fineOnly, callback(calls)) // Consumed: a second use fails.
            // A grant followed by navigation cannot be used by the next document.
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/?run=x", "http://localhost:8715"))
            p.answer(true)
            p.navigate("http://localhost:8715/?run=y")
            p.onAndroidPermissionsRequest(tab.session, fineOnly, callback(calls))
            // No Android location at all: the app opens Android's dialog; a refusal denies the page.
            coarse = PackageManager.PERMISSION_DENIED
            p.allowAsking()
            results += p.onContentPermissionRequest(tab.session, request("http://localhost:8715/?run=y", "http://localhost:8715"))
            p.answer(true)
            assertEquals(1, launched)
            runtime.finish(false)
        }
        assertEquals(listOf(false, true, false, false), calls)
        assertEquals(listOf(ContentPermission.VALUE_ALLOW, ContentPermission.VALUE_ALLOW, ContentPermission.VALUE_DENY), results.map { it!!.poll(2_000) })
    }

    @Test fun queuedReloadRejectsPendingLocationConsentBeforeAnyEngineCallback() {
        val tab = load(kind = "location")
        lateinit var result: GeckoResult<Int>
        compose.runOnIdle {
            tab.permissions.allowAsking()
            result = tab.permissions.onContentPermissionRequest(tab.session, request("http://localhost:8715/", "http://localhost:8715"))!!
            assertNotNull(tab.permissions.request)
            tab.reload()
            assertNull("Navigation must reject before returning", tab.permissions.request)
            tab.permissions.answer(true)
            assertFalse(tab.permissions.active)
        }
        assertEquals(ContentPermission.VALUE_DENY, result.poll(2_000))
    }

    @Test fun storedAllowIsRemovedByTheStartupCheckAndOnPageCommit() {
        val tab = load(kind = "location")
        val uri = "http://localhost:8715/"
        // Plant the dangerous state: a delegate without the app's cleanup lets Gecko keep a real record.
        compose.runOnIdle {
            tab.session.permissionDelegate = object : PermissionDelegate {
                override fun onContentPermissionRequest(session: GeckoSession, perm: ContentPermission): GeckoResult<Int> =
                    GeckoResult.fromValue(ContentPermission.VALUE_DENY)
            }
        }
        try {
            tap(60)
            compose.waitUntil(15_000) { tab.title.endsWith(": location-denied-1") }
            var record: ContentPermission? = null
            assertTrue("Gecko stored the planted record", until(5_000) {
                record = records(uri, false).firstOrNull { it.permission == PermissionDelegate.PERMISSION_GEOLOCATION }; record != null
            })
            val storage = compose.runOnIdle { app.engine().runtime.storageController }
            fun plantAllow() {
                compose.runOnIdle { storage.setPermission(record!!, ContentPermission.VALUE_ALLOW) }
                assertTrue("Planted ALLOW", until(5_000) { records(uri, false).any { it.value == ContentPermission.VALUE_ALLOW } })
            }
            plantAllow()
            var done = false
            compose.runOnIdle { app.engine().storedPermissions.clearAll { done = true } }
            assertTrue(until(6_000) { compose.runOnIdle { done } })
            assertEquals("Startup check", emptyList<Int>(), stored(uri, false))
            assertTrue(compose.runOnIdle { app.engine().storedPermissionsCleared })

            plantAllow()
            compose.runOnIdle { tab.session.permissionDelegate = tab.permissions; tab.reload() }
            var left = stored(uri, false)
            until(10_000) { left = stored(uri, false); left.isEmpty() }
            assertEquals("Page commit", emptyList<Int>(), left)
        } finally {
            compose.runOnIdle { if (tab.open) tab.session.permissionDelegate = tab.permissions }
        }
    }

    private fun find(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { find(view.getChildAt(it)) }
        else -> null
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
        // Page pixels can be captured while another window (e.g. the runner's EmptyActivity) is on top.
        compose.waitUntil(10_000) { compose.runOnIdle { compose.activity.hasWindowFocus() } }
        val xy = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(xy) }
        val x = xy[0] + view.width / 2f
        val y = xy[1] + yDp * view.resources.displayMetrics.density
        val down = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    companion object {
        val APP_ANSWERED = setOf(
            PermissionDelegate.PERMISSION_GEOLOCATION, PermissionDelegate.PERMISSION_DESKTOP_NOTIFICATION,
            PermissionDelegate.PERMISSION_PERSISTENT_STORAGE, PermissionDelegate.PERMISSION_XR,
            PermissionDelegate.PERMISSION_LOCAL_DEVICE_ACCESS, PermissionDelegate.PERMISSION_LOCAL_NETWORK_ACCESS,
        )
    }
}
