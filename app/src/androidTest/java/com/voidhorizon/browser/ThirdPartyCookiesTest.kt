package com.voidhorizon.browser

import androidx.compose.ui.test.assertIsOff
import androidx.compose.ui.test.assertIsOn
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.CookiePolicy
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Slice 9: third-party cookies. The fixture server is the evidence (verify_third_party_cookies.py):
 * a localhost page embeds a 127.0.0.1 frame (another site) that sets a synthetic cookie, and
 * the server logs whether each later frame request carried it. Cookie names are unique per
 * run; every cookie this test stores is cleared again (private ones by closing the tab).
 */
@RunWith(AndroidJUnit4::class)
class ThirdPartyCookiesTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private lateinit var policy: CookiePolicy
    private var saved = false
    private val name = "t${System.currentTimeMillis()}"

    @Before fun setUp() {
        policy = app.engine().cookies
        saved = policy.blockThirdParty
        compose.runOnIdle { policy.block(false) }
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tabs().newTab()?.let { owned += it } }
    }

    @After fun tearDown() {
        compose.runOnIdle {
            policy.block(saved)
            owned.forEach { app.tabs().close(it) }
        }
    }

    private fun embedded(run: String, cookie: String, set: String = "") {
        val extra = if (set.isEmpty()) "" else "&set=$set"
        load("http://localhost:8711/cookies/top.html?run=$run&name=$cookie$extra", "cookie top $run")
    }

    private fun direct(run: String, cookie: String, set: String = "") {
        val extra = if (set.isEmpty()) "" else "&set=$set"
        load("http://127.0.0.1:8712/ok/cookie3p.html?run=$run&name=$cookie$extra", "cookie frame $run")
    }

    private fun load(address: String, title: String) {
        compose.runOnIdle { app.tab().submit(address) }
        compose.waitUntil(30_000) { !app.tab().loading && app.tab().title == title }
    }

    private fun switch() {
        compose.onNodeWithTag("shield_panel_open").performClick()
        compose.onNodeWithTag("cookies_block_third_party").performScrollTo().performClick()
        compose.waitForIdle()
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
        compose.waitForIdle()
    }

    private fun privateTab() {
        compose.runOnIdle { app.tabs().newTab(privateMode = true)?.let { owned += it } }
        assertTrue(app.tab().isPrivate)
    }

    private fun closePrivate() {
        compose.runOnIdle { owned.removeAt(owned.lastIndex).let { app.tabs().close(it) } }
        assertFalse(app.tab().isPrivate)
    }

    @Test
    fun isolationByDefaultAndTheSwitchBlocksAllThirdPartyCookies() {
        // Off (the default): the embedded cookie returns only under the same top-level site.
        val iso = "${name}i"
        embedded("c3-iso-set", iso, set = "1")
        embedded("c3-iso-again", iso)
        direct("c3-iso-direct", iso)
        embedded("c3-iso-clear", iso, set = "clear")
        embedded("c3-iso-gone", iso)

        // On, through the Shield panel; the choice is saved.
        switch()
        assertTrue(policy.blockThirdParty)
        assertTrue(CookiePolicy(compose.activity).blockThirdParty)
        val blk = "${name}b"
        embedded("c3-blk-set", blk, set = "1")
        embedded("c3-blk-again", blk)
        // First-party cookies still work, and are not sent when the site is embedded.
        direct("c3-blk-fp-set", blk, set = "1")
        direct("c3-blk-fp-again", blk)
        embedded("c3-blk-embed", blk)
        direct("c3-blk-fp-clear", blk, set = "clear")

        // Private tabs follow the same switch.
        privateTab()
        embedded("c3-pblk-set", "${name}p", set = "1")
        embedded("c3-pblk-again", "${name}p")
        closePrivate()

        switch()
        assertFalse(policy.blockThirdParty)
        assertFalse(CookiePolicy(compose.activity).blockThirdParty)
        privateTab()
        embedded("c3-piso-set", "${name}q", set = "1")
        embedded("c3-piso-again", "${name}q")
        closePrivate()
    }

    @Test
    fun theSwitchStatesItsEffect() {
        compose.onNodeWithTag("shield_panel_open").performClick()
        // The switch row merges its texts; the state line is read from the unmerged tree.
        val state = compose.onNodeWithTag("cookies_state", useUnmergedTree = true)
        compose.onNodeWithTag("cookies_block_third_party").performScrollTo().assertIsOff()
        state.assertTextContains("separate cookie jar", substring = true)
        compose.onNodeWithTag("cookies_block_third_party").performClick()
        compose.onNodeWithTag("cookies_block_third_party").assertIsOn()
        state.assertTextContains("no cookies and no site storage", substring = true)
        compose.onNodeWithTag("cookies_block_third_party").performClick()
        compose.onNodeWithTag("cookies_block_third_party").assertIsOff()
        state.assertTextContains("separate cookie jar", substring = true)
        compose.onNodeWithTag("shield_panel_close").performScrollTo().performClick()
    }
}
