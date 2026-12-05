package com.voidhorizon.browser

import android.accessibilityservice.AccessibilityService
import android.graphics.Bitmap
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.print.PrintAttributes
import android.print.PrintJob
import android.print.PrintJobId
import android.print.PrintJobInfo
import android.print.PrintManager
import android.view.Menu
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.print.PrintSelectionDelegate
import com.voidhorizon.browser.print.TextPrintAdapter
import java.io.File
import org.junit.After
import org.junit.Before
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/**
 * Print for selected text (owner request 2026-12-05), against tools/fixtures/context_server.py
 * (port 8724). Selections are made with real long-presses on the fixture's rgb(11, 61, 46) block;
 * the toolbar's own menu is read from the live ActionMode and Print is tapped through the same
 * callback the floating toolbar uses. Android's print dialog is only opened and then cancelled
 * with Back: nothing is printed or saved.
 */
@RunWith(AndroidJUnit4::class)
class PrintSelectionTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
    private val owned = mutableListOf<BrowserTab>()
    private val jobLabel get() = instrumentation.targetContext.getString(R.string.print_job_name)

    /** Jobs already in Android's print spooler before this test, such as one left from manual use. */
    private var earlierJobs: Set<PrintJobId> = emptySet()

    @Before fun noteEarlierJobs() {
        earlierJobs = jobs().mapNotNull { it.id }.toSet()
    }

    @After fun cleanup() {
        // Never leave this test's print dialog over the app. Back is pressed only while one of this
        // test's jobs is open and the dialog has the focus, so it can never close the app itself.
        repeat(3) {
            val dialogInFront = runCatching { !compose.activity.hasWindowFocus() }.getOrDefault(false)
            if (openJobs() == 0 || !dialogInFront) return@repeat
            instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
            SystemClock.sleep(1_500)
        }
        compose.runOnIdle { owned.toList().forEach { if (it.open) app.tabs().close(it) } }
    }

    /** The app's jobs in Android's print spooler, read through the app context. */
    private fun jobs(): List<PrintJob> {
        var list = emptyList<PrintJob>()
        instrumentation.runOnMainSync {
            list = instrumentation.targetContext.getSystemService(PrintManager::class.java)!!.printJobs
        }
        return list
    }

    /** This test's print jobs still waiting in the print dialog (not printed, not cancelled). */
    private fun openJobs(): Int = jobs().count {
        it.id !in earlierJobs && it.info.label == jobLabel && it.info.state == PrintJobInfo.STATE_CREATED
    }

    private fun open(path: String, privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8724/$path") } }
        compose.waitUntil(20_000) { (tab.title.endsWith(" ready") || tab.title.startsWith("done ")) && !tab.loading }
        return tab
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch [yDp] below the top of the page, once the fixture's stage block is on screen. */
    private fun touch(yDp: Float = 60f, long: Boolean = true) {
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60f * view.resources.displayMetrics.density).toInt()
                val ready = y < bitmap.height && bitmap.getPixel(4, y) == Color.rgb(11, 61, 46)
                bitmap.recycle(); ready
            }
        }
        val xy = IntArray(2)
        val point = compose.runOnIdle {
            view.getLocationOnScreen(xy)
            (xy[0] + view.width / 3f) to (xy[1] + yDp * view.resources.displayMetrics.density)
        }
        val down = SystemClock.uptimeMillis()
        val hold = if (long) ViewConfiguration.getLongPressTimeout() + 500L else 50L
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, point.first, point.second, 0))
        SystemClock.sleep(hold)
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + hold, MotionEvent.ACTION_UP, point.first, point.second, 0))
    }

    private fun delegate(tab: BrowserTab) = compose.runOnIdle { tab.session.selectionActionDelegate as PrintSelectionDelegate }

    /** The selection toolbar's item titles, in toolbar order, once it is on screen. */
    private fun toolbarTitles(tab: BrowserTab): List<String> {
        val d = delegate(tab)
        compose.waitUntil(10_000) { compose.runOnIdle { (d.toolbar?.menu?.size() ?: 0) > 0 } }
        return compose.runOnIdle { d.toolbar!!.menu.let { m -> (0 until m.size()).map { m.getItem(it).title.toString() } } }
    }

    private fun tapPrint(tab: BrowserTab) {
        val d = delegate(tab)
        compose.runOnIdle {
            val mode = d.toolbar!!
            val menu: Menu = mode.menu
            val item = (0 until menu.size()).map(menu::getItem).single { it.title.toString() == print() }
            assertTrue(d.onActionItemClicked(mode, item))
        }
    }

    private fun print() = compose.activity.getString(R.string.selection_print)

    /** Fixture-only evidence in the app's own files (normal tab; private tabs are never captured). */
    private fun shot(name: String) {
        SystemClock.sleep(800) // let the toolbar or dialog animation settle
        instrumentation.uiAutomation.takeScreenshot()?.let { bitmap ->
            File(compose.activity.getExternalFilesDir(null), "$name.png").outputStream().use {
                bitmap.compress(Bitmap.CompressFormat.PNG, 100, it)
            }
            bitmap.recycle()
        }
    }

    @Test fun printFollowsSelectAllAndOpensAndroidsPrintDialogForTheSelection() {
        val tab = open("text.html?run=print-normal")
        assertEquals(0, openJobs())
        touch()
        val titles = toolbarTitles(tab)
        val selectAll = compose.activity.getString(android.R.string.selectAll)
        assertTrue("Toolbar: $titles", print() in titles)
        assertEquals("Print right after Select all: $titles", titles.indexOf(selectAll) + 1, titles.indexOf(print()))
        shot("vh-print-toolbar")
        tapPrint(tab)
        compose.waitUntil(15_000) { openJobs() == 1 }
        compose.waitUntil(10_000) { !compose.activity.hasWindowFocus() }
        val d = delegate(tab)
        compose.runOnIdle { assertNull("The toolbar went away before the dialog opened", d.toolbar) }
        // The dialog itself is not captured: it shows the phone's saved printers.
        SystemClock.sleep(2_000) // the dialog lays out and renders its preview from our adapter
        instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
        compose.waitUntil(10_000) { compose.activity.hasWindowFocus() }
        compose.waitUntil(10_000) { openJobs() == 0 }
        compose.runOnIdle { assertTrue("The page stayed put", tab.url.endsWith("run=print-normal")) }
    }

    @Test fun privateTabsGetPrintButStillNoOtherAppsTextActions() {
        val tab = open("text.html?run=print-private", privateMode = true)
        touch()
        val titles = toolbarTitles(tab)
        assertTrue("Copy stays: $titles", compose.activity.getString(android.R.string.copy) in titles)
        assertTrue("Print in a private tab (owner 2026-12-05): $titles", print() in titles)
        val d = delegate(tab)
        compose.runOnIdle { assertFalse("Still no other apps' text actions", d.areExternalActionsEnabled()) }
        // The dialog opens from a private tab too; it is cancelled, nothing printed.
        tapPrint(tab)
        compose.waitUntil(15_000) { openJobs() == 1 }
        compose.waitUntil(10_000) { !compose.activity.hasWindowFocus() }
        SystemClock.sleep(2_000)
        instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
        compose.waitUntil(10_000) { compose.activity.hasWindowFocus() }
        compose.waitUntil(10_000) { openJobs() == 0 }
        compose.runOnIdle { assertTrue("The private tab stayed on its page", tab.open && tab.url.endsWith("run=print-private")) }
    }

    @Test fun passwordFieldsGetNoPrint() {
        val tab = open("password.html?run=print-password")
        touch()
        val titles = toolbarTitles(tab)
        assertFalse("No Print for a password field: $titles", print() in titles)
    }

    @Test fun audioKeepsPlayingWhileThePrintDialogIsOpen() {
        val tab = open("printmedia.html?run=print-media")
        touch(yDp = 240f, long = false) // the Play button under the text
        val playing = Regex("^done media t=([0-9.]+) paused=(true|false)$")
        fun position(): Pair<Double, Boolean> = compose.runOnIdle {
            val m = playing.find(tab.title) ?: error("No playback report: ${tab.title}")
            m.groupValues[1].toDouble() to (m.groupValues[2] == "true")
        }
        compose.waitUntil(15_000) { playing.containsMatchIn(tab.title) }
        touch()
        assertTrue(print() in toolbarTitles(tab))
        tapPrint(tab)
        compose.waitUntil(15_000) { openJobs() == 1 }
        val (t0, _) = position()
        SystemClock.sleep(4_000)
        val (t1, paused1) = position()
        assertFalse("Playing behind the print dialog", paused1)
        assertTrue("Advanced ${t1 - t0} s behind the print dialog", t1 - t0 >= 2.5)
        instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
        compose.waitUntil(10_000) { compose.activity.hasWindowFocus() }
        compose.waitUntil(10_000) { openJobs() == 0 }
        SystemClock.sleep(2_000)
        val (t2, paused2) = position()
        assertFalse("Still playing after the dialog closed", paused2)
        assertTrue(t2 > t1)
    }

    @Test fun theAdapterWritesTheRequestedPagesAsAPdfWithTextInsideTheMargins() {
        val text = (1..600).joinToString("\n") { "Line $it of the print fixture: alpha beta gamma delta" }
        val adapter = TextPrintAdapter(text)
        val file = File(compose.activity.cacheDir, "vh-print-test.pdf")
        try {
            val a4 = PrintAttributes.Builder()
                .setMediaSize(PrintAttributes.MediaSize.ISO_A4)
                .setMinMargins(PrintAttributes.Margins.NO_MARGINS)
                .build()
            assertTrue(adapter.layOut(a4))
            assertFalse("Same attributes: same pages", adapter.layOut(a4))
            val pages = adapter.pageCount
            assertTrue("600 lines take several A4 pages: $pages", pages in 6..20)

            file.outputStream().use { assertEquals(listOf(0 until pages), adapter.writePages(listOf(0..Int.MAX_VALUE), it)) }
            render(file) { renderer ->
                assertEquals(pages, renderer.pageCount)
                renderer.openPage(0).use { page ->
                    assertEquals(595, page.width)
                    assertEquals(841, page.height)
                    val bitmap = Bitmap.createBitmap(page.width, page.height, Bitmap.Config.ARGB_8888)
                    bitmap.eraseColor(Color.WHITE)
                    page.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_PRINT)
                    fun dark(x: Int, y: Int) = Color.red(bitmap.getPixel(x, y)) < 128
                    var inside = 0
                    for (y in 36 until 805) for (x in 36 until 559) if (dark(x, y)) inside++
                    assertTrue("Text drawn inside the margins: $inside dark pixels", inside > 5_000)
                    for (y in 0 until page.height) for (x in 0 until 30) assertFalse("Left margin clear at $x,$y", dark(x, y))
                    for (y in 0 until 30) for (x in 0 until page.width) assertFalse("Top margin clear at $x,$y", dark(x, y))
                    bitmap.recycle()
                }
            }

            file.outputStream().use { assertEquals(listOf(1..2), adapter.writePages(listOf(1..2), it)) }
            render(file) { assertEquals(2, it.pageCount) }
            file.outputStream().use { assertNull("Cancelled", adapter.writePages(listOf(0..Int.MAX_VALUE), it) { true }) }

            val landscape = PrintAttributes.Builder()
                .setMediaSize(PrintAttributes.MediaSize.ISO_A4.asLandscape())
                .setMinMargins(PrintAttributes.Margins.NO_MARGINS)
                .build()
            assertTrue(adapter.layOut(landscape))
            assertTrue("Landscape needs more pages: ${adapter.pageCount} vs $pages", adapter.pageCount > pages)
        } finally {
            adapter.onFinish()
            file.delete()
        }
    }

    private fun render(file: File, check: (PdfRenderer) -> Unit) {
        PdfRenderer(ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)).use(check)
    }
}
