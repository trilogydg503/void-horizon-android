package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.assertTextContains
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.AllowOrDeny
import java.io.File
import java.security.MessageDigest

/** Native PDF rendering/actions; every saved document is test-owned and removed exactly. */
@RunWith(AndroidJUnit4::class)
class PdfActionsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private var beforeIds = emptySet<String>()

    @Before fun before() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet() }
    }

    @After fun cleanup() {
        compose.runOnIdle { app.media().stop() }
        DownloadTestCleanup.after(app.downloads(), beforeIds)
        compose.runOnIdle { owned.forEach { app.tabs().close(it) } }
    }

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root.takeIf { it.isShown && it.isAttachedToWindow }
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    private fun tab(privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        return compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it } }
    }

    private fun loadPdf(tab: BrowserTab, run: String, path: String = "inline.pdf") {
        val address = "http://localhost:8711/pdf/$path?run=$run"
        compose.runOnIdle { tab.submit(address) }
        compose.waitUntil(25_000) { !tab.loading && tab.url == address && tab.pdf.showing }
        assertTrue(compose.runOnIdle { tab.session.isPdfJs() }.poll(5_000) == true)
        painted(setOf(0x0ff09e, 0x21d4ed))
        assertNull(app.downloads().pending)
    }

    private fun painted(colors: Set<Int>) {
        val gecko = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        compose.waitUntil(20_000) {
            val bitmap = compose.runOnIdle { gecko.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                var matched = 0
                for (y in 0 until bitmap.height step 8) for (x in 0 until bitmap.width step 8) {
                    if ((bitmap.getPixel(x, y) and 0xffffff) in colors) matched++
                }
                bitmap.recycle()
                matched > 20
            }
        }
    }

    /** Real input stays inside this Activity's current GeckoView; Android also enforces its UID. */
    private fun tap(xFraction: Float, yDp: Float) {
        val gecko = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        compose.waitUntil(5_000) { compose.runOnIdle { gecko.hasWindowFocus() && gecko.isShown } }
        val xy = IntArray(2)
        compose.runOnIdle { gecko.getLocationOnScreen(xy) }
        val y = yDp * gecko.resources.displayMetrics.density
        check(y > 0 && y < gecko.height && xFraction > 0 && xFraction < 1)
        val time = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(time, time, MotionEvent.ACTION_DOWN,
            xy[0] + gecko.width * xFraction, xy[1] + y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(time, time + 50, MotionEvent.ACTION_UP,
            xy[0] + gecko.width * xFraction, xy[1] + y, 0))
    }

    private fun download() {
        // Native PDF.js toolbar, observed in the rendered probe: first row, left-hand Download.
        tap(0.20f, 24f)
        compose.waitUntil(20_000) { app.downloads().pending != null }
        assertEquals("application/pdf", app.downloads().pending!!.mime)
    }

    @Test fun saveUsesTheViewedBytesAndKeepsTheDocumentOpen() {
        val pdf = tab()
        loadPdf(pdf, "pdf-save")
        val session = pdf.session
        compose.onNodeWithTag("shield_status", useUnmergedTree = true).assertTextContains("PDF viewer", substring = true)
        compose.onNodeWithTag("pdf_document_notice").assertExists()
        FailureCapture.capture("pdf-status", compose, compose.activity)
        download()
        compose.onNodeWithTag("download_accept").performClick()
        compose.waitUntil(20_000) { app.downloads().items.any { it.id !in beforeIds && it.state == DownloadItem.State.DONE } }
        val saved = app.downloads().items.single { it.id !in beforeIds }
        val bytes = InstrumentationRegistry.getInstrumentation().targetContext.contentResolver
            .openInputStream(saved.uri!!)!!.use { it.readBytes() }
        val digest = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        assertEquals("68a856e1ab2c5bb2c44f1cac3f8737e42e7896562aa89dd0dd4d7def8f9c98dc", digest)
        assertSame(session, pdf.session)
        assertTrue(pdf.pdf.showing)
        assertTrue(pdf.url.endsWith("run=pdf-save"))
    }

    @Test fun privatePdfAndCancelledSaveLeaveNoHistoryOrSavedTab() {
        val pdf = tab(true)
        loadPdf(pdf, "pdf-private")
        download()
        assertTrue(app.downloads().pending!!.isPrivate)
        compose.onNodeWithTag("download_decline").performClick()
        assertNull(app.downloads().pending)
        assertTrue(app.history().entries.none { it.url.contains("run=pdf-private") })
        app.tabs().sessionStore?.awaitWrites()
        val session = File(compose.activity.filesDir, "profile/session.json")
        assertFalse(session.isFile && session.readText().contains("run=pdf-private"))
        compose.runOnIdle { app.tabs().close(pdf) }
        assertFalse(pdf.open)
        assertFalse(pdf.pdf.showing)
    }

    @Test fun attachmentHeadersKeepExplicitDownloadConfirmation() {
        val pdf = tab()
        val address = "http://localhost:8711/pdf/attachment.pdf?run=pdf-attachment"
        compose.runOnIdle { pdf.submit(address) }
        try {
            compose.waitUntil(20_000) { app.downloads().pending != null }
        } catch (error: Throwable) {
            val nativePdf = compose.runOnIdle { pdf.session.isPdfJs() }.poll(5_000)
            FailureCapture.capture("pdf-attachment-state", compose, compose.activity)
            throw AssertionError("Attachment completion: native=$nativePdf appPdf=${pdf.pdf.showing} " +
                "url=${pdf.url} loading=${pdf.loading} notice=${pdf.notice}", error)
        }
        assertTrue(app.downloads().items.none { it.id !in beforeIds })
        assertFalse(pdf.notice is TabNotice.ExternalSchemeBlocked)
        assertEquals("application/pdf", app.downloads().pending!!.mime)
        compose.onNodeWithTag("download_accept").assertExists()
        assertFalse(pdf.pdf.showing)
        compose.onNodeWithTag("download_decline").performClick()
    }

    @Test fun backAndFindStayInsideTheSameProtectedSession() {
        val pdf = tab()
        val start = "http://localhost:8711/pdf/start.html?run=pdf-navigation"
        compose.runOnIdle { pdf.submit(start) }
        compose.waitUntil(20_000) { !pdf.loading && pdf.title == "PDF start pdf-navigation" }
        val session = pdf.session
        loadPdf(pdf, "pdf-navigation")
        compose.runOnIdle { pdf.find.show(); pdf.find.search("zephyr") }
        compose.waitUntil(10_000) { pdf.find.matches != null }
        assertEquals(2, pdf.find.matches!!.total)
        compose.runOnIdle { pdf.find.close(); pdf.goBack() }
        compose.waitUntil(20_000) { pdf.url == start && !pdf.loading }
        assertFalse(pdf.pdf.showing)
        assertSame(session, pdf.session)
    }

    @Test fun viewingAndCancellingASaveKeepsUserStartedAudioPlaying() {
        val audio = tab()
        compose.runOnIdle { audio.submit("http://localhost:8711/media-bg.html?run=pdf-audio") }
        compose.waitUntil(20_000) { audio.title == "media pdf-audio" && !audio.loading }
        painted(setOf(0x0b3d2e))
        tap(0.5f, 60f)
        compose.waitUntil(20_000) { app.media().playing }
        loadPdf(tab(), "pdf-media")
        assertTrue(app.media().playing)
        download()
        compose.onNodeWithTag("download_decline").performClick()
        SystemClock.sleep(6_000) // Two server-observed 2-second playback ticks while the PDF is open.
        assertTrue(app.media().playing)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active }
    }

    @Test fun shieldBlocksAPdfRequestBeforeItReachesTheServer() {
        val blocked = tab()
        val control = "http://localhost:8711/pdf/start.html?run=pdf-block-control"
        compose.runOnIdle { blocked.submit(control) }
        compose.waitUntil(20_000) { !blocked.loading && blocked.protection.state?.url == control }
        val address = "http://127.0.0.1:8712/ads/pdf-blocked.pdf?run=pdf-blocked"
        compose.runOnIdle { blocked.submit(address) }
        // webRequest cancellation need not produce Gecko's onLoadError callback.
        compose.waitUntil(20_000) {
            blocked.protection.state?.let { it.url == address && it.blocked > 0 } == true
        }
        assertFalse(blocked.pdf.showing)
        assertNull(app.downloads().pending)
    }
}
