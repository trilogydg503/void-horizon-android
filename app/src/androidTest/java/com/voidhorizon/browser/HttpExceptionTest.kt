package com.voidhorizon.browser

import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.assertIsDisplayed
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.LoadFailure
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.ShieldStatus
import java.net.HttpURLConnection
import java.net.URL
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView

/** Opt-in DNS fixtures: -Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true.
 *  Loopback servers/reverse: 8711/8712 and 8716/8717. No real site or certificate trust changes.
 */
@RunWith(AndroidJUnit4::class)
class HttpExceptionTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()

    private fun enabled() = org.junit.Assume.assumeTrue(
        "HTTP host fixtures require explicit instrumentation opt-in",
        InstrumentationRegistry.getArguments().getString("vhHttpFixtures") == "true",
    )

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { app.tabs().close(it) } } }

    private fun tab(privateMode: Boolean = false): BrowserTab {
        enabled()
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        return compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it } }
    }

    private fun address(host: String, run: String) = "http://$host.vh-http.invalid:8716/page?run=$run"
    private fun warning(tab: BrowserTab, host: String, run: String) {
        val since = System.currentTimeMillis()
        compose.runOnIdle { app.tabs().select(tab); tab.submit(address(host, run)) }
        compose.waitUntil(30_000) { tab.notice is TabNotice.LoadFailed }
        SystemClock.sleep(3_000) // Error document callback sequence must have settled.
        assertEquals(LoadFailure.NO_SECURE_VERSION, (tab.notice as TabNotice.LoadFailed).kind)
        assertTrue("no trusted error document", tab.httpWarning)
        // BUG-108: only this submit counts; a killed earlier run may have left the same address.
        // A new visit to an old entry refreshes its lastVisited, so it is still caught.
        assertTrue("warning recorded as a real visit",
            app.history().entries.none { it.url.contains("run=$run") && it.lastVisited >= since })
        checkpoint(run)
    }

    private fun checkpoint(run: String) {
        val connection = URL("http://localhost:8716/control/check?run=$run").openConnection() as HttpURLConnection
        try {
            connection.connectTimeout = 5_000; connection.readTimeout = 5_000
            assertEquals(200, connection.responseCode)
            connection.inputStream.use { it.readBytes() }
        } finally { connection.disconnect() }
    }

    private fun view(root: View): GeckoView? = when (root) {
        is GeckoView -> root
        is ViewGroup -> (0 until root.childCount).firstNotNullOfOrNull { view(root.getChildAt(it)) }
        else -> null
    }

    /** Real trusted touch; the local error document rejects synthetic DOM click(). */
    private fun allowHttp() {
        val gecko = compose.runOnIdle { view(compose.activity.window.decorView)!! }
        val dp = gecko.resources.displayMetrics.density
        compose.waitUntil(15_000) {
            val bitmap = compose.runOnIdle { gecko.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val x = (bitmap.width - 27 * dp).toInt().coerceIn(0, bitmap.width - 1)
                val y = (bitmap.height - 48 * dp).toInt().coerceIn(0, bitmap.height - 1)
                val painted = bitmap.getPixel(x, y) == android.graphics.Color.rgb(11, 61, 46)
                if (painted) {
                    val cache = instrumentation.targetContext.cacheDir.resolve("vh-http-warning.png")
                    cache.outputStream().use { bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, it) }
                }
                bitmap.recycle(); painted
            }
        }
        val xy = IntArray(2)
        compose.runOnIdle { gecko.getLocationOnScreen(xy) }
        val x = xy[0] + gecko.width / 2f
        val y = xy[1] + gecko.height - 48 * dp
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
    }

    /** BUG-052: a private http:// request first attempts HTTPS; report what the tab ended with. */
    private fun privateRefused(tab: BrowserTab) {
        runCatching { compose.waitUntil(30_000) { tab.notice != null && !tab.loading } }
        compose.runOnIdle {
            assertEquals("url=${tab.url} loading=${tab.loading}", TabNotice.PrivateHttpBlocked, tab.notice)
        }
    }

    private fun loaded(tab: BrowserTab, run: String) {
        compose.waitUntil(25_000) { !tab.loading && tab.title == "HTTP fixture $run" }
        assertEquals(address("one", run).substringBefore("/page"), tab.url.substringBefore("/page"))
        assertFalse(tab.httpWarning)
        compose.onNodeWithTag("connection_http").assertIsDisplayed()
    }

    @Test fun normalScopeAndPrivateIsolation() {
        val first = tab()
        compose.runOnIdle { first.submit("localhost:8711/cold.html?run=httpprevious") }
        compose.waitUntil(20_000) { !first.loading && first.title.isNotBlank() }
        val previousTitle = compose.runOnIdle { app.history().entries.first { it.url.contains("run=httpprevious") }.title }
        warning(first, "one", "httpnormal")
        allowHttp(); loaded(first, "httpnormal")
        assertEquals(previousTitle, compose.runOnIdle { app.history().entries.first { it.url.contains("run=httpprevious") }.title })
        compose.runOnIdle { first.reload() }
        loaded(first, "httpnormal")
        val same = tab()
        compose.runOnIdle { same.submit(address("one", "httpsame")) }
        loaded(same, "httpsame")
        warning(tab(), "two", "httpother")
        compose.runOnIdle { app.tabs().select(first); first.submit(address("one", "httpredirect").replace("/page?", "/redirect?")) }
        val redirected = "https://two.vh-http.invalid:8716/page?run=httpredirect"
        // onLoadError publishes notice, warning and finally the failed URL. Read after
        // that UI callback completes, and await the target as well as its failure flags.
        compose.waitUntil(25_000) {
            compose.runOnIdle {
                first.httpWarning && first.notice is TabNotice.LoadFailed && first.url == redirected
            }
        }
        compose.runOnIdle {
            assertEquals("Synthetic redirect target", redirected, first.url)
            assertEquals(LoadFailure.NO_SECURE_VERSION, (first.notice as TabNotice.LoadFailed).kind)
        }
        checkpoint("httpredirect")
        val port = tab()
        compose.runOnIdle { port.submit(address("one", "httpport").replace(":8716/", ":8718/")) }
        compose.waitUntil(25_000) { port.httpWarning && port.notice is TabNotice.LoadFailed }
        checkpoint("httpport")

        val private = tab(true)
        compose.runOnIdle { private.submit(address("one", "httpprivate")) }
        privateRefused(private)
        checkpoint("httpprivate")
        assertFalse(private.httpWarning)
        compose.runOnIdle { app.tabs().close(private); owned.remove(private) }
        val fresh = tab(true)
        compose.runOnIdle { fresh.submit(address("one", "httpprivatefresh")) }
        privateRefused(fresh)
        checkpoint("httpprivatefresh")
        compose.runOnIdle { fresh.submit("localhost:8716/private-subresources?run=httpprivateembedded") }
        compose.waitUntil(20_000) { fresh.title == "Private transport fixture" && !fresh.loading }
        SystemClock.sleep(2_000)
        checkpoint("httpprivateembedded")
    }

    @Test fun dismissAndNavigateDoNotGrantAnException() {
        val current = tab()
        warning(current, "stale", "httpstale")
        assertTrue(current.httpWarning)
        compose.runOnIdle { current.dismissNotice() }
        checkpoint("httpstaledismissed")
        compose.runOnIdle { current.submit("localhost:8711/cold.html?run=httpaway") }
        compose.waitUntil(20_000) { !current.loading && current.url.contains("run=httpaway") }
        warning(tab(), "stale", "httpstaleagain")
    }

    @Test fun certificateFailureNeverOffersHttp() {
        val current = tab()
        compose.runOnIdle { current.submit("https://localhost:8717/certificate?run=httpcert") }
        compose.waitUntil(20_000) { current.notice is TabNotice.LoadFailed }
        assertEquals(LoadFailure.INSECURE_CONNECTION, (current.notice as TabNotice.LoadFailed).kind)
        assertFalse(current.httpWarning)
        checkpoint("httpcert")
    }

    @Test fun restartScope() {
        val current = tab()
        val verify = InstrumentationRegistry.getArguments().getString("vhHttpRestartStage") == "verify"
        val run = if (verify) "httprestartverify" else "httprestartprepare"
        warning(current, "restart", run)
        if (!verify) {
            allowHttp()
            compose.waitUntil(25_000) { !current.loading && current.title == "HTTP fixture $run" }
        }
    }
}
