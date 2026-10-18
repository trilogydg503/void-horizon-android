package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission
import java.net.InetSocketAddress
import java.net.Socket

/** BUG-054: no real permission is granted. Failed startup gates must hold every queued document. */
@RunWith(AndroidJUnit4::class)
class PermissionStartupTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private var owned: BrowserTab? = null

    @After fun cleanup() {
        compose.runOnIdle { app.engine().retryStoredPermissions() }
        compose.waitUntil(10_000) { app.engine().storedPermissionsCleared }
        compose.runOnIdle { owned?.let { app.tabs().close(it) } }
    }

    private fun blocked(run: String, query: () -> GeckoResult<List<ContentPermission>>, timeout: Long = 5_000L) {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().storedPermissionsCleared }
        compose.runOnIdle {
            owned = app.tabs().newTab()
            app.engine().checkStoredPermissionsForTesting(query, timeout)
            owned!!.submit("http://localhost:8711/cold.html?run=$run")
        }
        compose.waitUntil(10_000) { app.engine().storedPermissionsFailed }
        compose.runOnIdle {
            assertFalse(app.engine().storedPermissionsCleared)
            assertFalse(app.engine().navigationAllowed)
            assertFalse("Queued document has not begun loading", owned!!.loading)
        }
        compose.onNodeWithTag("permissions_startup_status").performScrollTo().assertIsDisplayed()
        compose.onNodeWithText(compose.activity.getString(R.string.waiting_for_permissions)).assertIsDisplayed()
        if (run == "permissionstartuptimeout") {
            val instrumentation = androidx.test.platform.app.InstrumentationRegistry.getInstrumentation()
            instrumentation.uiAutomation.takeScreenshot().let { bitmap ->
                java.io.File(instrumentation.targetContext.cacheDir, "vh-permission-startup.png").outputStream().use {
                    check(bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it))
                }
                bitmap.recycle()
            }
        }
    }

    private fun retry(run: String) {
        // Server timestamp proves the queued page did not arrive before an explicit retry.
        // Raw loopback socket is fixture-only; no Android setting or trust override is used.
        Socket().use { socket ->
            socket.connect(InetSocketAddress("127.0.0.1", 8712), 5_000)
            socket.soTimeout = 5_000
            socket.getOutputStream().write(("GET /ok/permission-startup/checkpoint?run=$run HTTP/1.1\r\n" +
                "Host: localhost\r\nConnection: close\r\n\r\n").toByteArray(Charsets.US_ASCII))
            assertTrue(socket.getInputStream().bufferedReader().readLine().contains("200"))
        }
        compose.onNodeWithTag("permissions_startup_retry").performScrollTo().performClick()
        compose.waitUntil(30_000) {
            app.engine().navigationAllowed && owned!!.protection.state?.url?.contains("run=$run") == true && !owned!!.loading
        }
        compose.runOnIdle { assertFalse(app.engine().storedPermissionsFailed) }
    }

    @Test fun queryErrorHoldsNavigationUntilRetry() {
        blocked("permissionstartuperror", { GeckoResult.fromException(IllegalStateException("fixture")) })
        retry("permissionstartuperror")
    }

    @Test fun timeoutAndLateSuccessCannotReleaseNavigation() {
        lateinit var delayed: GeckoResult<List<ContentPermission>>
        blocked("permissionstartuptimeout", { GeckoResult<List<ContentPermission>>().also { delayed = it } }, 100L)
        compose.runOnIdle { delayed.complete(emptyList()) }
        compose.waitForIdle()
        compose.runOnIdle { assertFalse("Late result must not open the gate", app.engine().navigationAllowed) }
        retry("permissionstartuptimeout")
    }

    @Test fun nullPermissionListIsNotAnEmptySuccessfulList() {
        blocked("permissionstartupnull", { GeckoResult.fromValue(null) })
        retry("permissionstartupnull")
    }

    @Test fun synchronousQueryFailureIsRetryable() {
        blocked("permissionstartupthrow", { throw IllegalStateException("fixture") })
        retry("permissionstartupthrow")
    }
}
