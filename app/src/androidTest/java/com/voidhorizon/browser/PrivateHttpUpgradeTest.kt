package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import org.junit.Rule
import org.junit.runner.RunWith

/** BUG-052: an http:// address of an HTTPS-capable site upgrades in private tabs as in normal tabs.
 *  Needs the real https://example.com/ (IANA): -Pandroid.testInstrumentationRunnerArguments.vhRealSites=true.
 *  Private tabs only; nothing persists. The fixture-only private transport audit stays in HttpExceptionTest.
 */
@RunWith(AndroidJUnit4::class)
class PrivateHttpUpgradeTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } } }

    private fun open(privateMode: Boolean, address: String): BrowserTab {
        org.junit.Assume.assumeTrue("real-site check requires explicit instrumentation opt-in",
            InstrumentationRegistry.getArguments().getString("vhRealSites") == "true")
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it } }
        compose.runOnIdle { app.tabs().select(tab); tab.submit(address) }
        compose.waitUntil(30_000) { tab.notice != null || (!tab.loading && tab.url.startsWith("https://")) }
        return tab
    }

    @Test fun httpAddressUpgradesInNormalAndPrivateTabs() {
        for (privateMode in listOf(false, true)) {
            val tab = open(privateMode, "http://example.com/")
            assertNull("private=$privateMode notice", tab.notice)
            assertEquals("private=$privateMode", "https://example.com/", tab.url)
            assertFalse(tab.httpConnection)
        }
    }
}
