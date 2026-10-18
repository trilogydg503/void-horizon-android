package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import java.net.InetSocketAddress
import java.net.Socket

/** BUG-055: the session's initial blank callback must not erase an address held at startup. */
@RunWith(AndroidJUnit4::class)
class QueuedAddressTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()

    @Test fun initialBlankPreservesQueuedAddress() {
        val app = compose.activity.application as VoidHorizonApp
        var tab: BrowserTab? = null
        val target = "http://localhost:8711/cold.html?run=permissionstartupaddress"
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        try {
            compose.runOnIdle {
                app.engine().checkStoredPermissionsForTesting({ GeckoResult.fromException(IllegalStateException("fixture")) })
                tab = app.tabs().newTab()
                tab!!.submit(target)
                // Deterministically deliver the real NavigationDelegate callback involved in the race.
                tab!!.session.navigationDelegate!!.onLocationChange(tab!!.session, "about:blank", mutableListOf(), false)
                assertEquals("Visible address survives initial blank", target, tab!!.url)
                assertEquals(target, tab!!.pendingUrl)
                assertFalse(app.engine().navigationAllowed)
            }
            compose.waitUntil(10_000) { app.engine().storedPermissionsFailed }
            Socket().use { socket ->
                socket.connect(InetSocketAddress("127.0.0.1", 8712), 5_000)
                socket.soTimeout = 5_000
                socket.getOutputStream().write(("GET /ok/permission-startup/checkpoint?run=permissionstartupaddress HTTP/1.1\r\n" +
                    "Host: localhost\r\nConnection: close\r\n\r\n").toByteArray(Charsets.US_ASCII))
                assertTrue(socket.getInputStream().bufferedReader().readLine().contains("200"))
            }
            compose.runOnIdle { app.engine().retryStoredPermissions() }
            compose.waitUntil(30_000) { app.engine().navigationAllowed && tab!!.protection.state?.url == target && !tab!!.loading }
            compose.runOnIdle { assertEquals(target, tab!!.url) }
        } finally {
            compose.runOnIdle { app.engine().retryStoredPermissions() }
            compose.waitUntil(10_000) { app.engine().storedPermissionsCleared }
            compose.runOnIdle { tab?.let { app.tabs().close(it) } }
        }
    }
}
