package com.voidhorizon.spike.webview

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.os.Message
import android.os.SystemClock
import android.util.Log
import android.view.ViewGroup
import android.view.WindowInsets
import android.webkit.CookieManager
import android.webkit.RenderProcessGoneDetail
import android.webkit.ServiceWorkerClient
import android.webkit.ServiceWorkerController
import android.webkit.WebChromeClient
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebSettings
import android.webkit.WebStorage
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.FrameLayout
import androidx.webkit.WebViewFeature
import java.io.ByteArrayInputStream

/**
 * Drives one fixture case from adb:
 *
 *   adb shell am start -n com.voidhorizon.spike.webview/.SpikeActivity \
 *       --es case cold --es run r1 [--ez sw_client false] [--ez fresh true]
 *
 * Every request the engine offers to the app is logged with tag VHSpike as
 * INTERCEPT/NAV lines. The fixture server's own log is the evidence of what
 * actually reached the network.
 */
class SpikeActivity : Activity() {

    private lateinit var container: FrameLayout
    private val webViews = mutableListOf<WebView>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        logEngineFacts()

        val case = intent.getStringExtra(EXTRA_CASE).orEmpty()
        val run = intent.getStringExtra(EXTRA_RUN).orEmpty()
        val path = SpikeRules.casePath(case)
        if (path == null || !SpikeRules.isValidRunId(run)) {
            Log.w(TAG, "REJECT case/run not allow-listed")
            finish()
            return
        }

        // Service-worker interception is process-wide and must be set before any worker starts.
        val swClient = intent.getBooleanExtra(EXTRA_SW_CLIENT, true)
        if (swClient) {
            ServiceWorkerController.getInstance().setServiceWorkerClient(object : ServiceWorkerClient() {
                override fun shouldInterceptRequest(request: WebResourceRequest): WebResourceResponse? =
                    decide("sw", request)
            })
        }
        Log.i(TAG, "CONFIG case=$case run=$run sw_client=$swClient")

        if (intent.getBooleanExtra(EXTRA_FRESH, false)) {
            // Spike sandbox only: reset this app's own fixture state between runs.
            WebStorage.getInstance().deleteAllData()
            CookieManager.getInstance().removeAllCookies(null)
            Log.i(TAG, "FRESH spike storage and cookies cleared")
        }

        container = FrameLayout(this)
        container.setOnApplyWindowInsetsListener { v, insets ->
            if (Build.VERSION.SDK_INT >= 30) {
                val bars = insets.getInsets(WindowInsets.Type.systemBars())
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            }
            insets
        }
        setContentView(container)

        val web = newWebView("main")
        container.addView(web, matchParent())
        val url = SpikeRules.fixtureUrl(path, run)
        Log.i(TAG, "SHIELD_ATTACHED view=main t=${SystemClock.elapsedRealtime()}")
        Log.i(TAG, "LOAD view=main t=${SystemClock.elapsedRealtime()} url=$url")
        web.loadUrl(url)
    }

    override fun onDestroy() {
        webViews.forEach { it.destroy() }
        webViews.clear()
        super.onDestroy()
    }

    private fun newWebView(label: String): WebView = WebView(this).apply {
        settings.javaScriptEnabled = true
        settings.allowFileAccess = false
        settings.allowContentAccess = false
        settings.mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
        settings.safeBrowsingEnabled = false
        settings.setSupportMultipleWindows(true)
        settings.javaScriptCanOpenWindowsAutomatically = true
        settings.mediaPlaybackRequiresUserGesture = true
        // Shield (the spike client) is attached here, before this view's first navigation.
        webViewClient = ShieldClient(label)
        webChromeClient = PopupChromeClient()
        webViews += this
    }

    private fun decide(source: String, request: WebResourceRequest): WebResourceResponse? {
        val url = request.url.toString()
        val blocked = SpikeRules.isBlocked(url)
        Log.i(
            TAG,
            "INTERCEPT source=$source decision=${if (blocked) "BLOCK" else "ALLOW"} " +
                "main=${request.isForMainFrame} redirect=${request.isRedirect} method=${request.method} url=$url",
        )
        if (!blocked) return null
        return WebResourceResponse(
            "text/plain",
            "utf-8",
            403,
            "Blocked by spike rules",
            mapOf("Cache-Control" to "no-store"),
            ByteArrayInputStream(ByteArray(0)),
        )
    }

    private inner class ShieldClient(private val label: String) : WebViewClient() {
        override fun shouldInterceptRequest(view: WebView, request: WebResourceRequest): WebResourceResponse? =
            decide("view:$label", request)

        override fun shouldOverrideUrlLoading(view: WebView, request: WebResourceRequest): Boolean {
            val url = request.url.toString()
            val blocked = SpikeRules.isBlocked(url)
            Log.i(
                TAG,
                "NAV view=$label decision=${if (blocked) "CANCEL" else "ALLOW"} " +
                    "main=${request.isForMainFrame} redirect=${request.isRedirect} url=$url",
            )
            return blocked
        }

        override fun onPageFinished(view: WebView, url: String) {
            Log.i(TAG, "FINISHED view=$label url=$url")
        }

        override fun onRenderProcessGone(view: WebView, detail: RenderProcessGoneDetail): Boolean {
            Log.w(TAG, "RENDERER_GONE view=$label crashed=${detail.didCrash()}")
            container.removeView(view)
            webViews.remove(view)
            view.destroy()
            return true
        }
    }

    private inner class PopupChromeClient : WebChromeClient() {
        override fun onCreateWindow(view: WebView, isDialog: Boolean, isUserGesture: Boolean, resultMsg: Message): Boolean {
            val popup = newWebView("popup${webViews.size}")
            container.addView(popup, matchParent())
            Log.i(TAG, "POPUP created gesture=$isUserGesture shield_attached=true t=${SystemClock.elapsedRealtime()}")
            (resultMsg.obj as WebView.WebViewTransport).webView = popup
            resultMsg.sendToTarget()
            return true
        }

        override fun onCloseWindow(window: WebView) {
            container.removeView(window)
            webViews.remove(window)
            window.destroy()
        }
    }

    private fun logEngineFacts() {
        val pkg = WebView.getCurrentWebViewPackage()
        Log.i(TAG, "ENGINE provider=${pkg?.packageName} version=${pkg?.versionName}")
        val features = listOf(
            WebViewFeature.MULTI_PROFILE,
            WebViewFeature.SERVICE_WORKER_BASIC_USAGE,
            WebViewFeature.SERVICE_WORKER_SHOULD_INTERCEPT_REQUEST,
            WebViewFeature.DOCUMENT_START_SCRIPT,
            WebViewFeature.WEB_MESSAGE_LISTENER,
            WebViewFeature.SAFE_BROWSING_ENABLE,
        )
        for (f in features) {
            Log.i(TAG, "FEATURE $f=${WebViewFeature.isFeatureSupported(f)}")
        }
    }

    private fun matchParent() =
        FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)

    companion object {
        private const val TAG = "VHSpike"
        const val EXTRA_CASE = "case"
        const val EXTRA_RUN = "run"
        const val EXTRA_SW_CLIENT = "sw_client"
        const val EXTRA_FRESH = "fresh"
    }
}
