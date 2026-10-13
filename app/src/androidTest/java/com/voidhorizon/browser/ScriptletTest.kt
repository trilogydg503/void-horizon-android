package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSessionSettings
import org.mozilla.geckoview.GeckoView
import java.util.concurrent.atomic.AtomicReference

/**
 * BUG-005: uBO scriptlets run as MAIN-world document_start scripts. The fixture
 * (tools/fixtures/shield_fixture_server.py /scriptlet.html) sends YouTube's three
 * enforced CSPs (nonce + strict-dynamic, host allowlist, Trusted Types) and reads
 * its ad fields in the same inline script that defines them, so only a scriptlet
 * that ran before the page's first script can remove them. Needs ports 8711/8712.
 */
@RunWith(AndroidJUnit4::class)
class ScriptletTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp

    private val removed = "set=absent prune=absent video=kept/kept"
    private val untouched = "set=present prune=present video=kept/kept"

    // The fixture title names its run, so a previous page's title is never mistaken for this one.
    private fun loadInTab(run: String): String {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("localhost:8711/scriptlet.html?run=$run") }
        compose.waitUntil(timeoutMillis = 20_000) {
            app.tab().title.startsWith("scriptlet $run: ") && app.tab().protection.state?.url?.contains("run=$run") == true
        }
        return app.tab().title.removePrefix("scriptlet $run: ")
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
    fun bug005ScriptletsRemoveInlineAdDataUnderYouTubeCsp() {
        assertEquals(removed, loadInTab("scriptleton"))
    }

    @Test
    fun bug005OffForSiteStopsScriptletsAndPrivateKeepsThem() {
        val originalOff = run { loadInTab("scriptletprep"); app.tab().protection.state!!.off }
        var privateSession: GeckoSession? = null
        var privateView: GeckoView? = null
        try {
            mode(true)
            assertEquals(untouched, loadInTab("scriptletoff"))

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
                    it.loadUri("http://localhost:8711/scriptlet.html?run=scriptletprivate")
                }
            }
            compose.waitUntil(timeoutMillis = 20_000) { privateTitle.get().startsWith("scriptlet scriptletprivate: ") }
            assertEquals(removed, privateTitle.get().removePrefix("scriptlet scriptletprivate: "))

            mode(false)
            assertEquals(removed, loadInTab("scriptletbackon"))
            assertTrue(!app.tab().protection.state!!.off)
        } finally {
            compose.runOnIdle {
                privateView?.releaseSession()
                privateSession?.let { app.engine().protection.unbind(it); it.close() }
            }
            if (app.tab().protection.state?.site == "localhost") mode(originalOff)
        }
    }
}
