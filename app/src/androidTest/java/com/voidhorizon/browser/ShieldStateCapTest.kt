package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * BUG-082: Shield reports a page state for every top-level load, but ShieldController only
 * forgot a tab's state when that tab's page had bound (content script BIND). Tabs whose only
 * load failed or became a download never bind, so after 128 of them in one process every new
 * page lost its Shield status, site line and "Turn off for this site". Port 8719 is never
 * listened on, so each load fails without a document.
 */
@RunWith(AndroidJUnit4::class)
class ShieldStateCapTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private var probe: BrowserTab? = null

    @After
    fun cleanup() {
        compose.runOnIdle {
            probe?.let { app.tabs().close(it) }
            app.tabs().clearRecentlyClosed() // the refused addresses are process-local undo entries
        }
    }

    @Test
    fun bug082ManyTabsThatNeverShowedAPageDoNotStopShieldStatus() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        repeat(140) { i ->
            val tab = compose.runOnIdle { app.tabs().newTab()!! }
            compose.runOnIdle { tab.submit("http://localhost:8719/bug082-$i") }
            compose.waitUntil(20_000) { tab.notice is TabNotice.LoadFailed }
            compose.runOnIdle { app.tabs().close(tab) }
        }
        val tab = compose.runOnIdle { app.tabs().newTab()!!.also { probe = it } }
        val url = "http://localhost:8711/cold.html?run=bug082"
        compose.runOnIdle { tab.submit(url) }
        compose.waitUntil(20_000) { tab.url == url && !tab.loading }
        compose.waitUntil(15_000) { tab.protection.state?.url == url }
        assertEquals(url, tab.protection.state!!.url)
    }
}
