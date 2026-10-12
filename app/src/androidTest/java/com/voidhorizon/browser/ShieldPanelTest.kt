package com.voidhorizon.browser

import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.shield.PageProtection
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSessionSettings

@RunWith(AndroidJUnit4::class)
class ShieldPanelTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp

    private fun load(run: String, host: String = "localhost"): PageProtection {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("http://$host:8713/panel.html?run=$run") }
        try {
            compose.waitUntil(30_000) {
                val state = app.tab().protection.state
                state?.url?.contains("run=$run") == true && !app.tab().loading
            }
        } catch (timeout: AssertionError) {
            val state = app.tab().protection.state
            throw AssertionError("Fixture load: state=${state != null}, targetMatches=${state?.url?.contains("run=$run")}, count=${state?.blocked}, loading=${app.tab().loading}", timeout)
        }
        return app.tab().protection.state!!
    }

    private fun mode(off: Boolean) {
        val state = app.tab().protection.state!!
        compose.runOnIdle { app.engine().protection.setMode(state, off) }
        compose.waitUntil(10_000) {
            !app.engine().protection.changing && app.tab().protection.state?.off == off
        }
        assertNull(app.engine().protection.error)
    }

    @Test
    fun offSiteIsReversibleScopedAndDoesNotReload() {
        val originalOff = load("panelon1").off
        mode(false) // preserve no unrelated sites; fixture localhost is restored in finally.
        load("panelon2")
        compose.waitUntil(10_000) { (app.tab().protection.state?.blocked ?: 0) >= 3 }
        val before = app.tab().protection.state!!
        try {
            compose.onNodeWithTag("shield_panel_open").performClick()
            compose.onNodeWithTag("shield_page_count").assertTextContains("${app.tab().protection.state!!.blocked}", substring = true)
            compose.onNodeWithTag("shield_site_toggle").performScrollTo().performClick()
            compose.waitUntil(10_000) { app.tab().protection.state?.off == true && !app.engine().protection.changing }
            compose.waitForIdle()
            assertEquals(before.generation, app.tab().protection.state!!.generation)
            assertTrue(compose.activity.getSharedPreferences("shield-sites-v1", android.content.Context.MODE_PRIVATE)
                .getStringSet("off", emptySet())!!.contains("localhost"))
            compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
            val off = load("paneloff")
            assertTrue(off.off)
            assertEquals(0, off.blocked)
            // IP address is a genuine different site, rather than just another port.
            val unrelated = load("panelother", "127.0.0.1")
            assertFalse(unrelated.off)
            compose.waitUntil(10_000) { (app.tab().protection.state?.blocked ?: 0) >= 3 }
            load("panelreturn")
            assertTrue(app.tab().protection.state!!.off)
            mode(false)
            load("panelbackon")
            compose.waitUntil(10_000) { (app.tab().protection.state?.blocked ?: 0) >= 3 }
            val generation = app.tab().protection.state!!.generation
            compose.onNodeWithTag("shield_panel_open").performClick()
            compose.onNodeWithTag("shield_reload").performScrollTo().performClick()
            compose.waitUntil(20_000) {
                app.tab().protection.state?.generation != generation &&
                    (app.tab().protection.state?.blocked ?: 0) >= 3 && !app.tab().loading
            }
        } finally {
            if (app.tab().protection.state?.site != "localhost") load("panelcleanup")
            mode(originalOff)
        }
    }

    @Test
    fun normalOffChoiceDoesNotExemptPrivateSession() {
        val originalOff = load("panelnormal").off
        mode(true)
        var privateSession: GeckoSession? = null
        var privateView: org.mozilla.geckoview.GeckoView? = null
        try {
            lateinit var page: com.voidhorizon.browser.shield.ShieldPage
            compose.runOnIdle {
                privateSession = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(true).build()).also {
                    it.navigationDelegate = object : GeckoSession.NavigationDelegate {}
                    it.progressDelegate = object : GeckoSession.ProgressDelegate {}
                    it.contentDelegate = object : GeckoSession.ContentDelegate {}
                    page = app.engine().protection.bind(it)
                    it.open(app.engine().runtime)
                    privateView = org.mozilla.geckoview.GeckoView(compose.activity).apply { setSession(it) }
                    it.loadUri("http://localhost:8713/panel.html?run=panelprivate")
                }
            }
            try {
                compose.waitUntil(30_000) { (page.state?.blocked ?: 0) >= 3 }
            } catch (timeout: AssertionError) {
                throw AssertionError("Private snapshot present=${page.state != null}, count=${page.state?.blocked}", timeout)
            }
            assertTrue(page.state!!.private)
            assertFalse(page.state!!.off)
            assertTrue(app.tab().protection.state!!.off)
        } finally {
            compose.runOnIdle {
                privateView?.releaseSession()
                privateSession?.let { app.engine().protection.unbind(it); it.close() }
            }
            mode(originalOff)
        }
    }

    @Test
    fun bug008RecoveryReplacesTheProtectionHandle() {
        load("panelrecover")
        val oldSession = app.tab().session
        val oldPage = app.tab().protection
        // Exercise the exact replacement routine used by the explicit Reload-after-crash action.
        compose.runOnIdle {
            com.voidhorizon.browser.browser.BrowserTab::class.java.getDeclaredMethod("recoverFromCrash").apply {
                isAccessible = true
            }.invoke(app.tab())
        }
        assertNotSame(oldSession, app.tab().session)
        assertNotSame(oldPage, app.tab().protection)
        compose.waitUntil(30_000) { (app.tab().protection.state?.blocked ?: 0) >= 3 && !app.tab().loading }
        compose.runOnIdle { oldSession.close() }
    }

    @Test
    fun bug009OrdinaryDomainUsesTheRegistrableSiteOnDevice() {
        load("panelpsl") // Establish the real session/tab binding before observing a network navigation.
        try {
            // IANA's reserved example.com namespace; no private URL or browsing data.
            compose.runOnIdle { app.tab().submit("https://a.example.com/") }
            compose.waitUntil(10_000) { app.tab().protection.state?.url == "https://a.example.com/" }
            assertEquals("example.com", app.tab().protection.state!!.site)
        } finally {
            compose.runOnIdle { app.tab().stop() }
            load("panelpslcleanup")
        }
    }

    @Test
    fun bug012SpaLocationKeepsSiteControlsAndDocumentCount() {
        val initial = load("panelspa&spa=1")
        compose.waitUntil(10_000) {
            app.tab().url.contains("/panel-next.html") && app.tab().protection.state?.url == app.tab().url
        }
        assertEquals(initial.generation, app.tab().protection.state!!.generation)
        assertTrue(app.tab().protection.state!!.blocked >= 3)
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("shield_site_mode").assertExists()
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
    }
}
