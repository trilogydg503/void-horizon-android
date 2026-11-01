package com.voidhorizon.browser

import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** Tests only the bundled engine viewer; no web-content/native bridge is installed. */
@RunWith(AndroidJUnit4::class)
class PdfViewerTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() {
        compose.runOnIdle { owned.forEach { app.tabs().close(it) } }
    }

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    @Test fun nativeViewerRendersAnInlineDocument() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        val address = "http://localhost:8711/pdf/inline.pdf?run=pdf-probe"
        compose.runOnIdle { tab.submit(address) }
        compose.waitUntil(25_000) { !tab.loading && tab.url == address }
        try {
            compose.waitUntil(20_000) {
                compose.runOnIdle { tab.session.isPdfJs() }.poll(2_000) == true
            }
        } catch (error: Throwable) {
            throw AssertionError("PDF fixture state: url=${tab.url} title=${tab.title} notice=${tab.notice} " +
                "pending=${app.downloads().pending?.mime}", error)
        } finally {
            FailureCapture.capture("pdf-probe", compose, compose.activity)
        }
        val gecko = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        compose.waitUntil(20_000) {
            val bitmap = compose.runOnIdle { gecko.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                var emerald = 0
                for (y in 0 until bitmap.height step 4) for (x in 0 until bitmap.width step 4) {
                    if ((bitmap.getPixel(x, y) and 0xffffff) in setOf(0x0ff09e, 0x21d4ed)) emerald++
                }
                bitmap.recycle()
                emerald > 100
            }
        }
        assertNull("Inline viewing must not create a download offer", app.downloads().pending)
        FailureCapture.capture("pdf-inline", compose, compose.activity)
    }
}
