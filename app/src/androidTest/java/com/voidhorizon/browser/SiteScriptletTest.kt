package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSessionSettings
import org.mozilla.geckoview.GeckoView
import java.util.concurrent.atomic.AtomicReference

/**
 * List scriptlets on every site (desktop BUG-143 parity). The debug engine's rule
 * `127.0.0.1##+js(set, vhSiteScriptlet, true)` is not one of the static scriptlet hosts, so only the
 * registration made at the page's own request can set the value before the page's first script
 * (tools/fixtures/site_scriptlet_fixtures.py). Off for this site stops it; private tabs keep it.
 * Needs ports 8711/8712. The site's original Off choice is restored.
 */
@RunWith(AndroidJUnit4::class)
class SiteScriptletTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    private fun load(run: String): String {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("http://127.0.0.1:8712/site-scriptlet.html?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) {
            app.tab().title.startsWith("site-scriptlet $run ") && app.tab().protection.state?.url?.contains("run=$run") == true
        }
        return app.tab().title.removePrefix("site-scriptlet $run ")
    }

    private fun procedural(run: String): String {
        compose.runOnIdle { app.tab().submit("http://127.0.0.1:8712/procedural.html?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) {
            app.tab().title.startsWith("procedural $run ") && app.tab().protection.state?.url?.contains("run=$run") == true
        }
        return app.tab().title.removePrefix("procedural $run ")
    }

    /** A procedural (`:has-text`) rule hides only the matching card; Off for this site shows it again. */
    @Test
    fun proceduralRuleHidesOnlyTheMatchingElement() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val first = procedural("procfirst")
        val originalOff = app.tab().protection.state!!.off
        try {
            if (originalOff) mode(false) else assertEquals("hidden", first)
            assertEquals("hidden", procedural("procon"))
            mode(true)
            assertEquals("shown", procedural("procoff"))
            mode(false)
            assertEquals("hidden", procedural("procback"))
        } finally {
            if (app.tab().protection.state?.site == "127.0.0.1" && app.tab().protection.state?.off != originalOff) mode(originalOff)
        }
    }

    private fun mode(off: Boolean) {
        val state = app.tab().protection.state!!
        compose.runOnIdle { app.engine().protection.setMode(state, off) }
        compose.waitUntil(timeoutMillis = 10_000) {
            !app.engine().protection.changing && app.tab().protection.state?.off == off
        }
        assertNull(app.engine().protection.error)
    }

    @Test
    fun listScriptletRunsOnFirstVisitFollowsOffAndPrivateKeepsIt() {
        // The first page of this app process: nothing was registered for 127.0.0.1 before its request.
        val first = load("sitefirst")
        val originalOff = app.tab().protection.state!!.off
        var privateSession: GeckoSession? = null
        var privateView: GeckoView? = null
        try {
            if (originalOff) {
                assertEquals("missing", first)
                mode(false)
                assertEquals("ran", load("sitefirston"))
            } else {
                assertEquals("ran", first)
            }
            mode(true)
            assertEquals("missing", load("siteoff"))
            mode(false)
            assertEquals("ran", load("siteon"))

            val privateTitle = AtomicReference("")
            compose.runOnIdle {
                privateSession = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(true).build()).also {
                    it.navigationDelegate = object : GeckoSession.NavigationDelegate {}
                    it.progressDelegate = object : GeckoSession.ProgressDelegate {}
                    it.contentDelegate = object : GeckoSession.ContentDelegate {
                        override fun onTitleChange(session: GeckoSession, title: String?) {
                            privateTitle.set(title.orEmpty())
                        }
                    }
                    app.engine().protection.bind(it)
                    it.open(app.engine().runtime)
                    privateView = GeckoView(compose.activity).apply { setSession(it) }
                    it.loadUri("http://127.0.0.1:8712/site-scriptlet.html?run=siteprivate")
                }
            }
            compose.waitUntil(timeoutMillis = 20_000) { privateTitle.get().startsWith("site-scriptlet siteprivate ") }
            assertEquals("ran", privateTitle.get().removePrefix("site-scriptlet siteprivate "))
        } finally {
            compose.runOnIdle {
                privateView?.releaseSession()
                privateSession?.let { app.engine().protection.unbind(it); it.close() }
            }
            if (app.tab().protection.state?.site == "127.0.0.1" && app.tab().protection.state?.off != originalOff) mode(originalOff)
        }
    }
}
