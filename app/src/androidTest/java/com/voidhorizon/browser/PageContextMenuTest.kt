package com.voidhorizon.browser

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.os.Build
import android.os.SystemClock
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.ViewGroup
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * Slice 2: the long-press menu for page links and images, against tools/fixtures/context_server.py
 * (port 8724, origins localhost:8724 and 127.0.0.1:8724). Long-presses are real touches on the
 * fixture's rgb(11, 61, 46) block. The server log (verify_link_menu.py) shows when a background
 * tab really loaded and whether a private tab carried the normal tab's cookie.
 * Copy tests save the phone's clipboard first and put it back afterwards.
 */
@RunWith(AndroidJUnit4::class)
class PageContextMenuTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private var clipboardSaved = false
    private var savedClip: ClipData? = null

    @After fun cleanup() {
        compose.runOnIdle {
            owned.toList().forEach { if (it.open) app.tabs().close(it) }
            if (clipboardSaved) clipboard().let { manager -> savedClip?.let(manager::setPrimaryClip) ?: manager.clearPrimaryClip() }
        }
    }

    private fun clipboard() = compose.activity.getSystemService(ClipboardManager::class.java)!!

    /** Called before the first copy, while the app has focus, so the owner's clipboard can be restored. */
    private fun saveClipboard() {
        if (clipboardSaved) return
        compose.runOnIdle { savedClip = clipboard().primaryClip; clipboardSaved = true }
    }

    private fun clipText(): String? = compose.runOnIdle { clipboard().primaryClip?.getItemAt(0)?.text?.toString() }

    private fun open(path: String, privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8724/$path") } }
        compose.waitUntil(20_000) { (tab.title.endsWith(" ready") || tab.title.startsWith("done ")) && !tab.loading }
        return tab
    }

    private fun awaitMenu() = compose.waitUntil(10_000) { compose.onAllNodesWithTag("ctx_menu").fetchSemanticsNodes().isNotEmpty() }

    private fun noMenu() = compose.onAllNodesWithTag("ctx_menu").fetchSemanticsNodes().isEmpty()

    private fun has(tag: String) = compose.onAllNodesWithTag(tag).fetchSemanticsNodes().isNotEmpty()

    private fun text(tag: String): String = compose.onNodeWithTag(tag).fetchSemanticsNode().config
        .getOrNull(SemanticsProperties.Text)?.joinToString("") { it.text }.orEmpty()

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch [yDp] below the top of the page, after the fixture's stage block is on screen. */
    private fun touch(yDp: Float = 60f, long: Boolean = true) {
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60f * view.resources.displayMetrics.density).toInt()
                // The left padding never holds text, so the stage colour is exact there.
                val ready = y < bitmap.height && bitmap.getPixel(4, y) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle(); ready
            }
        }
        check(noMenu()) { "A menu is open; no input sent to the page" }
        val xy = IntArray(2)
        val point = compose.runOnIdle {
            view.getLocationOnScreen(xy)
            (xy[0] + view.width / 3f) to (xy[1] + yDp * view.resources.displayMetrics.density)
        }
        val down = SystemClock.uptimeMillis()
        val hold = if (long) ViewConfiguration.getLongPressTimeout() + 500L else 50L
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, point.first, point.second, 0))
        SystemClock.sleep(hold)
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + hold, MotionEvent.ACTION_UP, point.first, point.second, 0))
    }

    private fun menuFor(path: String, privateMode: Boolean = false): BrowserTab =
        open(path, privateMode).also { touch(); awaitMenu() }

    /** The tab the menu just added, right after [from]. */
    private fun added(from: BrowserTab, before: Int): BrowserTab {
        compose.waitUntil(5_000) { app.tabs().tabs.size == before + 1 }
        return compose.runOnIdle { app.tabs().tabs[app.tabs().tabs.indexOf(from) + 1].also { owned += it } }
    }

    @Test fun aLinkOpensInABackgroundTabThatLoadsOnlyWhenSelected() {
        val tab = menuFor("link.html?run=cm-open&kind=same")
        compose.onNodeWithTag("ctx_heading").assertTextEquals("localhost:8724")
        compose.onNodeWithTag("ctx_text").assertTextEquals("Fixture link text")
        assertFalse("Normal tabs show no private note", has("ctx_private_note"))
        val before = compose.runOnIdle { app.tabs().tabs.size }
        compose.onNodeWithTag("ctx_open_tab").assertTextEquals("Open in new tab").performClick()
        val opened = added(tab, before)
        compose.runOnIdle {
            assertSame("The current tab stays selected", tab, app.tabs().selected)
            assertFalse(opened.isPrivate)
            assertSame(tab, opened.opener)
            assertEquals("http://localhost:8724/landing.html?run=cm-open&case=open", opened.url)
            assertTrue("The page itself did not navigate", tab.url.endsWith("kind=same"))
            assertTrue(tab.notice is TabNotice.OpenedInTab)
        }
        assertTrue(noMenu())
        SystemClock.sleep(2_000) // verify_link_menu.py checks nothing arrived in this time
        compose.runOnIdle { assertFalse(opened.loading); assertEquals("", opened.title) }
        compose.onNodeWithTag("notice_switch").performClick()
        compose.waitUntil(20_000) { opened.title == "done landing loaded" }
        compose.runOnIdle { assertSame(opened, app.tabs().selected) }
        // Back from its first page closes it and returns to the page it came from.
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(KeyEvent.KEYCODE_BACK)
        compose.waitUntil(5_000) { !opened.open }
        compose.runOnIdle { assertSame(tab, app.tabs().selected) }
    }

    @Test fun openInPrivateTabUsesThePrivateSessionWithoutTheNormalCookies() {
        val tab = menuFor("link.html?run=cm-private&kind=same")
        val before = compose.runOnIdle { app.tabs().tabs.size }
        compose.onNodeWithTag("ctx_open_private").assertTextEquals("Open in private tab").performClick()
        val opened = added(tab, before)
        compose.runOnIdle {
            assertTrue(opened.isPrivate)
            assertNull("A private tab never links back into a normal one", opened.opener)
            assertSame(tab, app.tabs().selected)
        }
        compose.onNodeWithTag("notice_switch").performClick()
        compose.waitUntil(20_000) { opened.title == "done landing loaded" }
    }

    @Test fun aPrivateTabsMenuOpensOnlyPrivateTabsAndItsCopiesAreSensitive() {
        val tab = menuFor("link.html?run=cm-copy&kind=same", privateMode = true)
        assertFalse("No way out of the private session", has("ctx_open_tab"))
        compose.onNodeWithTag("ctx_open_private").assertTextEquals("Open in new private tab")
        assertTrue(has("ctx_private_note"))
        val before = compose.runOnIdle { app.tabs().tabs.size }
        saveClipboard()
        compose.onNodeWithTag("ctx_copy_link").assertTextEquals("Copy link").performClick()
        compose.waitUntil(5_000) { noMenu() }
        assertEquals("http://localhost:8724/landing.html?run=cm-copy&case=open", clipText())
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            assertTrue(compose.runOnIdle { clipboard().primaryClip!!.description.extras?.getBoolean(ClipDescription.EXTRA_IS_SENSITIVE) == true })
        }
        touch(); awaitMenu()
        compose.onNodeWithTag("ctx_copy_text").performClick()
        compose.waitUntil(5_000) { clipText() == "Fixture link text" }
        compose.runOnIdle { assertEquals("Copying opened nothing", before, app.tabs().tabs.size); assertSame(tab, app.tabs().selected) }
    }

    @Test fun emailLinksAreCopyOnlyAndCopyTheBareAddress() {
        menuFor("link.html?run=cm-mailto&kind=mailto")
        compose.onNodeWithTag("ctx_heading").assertTextEquals("Email address")
        assertFalse(has("ctx_open_tab") || has("ctx_open_private"))
        saveClipboard()
        compose.onNodeWithTag("ctx_copy_link").assertTextEquals("Copy email address").performClick()
        compose.waitUntil(5_000) { clipText() == "fixture@example.invalid" }
    }

    @Test fun scriptLinksPageMadeImagesAndCancelledMenusGetNothing() {
        for (kind in listOf("js", "dataimage", "blocked")) {
            val tab = open("link.html?run=cm-none-$kind&kind=$kind")
            touch()
            SystemClock.sleep(2_000)
            assertTrue("$kind: no menu", noMenu())
            compose.runOnIdle {
                assertNull(kind, tab.linkMenu)
                assertNotEquals("A long-press never runs a javascript: link", "done js ran", tab.title)
            }
        }
    }

    @Test fun imagesOpenInABackgroundTabAndImageLinksOfferBoth() {
        val tab = menuFor("link.html?run=cm-image&kind=image")
        compose.onNodeWithTag("ctx_heading").assertTextEquals("localhost:8724")
        assertFalse(has("ctx_open_tab") || has("ctx_copy_link"))
        saveClipboard()
        compose.onNodeWithTag("ctx_copy_image").assertTextEquals("Copy image address").performClick()
        compose.waitUntil(5_000) { clipText() == "http://localhost:8724/img.png?run=cm-image&case=image" }
        touch(); awaitMenu()
        val before = compose.runOnIdle { app.tabs().tabs.size }
        compose.onNodeWithTag("ctx_open_image").assertTextEquals("Open image in new tab").performClick()
        val opened = added(tab, before)
        compose.runOnIdle { assertEquals("http://localhost:8724/img.png?run=cm-image&case=image", opened.url) }
        compose.onNodeWithTag("notice_switch").performClick()
        compose.waitUntil(20_000) { opened.progress == 100 && !opened.loading }

        menuFor("link.html?run=cm-imagelink&kind=imagelink")
        for (tag in listOf("ctx_open_tab", "ctx_open_private", "ctx_copy_link", "ctx_open_image", "ctx_copy_image")) assertTrue(tag, has(tag))
        compose.onNodeWithTag("ctx_cancel").performClick()
        compose.waitUntil(5_000) { noMenu() }
    }

    @Test fun crossOriginAndHostileLinksShowTheTargetHostAndBoundedText() {
        val tab = menuFor("link.html?run=cm-cross&kind=cross")
        compose.onNodeWithTag("ctx_heading").assertTextEquals("127.0.0.1:8724")
        val before = compose.runOnIdle { app.tabs().tabs.size }
        compose.onNodeWithTag("ctx_cancel").performClick()
        compose.waitUntil(5_000) { noMenu() }
        compose.runOnIdle { assertEquals(before, app.tabs().tabs.size); assertTrue(tab.url.endsWith("kind=cross")) }

        menuFor("link.html?run=cm-long&kind=long")
        val linkText = text("ctx_text")
        assertTrue("Bounded: ${linkText.length}", linkText.length <= 301)
        assertFalse(linkText.contains('‮') || linkText.contains('\u0007'))
        assertTrue(text("ctx_url").length <= 501)
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(KeyEvent.KEYCODE_BACK)
        compose.waitUntil(5_000) { noMenu() }
    }

    /** Owner decision 2026-10-29: private tabs offer no other apps' text actions (Ask Gemini …). */
    @Test fun privateTabsOfferNoAndroidTextActionsAndNormalTabsKeepThem() {
        fun external(tab: BrowserTab) = compose.runOnIdle {
            (tab.session.selectionActionDelegate as org.mozilla.geckoview.BasicSelectionActionDelegate).areExternalActionsEnabled()
        }
        val privateTab = open("text.html?run=cm-text-private", privateMode = true)
        touch()
        assertFalse("Private tab: no external text actions", external(privateTab))
        val normal = open("text.html?run=cm-text-normal")
        touch()
        assertTrue("Normal tab keeps them", external(normal))
        compose.runOnIdle { app.tabs().select(privateTab) }
        compose.waitForIdle()
        assertFalse("Back on the private tab, the same view switches them off again", external(privateTab))
        assertTrue(noMenu())
    }

    @Test fun theMenuClosesOnTabSwitch() {
        val tab = menuFor("link.html?run=cm-switch&kind=same")
        compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        compose.waitUntil(5_000) { noMenu() }
        compose.runOnIdle { assertNull(tab.linkMenu); app.tabs().select(tab) }
        compose.waitForIdle()
        assertTrue("A closed menu never comes back", noMenu())
    }

    @Test fun audioKeepsPlayingWhileTheMenuIsOpenAndALinkOpensInTheBackground() {
        val tab = open("media.html?run=cm-media")
        touch(yDp = 240f, long = false) // the Play button under the link
        val playing = Regex("^done media t=([0-9.]+) paused=(true|false)$")
        fun position(): Pair<Double, Boolean> = compose.runOnIdle {
            val m = playing.find(tab.title) ?: error("No playback report: ${tab.title}")
            m.groupValues[1].toDouble() to (m.groupValues[2] == "true")
        }
        compose.waitUntil(15_000) { playing.containsMatchIn(tab.title) }
        val (t0, _) = position()
        touch(); awaitMenu()
        SystemClock.sleep(3_000)
        val (t1, paused1) = position()
        assertFalse("Playing while the menu is open", paused1)
        assertTrue("Advanced ${t1 - t0} s with the menu open", t1 - t0 >= 2.5)
        val before = compose.runOnIdle { app.tabs().tabs.size }
        compose.onNodeWithTag("ctx_open_tab").performClick()
        added(tab, before)
        SystemClock.sleep(2_000)
        val (t2, paused2) = position()
        assertFalse(paused2)
        assertTrue("Advanced ${t2 - t1} s after the background open", t2 - t1 >= 1.5)
        compose.runOnIdle { assertSame(tab, app.tabs().selected) }
    }
}
