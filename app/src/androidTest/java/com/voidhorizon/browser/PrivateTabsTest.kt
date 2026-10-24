package com.voidhorizon.browser

import android.media.MediaMetadata
import android.media.session.MediaController
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import android.view.WindowManager
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertIsNotEnabled
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.io.File

/** Only synthetic localhost storage keys; normal profile and owner tabs survive the run listener. */
@RunWith(AndroidJUnit4::class)
class PrivateTabsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val tabs get() = app.tabs()
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val key = "p${SystemClock.uptimeMillis()}"
    private val owned = mutableListOf<BrowserTab>()

    private fun new(privateMode: Boolean): BrowserTab = compose.runOnIdle {
        tabs.newTab(privateMode)!!.also { owned += it }
    }

    @After fun cleanup() {
        compose.runOnIdle { owned.toList().forEach { tabs.close(it) } }
    }

    private fun load(tab: BrowserTab, run: String, set: String = ""): String {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle {
            tabs.select(tab)
            tab.submit("localhost:8711/private/storage.html?run=$run&key=$key&set=$set")
        }
        compose.waitUntil(20_000) { !tab.loading && tab.title.startsWith("private $run cookie=") }
        return tab.title.removePrefix("private $run ")
    }

    @Test fun cookiesStorageAndLastCloseAreIsolatedWithoutClearingNormalData() {
        val normal = new(false)
        val private = new(true)
        val run = "priv$key"
        assertEquals("cookie=empty storage=empty now=normal/normal", load(normal, run + "normal", "normal"))
        assertEquals("cookie=empty storage=empty now=secret/secret", load(private, run + "first", "secret"))
        compose.runOnIdle { tabs.close(private) }
        // Open immediately after close: cleanup must not depend on an arbitrary sleep.
        val fresh = new(true)
        assertEquals("cookie=empty storage=empty now=empty/empty", load(fresh, run + "fresh"))
        assertEquals("cookie=normal storage=normal now=normal/normal", load(normal, run + "kept"))
        load(normal, run + "cleanup", "clear") // only this test's own key
    }

    @Test fun privateTabsShareOneTemporaryContextAndPopupsStayPrivate() {
        val first = new(true)
        val run = "priv$key"
        load(first, run + "first", "shared")
        val second = new(true)
        assertEquals("cookie=shared storage=shared now=shared/shared", load(second, run + "second"))
        compose.runOnIdle { tabs.close(first) }
        assertEquals("cookie=shared storage=shared now=shared/shared", load(second, run + "remaining"))
        tapTop()
        compose.waitUntil(15_000) { tabs.selected.opener === second }
        val popup = tabs.selected.also { owned += it }
        compose.waitUntil(20_000) { popup.title.startsWith("private ${run}remainingpopup cookie=") && !popup.loading }
        assertTrue(popup.isPrivate && popup.session.settings.usePrivateMode)
        assertTrue(popup.title.endsWith("cookie=shared storage=shared now=shared/shared"))
        compose.runOnIdle { tabs.close(popup); tabs.close(second) }
        assertEquals("cookie=empty storage=empty now=empty/empty", load(new(true), run + "fresh"))
    }

    @Test fun uiMarksPrivateAndNeitherHistoryNorSavedTabsContainIt() {
        compose.onNodeWithTag("tabs_open").performClick()
        compose.onNodeWithTag("tabs_new_private").performClick()
        val private = tabs.selected.also { owned += it }
        assertTrue(private.isPrivate)
        compose.onNodeWithTag("private_notice").assertIsDisplayed()
        val run = "priv$key"
        load(private, run + "unsaved", "secret")
        compose.showTools()
        compose.onNodeWithTag("bookmark_toggle").assertIsNotEnabled()
        compose.runOnIdle { tabs.saveSession() }
        tabs.sessionStore!!.awaitWrites()
        app.history().awaitWrites()
        assertFalse(app.history().entries.any { it.url.contains(key) })
        val saved = File(context.filesDir, "profile/session.json").readText()
        assertFalse(saved.contains(key))
        assertTrue(compose.activity.window.attributes.flags and WindowManager.LayoutParams.FLAG_SECURE != 0)
        assertTrue(File(context.filesDir, "gecko").listFiles()!!.none { it.name.startsWith("net.log") })
        assertFalse(File(context.filesDir, "gecko/engine-config.yaml").readText().contains("MOZ_LOG"))
        compose.runOnIdle { tabs.close(private) }
        compose.waitForIdle()
        assertTrue(compose.activity.window.attributes.flags and WindowManager.LayoutParams.FLAG_SECURE == 0)
    }

    @Test fun closingThePrivateMediaTabStopsItsServiceAndClearsMetadata() {
        val player = new(true)
        val run = "priv$key"
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { player.submit("localhost:8711/media-bg.html?run=$run") }
        compose.waitUntil(20_000) { !player.loading && player.title == "media $run" }
        tapTop()
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        val controller = compose.runOnIdle { MediaController(context, app.media().sessionToken) }
        assertEquals(context.getString(R.string.private_media), controller.metadata?.getString(MediaMetadata.METADATA_KEY_TITLE))
        compose.runOnIdle { tabs.select(tabs.tabs.first { !it.isPrivate }) }
        assertTrue(app.media().playing)
        compose.runOnIdle { tabs.close(player) }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running }
        controller.transportControls.play()
        SystemClock.sleep(500)
        assertFalse(app.media().active)
        assertNull(controller.metadata)
    }

    @Test fun privateRecoveryPreservesModeAndReleasesTheReplacedSession() {
        val private = new(true)
        val run = "priv$key"
        load(private, run + "recover", "secret")
        val old = private.session
        compose.runOnIdle {
            // Exercise the actual recovery path with a simulated renderer-crash callback.
            old.contentDelegate!!.onCrash(old)
            private.reload()
        }
        // BUG-048: recovery reloads in a new session; wait until that page has committed there
        // (a fresh Shield binding), not just for !loading before the reload starts.
        compose.waitUntil(20_000) {
            private.session !== old && !private.loading &&
                private.protection.state?.url?.contains("run=${run}recover") == true
        }
        assertTrue(private.session.settings.usePrivateMode)
        compose.runOnIdle { assertFalse("Recovery must close the replaced session", old.isOpen) }
        compose.runOnIdle { tabs.close(private) }
        compose.runOnIdle {
            val count = tabs.tabs.size
            assertNull(private.session.navigationDelegate!!.onNewSession(private.session, "http://localhost:8711/cold.html"))
            assertEquals(count, tabs.tabs.size)
        }
        assertEquals("cookie=empty storage=empty now=empty/empty", load(new(true), run + "fresh"))
    }

    @Test fun closingTheLastNormalTabWhilePrivateIsSelectedSavesABlankNormalSession() {
        // Isolated manager/storage: do not close the owner's tabs to exercise this boundary.
        val directory = File(context.cacheDir, "vh-private-save-$key").apply { mkdirs() }
        val store = com.voidhorizon.browser.profile.SessionStore(directory)
        val manager = compose.runOnIdle {
            com.voidhorizon.browser.browser.TabManager(app.engine(), tabs.selected.searchSettings, app.media(), sessionStore = store)
        }
        val normal = manager.selected
        compose.runOnIdle {
            normal.prepareRestore("https://example.org/", "Previously open")
            manager.newTab(true)
            manager.close(normal)
        }
        store.awaitWrites()
        val saved = com.voidhorizon.browser.profile.SessionStore(directory).restored!!
        assertEquals(listOf(com.voidhorizon.browser.profile.SavedTab("", "")), saved.tabs)
        compose.runOnIdle { manager.tabs.toList().forEach { manager.close(it) }; manager.selected.close() }
        store.stopSaving()
        store.awaitWrites()
        // Only this test's own directory/files.
        directory.listFiles()?.forEach { it.delete() }
        directory.delete()
    }

    @Test fun verifyPrivateProcessDeath() {
        if (InstrumentationRegistry.getArguments().getString("vhPrivateDeath") != "verify") return
        assertTrue(tabs.tabs.none { it.isPrivate || it.session.settings.usePrivateMode })
        assertFalse(app.media().active || MediaPlaybackService.running)
        val oldKey = requireNotNull(InstrumentationRegistry.getArguments().getString("vhPrivateKey"))
        val fresh = new(true)
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { fresh.submit("localhost:8711/private/storage.html?run=privdeathfresh&key=$oldKey") }
        compose.waitUntil(20_000) { fresh.title == "private privdeathfresh cookie=empty storage=empty now=empty/empty" && !fresh.loading }
    }

    private fun findGecko(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { findGecko(view.getChildAt(it)) }
        else -> null
    }

    private fun tapTop() {
        val view = compose.runOnIdle { findGecko(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val ready = bitmap.getPixel(bitmap.width / 8, (60 * view.resources.displayMetrics.density).toInt()) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle()
                ready
            }
        }
        val xy = IntArray(2)
        compose.runOnIdle { view.getLocationOnScreen(xy) }
        val x = xy[0] + view.width / 2f
        val y = xy[1] + 60 * view.resources.displayMetrics.density
        val down = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }
}
