package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.shield.ShieldController
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.WebExtension
import org.mozilla.geckoview.WebExtensionController.EnableSource
import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit

/**
 * BUG-073 / BUG-076: the engine restarting the built-in Shield (disable + enable, as when the
 * app clears an engine-set USER flag) reconnects Shield's controls, and the panel does not keep
 * the old "controls disconnected" notice. Shield is always re-enabled before the test ends.
 */
@RunWith(AndroidJUnit4::class)
class ShieldReconnectTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    @Test
    fun engineRestartOfShieldReconnectsControlsWithoutAStaleError() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active && app.engine().protection.connected }
        // BUG-083: this tab's page states come from the Shield instance that is about to restart.
        // Three loads give it generations above the restarted instance's first one.
        val tab = app.tab()
        repeat(3) { load(tab, "bug083before$it") }
        try {
            val running = shield() // resolved first: await() must not nest on the UI thread
            val disabled = await { app.engine().runtime.webExtensionController.disable(running, EnableSource.USER) }
            assertFalse(disabled.metaData.enabled)
            compose.waitUntil(timeoutMillis = 15_000) { !app.engine().protection.connected }
            assertEquals("Shield controls disconnected. Site status is unavailable.", app.engine().protection.error)

            val enabled = await { app.engine().runtime.webExtensionController.enable(disabled, EnableSource.USER) }
            assertTrue(enabled.metaData.enabled)
            compose.waitUntil(timeoutMillis = 30_000) { app.engine().protection.connected }
            compose.runOnIdle { assertNull("stale notice after reconnect", app.engine().protection.error) }
            // The restarted Shield counts page generations from zero again; the same tab's next
            // page must still get its status (site line, "Turn off for this site").
            compose.waitUntil(timeoutMillis = 30_000) { app.engine().navigationAllowed }
            load(tab, "bug083after")
        } finally {
            val current = shield()
            if (!current.metaData.enabled) await { app.engine().runtime.webExtensionController.enable(current, EnableSource.USER) }
        }
    }

    private fun load(tab: com.voidhorizon.browser.browser.BrowserTab, run: String) {
        val url = "http://localhost:8711/cold.html?run=$run"
        compose.runOnIdle { tab.submit(url) }
        compose.waitUntil(timeoutMillis = 20_000) { tab.url == url && !tab.loading }
        compose.waitUntil(timeoutMillis = 15_000) { tab.protection.state?.url == url }
    }

    private fun shield(): WebExtension =
        await { app.engine().runtime.webExtensionController.list() }.single { it.id == ShieldController.ID }

    private fun <T> await(call: () -> GeckoResult<T>): T {
        val latch = CountDownLatch(1)
        var value: T? = null
        var failure: Throwable? = null
        compose.runOnUiThread {
            call().accept({ value = it; latch.countDown() }, { failure = it; latch.countDown() })
        }
        assertTrue("engine call timed out", latch.await(20, TimeUnit.SECONDS))
        failure?.let { throw AssertionError("engine call failed", it) }
        return value!!
    }
}
