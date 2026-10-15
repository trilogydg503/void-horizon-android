package com.voidhorizon.browser

import android.content.ComponentName
import android.content.Intent
import android.net.Uri
import android.os.SystemClock
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.IncomingLinks
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

/**
 * Links and shared text from other apps, delivered as real intents to the running singleTask
 * activity. Server-side evidence: tools/fixtures/verify_incoming_links.py (runs incoming*).
 */
@RunWith(AndroidJUnit4::class)
class IncomingLinksTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { (owned + app.tabs().tabs.filter { it.url.contains("run=incoming") }).toSet().forEach { app.tabs().close(it) } } }

    private fun ready() = compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }

    /**
     * Delivers to the running activity's onNewIntent with an explicit component, so intents that
     * bypass the manifest filters are covered too. (startActivity from the test would start a second
     * instance: the rule's activity lives in the test package's task.) System routing is checked on
     * the phone with `adb shell am start`, warm and cold.
     */
    private fun deliver(intent: Intent) {
        intent.component = ComponentName(context, MainActivity::class.java)
        InstrumentationRegistry.getInstrumentation().runOnMainSync {
            InstrumentationRegistry.getInstrumentation().callActivityOnNewIntent(compose.activity, intent)
        }
    }

    private fun view(data: String) = Intent(Intent.ACTION_VIEW, Uri.parse(data))
    private fun send(text: CharSequence?, type: String = "text/plain") =
        Intent(Intent.ACTION_SEND).setType(type).also { if (text != null) it.putExtra(Intent.EXTRA_TEXT, text) }

    private fun nextTab(before: Int): BrowserTab {
        compose.waitUntil(15_000) { compose.runOnIdle { app.tabs().tabs.size == before + 1 } }
        return compose.runOnIdle { app.tabs().selected.also { owned += it } }
    }

    @Test fun viewLinkOpensANewNormalTabWhileAPrivateTabIsSelected() {
        ready()
        val private = compose.runOnIdle { app.tabs().newTab(privateMode = true)!!.also { owned += it } }
        val before = compose.runOnIdle { app.tabs().tabs.size }
        deliver(view("http://localhost:8711/cold.html?run=incomingview"))
        val tab = nextTab(before)
        assertNotSame(private, tab)
        assertFalse("Incoming links never open in private mode", tab.isPrivate)
        compose.waitUntil(20_000) { tab.url.contains("run=incomingview") && tab.title.isNotEmpty() && !tab.loading }
        assertTrue(compose.runOnIdle { private in app.tabs().tabs && private.open })
    }

    @Test fun sharedTextSendsNothingUntilTheUserTapsOpen() {
        ready()
        var before = compose.runOnIdle { app.tabs().tabs.size }
        deliver(send("Not opened: http://localhost:8711/cold.html?run=incomingsharedwait."))
        val waiting = nextTab(before)
        assertEquals(TabNotice.Shared("http://localhost:8711/cold.html?run=incomingsharedwait", true), waiting.notice)
        assertFalse(waiting.started)

        before = compose.runOnIdle { app.tabs().tabs.size }
        deliver(send("a quick note"))
        val text = nextTab(before)
        assertEquals(TabNotice.Shared("a quick note", false), text.notice)
        SystemClock.sleep(2_000)
        assertFalse("Shared text never loads or searches by itself", waiting.started || text.started)

        before = compose.runOnIdle { app.tabs().tabs.size }
        deliver(send("See http://localhost:8711/cold.html?run=incomingsharedopen"))
        val opened = nextTab(before)
        compose.onNodeWithTag("notice_open_shared").performClick()
        compose.waitUntil(20_000) { opened.url.contains("run=incomingsharedopen") && opened.title.isNotEmpty() && !opened.loading }
        assertNull(opened.notice)
        assertFalse(waiting.started)
    }

    @Test fun hostileIntentsOpenNothing() {
        ready()
        val before = compose.runOnIdle { app.tabs().tabs.size }
        for (data in listOf("javascript:alert(1)", "file:///sdcard/Download/x.html", "content://settings/system",
            "intent://x#Intent;component=com.android.settings/.Settings;end", "data:text/html,<b>x</b>", "about:config")) {
            deliver(view(data))
        }
        deliver(Intent(Intent.ACTION_VIEW))
        deliver(send("https://example.com/", type = "text/html"))
        deliver(send("x".repeat(IncomingLinks.MAX_SHARED + 1)))
        deliver(send(null))
        deliver(Intent(Intent.ACTION_SEND_MULTIPLE).setType("text/plain").putExtra(Intent.EXTRA_TEXT, "https://example.com/"))
        // Intents are delivered in order: once this marker tab exists, every intent above was handled.
        deliver(view("http://incomingmarker.onion/"))
        val marker = nextTab(before)
        assertEquals(TabNotice.SeparateNetwork(AddressResult.Network.TOR), marker.notice)
        assertFalse("A .onion link is never loaded or searched", marker.started)
        // Relaunch from Recents repeats the launch intent; it must not open the link again.
        val recents = view("https://example.com/").addFlags(Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY)
        assertNull(IncomingLinks.from(recents))
        assertNull(IncomingLinks.from(Intent(Intent.ACTION_MAIN)))
    }

    @Test fun manifestFiltersResolveOnlyWebLinksAndPlainText() {
        val pm = context.packageManager
        fun resolves(intent: Intent) = pm.queryIntentActivities(intent.setPackage(context.packageName), 0).isNotEmpty()
        fun browsable(data: String) = view(data).addCategory(Intent.CATEGORY_BROWSABLE)
        assertTrue(resolves(browsable("https://example.com/")))
        assertTrue(resolves(browsable("http://example.com/")))
        for (data in listOf("file:///sdcard/x.html", "content://x/y", "javascript:alert(1)", "intent://x", "ftp://example.com/")) {
            assertFalse(data, resolves(browsable(data)))
        }
        assertTrue(resolves(send("x")))
        assertFalse(resolves(send("x", type = "image/png")))
        assertFalse(resolves(Intent(Intent.ACTION_SEND_MULTIPLE).setType("text/plain")))
    }

    @Test fun tabLimitShowsANoticeInsteadOfOpening() {
        ready()
        compose.runOnIdle {
            val tabs = app.tabs()
            while (tabs.canOpen) owned += tabs.newTab()!!
            val selected = tabs.selected
            assertNull(tabs.openIncoming(IncomingLinks.view("http://localhost:8711/cold.html?run=incominglimit")!!))
            assertEquals(TabManager.MAX_TABS, tabs.tabs.size)
            assertSame(selected, tabs.selected)
            assertEquals(TabNotice.TabLimit, selected.notice)
        }
    }
}
