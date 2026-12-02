package com.voidhorizon.browser.browser

import android.os.Handler
import android.os.Looper
import android.util.Log
import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSessionSettings
import org.mozilla.geckoview.WebRequestError

/**
 * BUG-115: refusing a private tab's new window (onLoadRequest deny, or onNewSession null) keeps Gecko's
 * private context alive after the last private tab closes (GeckoView 161), so that session's cookies and
 * storage survive until the process ends. A private tab therefore gives a refused window this hidden
 * throwaway session instead: never shown or listed as a tab, every navigation and window denied, closed
 * as soon as it has started (or after [CLOSE_AFTER_MS]).
 *
 * Only for targets that cannot reach the network from it: other schemes (`intent:`, `market:` …; nothing
 * is ever launched) and `.onion`/`.i2p`, whose first request Horizon Shield cancels in a fresh window
 * before any lookup (background.js). The caller decides; Gecko loads the target itself.
 */
internal class RefusedWindow private constructor() {
    private val main = Handler(Looper.getMainLooper())
    private var closed = false
    private var started = false
    val session = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(true).build())

    init {
        session.navigationDelegate = object : GeckoSession.NavigationDelegate {
            override fun onLoadRequest(session: GeckoSession, request: GeckoSession.NavigationDelegate.LoadRequest):
                GeckoResult<AllowOrDeny> = GeckoResult.deny().also { closeSoon() }

            override fun onSubframeLoadRequest(session: GeckoSession, request: GeckoSession.NavigationDelegate.LoadRequest):
                GeckoResult<AllowOrDeny> = GeckoResult.deny()

            // Its content never runs a page, so this is not expected; refusing here is the old behaviour.
            override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? = null

            override fun onLoadError(session: GeckoSession, uri: String?, error: WebRequestError): GeckoResult<String>? {
                // Evidence without the address: Shield's cancel vs. a lookup (ERROR_UNKNOWN_HOST would mean one ran).
                Log.i(TAG, "refused window load ended: category=${error.category} code=0x${Integer.toHexString(error.code)}")
                closeSoon()
                return null
            }
        }
        session.progressDelegate = object : GeckoSession.ProgressDelegate {
            override fun onPageStart(session: GeckoSession, url: String) {
                if (url != "about:blank") started = true // the window's initial document is about:blank
            }
            override fun onPageStop(session: GeckoSession, success: Boolean) {
                if (started) closeSoon()
            }
        }
        // Gecko sets the window up before it loads anything; closing only after an event from it (or this
        // delay) never races that setup, which would turn the window back into a refusal.
        main.postDelayed(::close, CLOSE_AFTER_MS)
    }

    private fun closeSoon() {
        main.post(::close)
    }

    private fun close() {
        if (closed) return
        closed = true
        main.removeCallbacksAndMessages(null)
        if (session.isOpen) session.close()
    }

    companion object {
        const val CLOSE_AFTER_MS = 3_000L
        private const val TAG = "VHRefusedWindow"

        /** A fresh, unopened session for GeckoView to open as the refused window. Main thread. */
        fun create(): GeckoSession = RefusedWindow().session
    }
}
