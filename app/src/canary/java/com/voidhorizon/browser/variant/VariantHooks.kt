package com.voidhorizon.browser.variant

import android.content.Context
import android.os.Handler
import android.os.Looper
import android.util.Log
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.engine.ShieldStatus
import org.json.JSONArray
import org.json.JSONObject
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.WebExtension

/**
 * Canary build type only (tools/canary/Invoke-YouTubeCanary.ps1). Installs the test-only
 * canary-probe extension (assets only in src/canary), which mutes YouTube media and samples
 * the player's ad state, and writes its samples and Shield's active list versions to logcat
 * (tag VHCanary). Debug and release have a no-op VariantHooks. Probe messages carry page
 * data, so only whitelisted, bounded fields are logged.
 */
internal object VariantHooks {
    private const val TAG = "VHCanary"
    private const val PROBE_URI = "resource://android/assets/canary-probe/"
    private const val PROBE_ID = "canary-probe@voidhorizon.browser"
    private const val NATIVE_APP = "canary"
    private const val LIST_WATCH_MS = 5 * 60_000L
    private val PHASES = setOf("sample", "done")
    private val HOSTS = setOf("m.youtube.com", "www.youtube.com", "consent.youtube.com")
    private val STATES = setOf("ok", "consent", "bot", "unavailable", "error")
    private val AD_ELEMENTS = setOf("overlay", "preview", "badge", "skip", "companion", "slot", "promoted")
    /** YouTube Y1: names only (canary_report.py REFUSAL_SIGNALS); page text is never logged. */
    private val REFUSAL = setOf("enforcement-element", "ad-blocker-text")
    private val VIDEO_ID = Regex("^[A-Za-z0-9_-]{11}$")
    private val LEAK = Regex("^[a-z0-9.-]{1,80}/[A-Za-z0-9_.~/-]{0,100}$")

    fun onEngine(context: Context, engine: BrowserEngine) {
        engine.runtime.webExtensionController.ensureBuiltIn(PROBE_URI, PROBE_ID).accept({ ext ->
            if (ext == null) {
                Log.e(TAG, "PROBE_FAILED install returned null")
                return@accept
            }
            ext.setMessageDelegate(Messages(), NATIVE_APP)
            Log.i(TAG, "PROBE_READY")
        }, { err -> Log.e(TAG, "PROBE_FAILED ${err?.javaClass?.simpleName ?: "unknown"}") })
        watchLists(engine)
    }

    /** Logs the active Shield lists whenever they change (bundled, then any in-app update). */
    private fun watchLists(engine: BrowserEngine) {
        val main = Handler(Looper.getMainLooper())
        val until = System.currentTimeMillis() + LIST_WATCH_MS
        var last: List<String>? = null
        val tick = object : Runnable {
            override fun run() {
                val lists = (engine.shield as? ShieldStatus.Active)?.lists
                if (lists != null && lists != last) {
                    last = lists
                    Log.i(TAG, "LISTS ${JSONArray(lists)}")
                }
                if (System.currentTimeMillis() < until) main.postDelayed(this, 2_000L)
            }
        }
        main.post(tick)
    }

    private class Messages : WebExtension.MessageDelegate {
        override fun onMessage(nativeApp: String, message: Any, sender: WebExtension.MessageSender): GeckoResult<Any>? {
            if (nativeApp != NATIVE_APP || sender.webExtension.id != PROBE_ID ||
                sender.environmentType != WebExtension.MessageSender.ENV_TYPE_EXTENSION) return null
            val json = message as? JSONObject ?: return null
            sanitize(json)?.let { Log.i(TAG, "SAMPLE $it") }
            return null
        }
    }

    /** A new object with known keys and bounded values only; null when the sample is unusable. */
    internal fun sanitize(input: JSONObject): JSONObject? {
        val phase = input.optString("phase")
        val host = input.optString("host")
        if (phase !in PHASES || host !in HOSTS) return null
        val out = JSONObject()
            .put("phase", phase)
            .put("host", host)
            .put("t", input.optLong("t", -1L).coerceIn(-1L, 600_000L))
            .put("ad", input.optBoolean("ad", false))
            .put("state", input.optString("state").takeIf { it in STATES } ?: "error")
        // Where the player's play button is on the screen (device px), for the script's tap.
        input.optJSONArray("tap")?.takeIf { it.length() == 2 }?.let { tap ->
            val x = tap.optInt(0, -1)
            val y = tap.optInt(1, -1)
            if (x in 0..10_000 && y in 0..10_000) out.put("tap", JSONArray().put(x).put(y))
        }
        input.optString("v").takeIf { VIDEO_ID.matches(it) }?.let { out.put("v", it) }
        out.put("adEls", JSONArray(strings(input.optJSONArray("adEls"), 8).filter { it in AD_ELEMENTS }))
        out.put("leaks", JSONArray(strings(input.optJSONArray("leaks"), 10).filter { LEAK.matches(it) }))
        out.put("refusal", JSONArray(strings(input.optJSONArray("refusal"), 4).filter { it in REFUSAL }.distinct()))
        if (input.has("pos")) {
            out.put("pos", finite(input.optDouble("pos")))
                .put("dur", finite(input.optDouble("dur")))
                .put("paused", input.optBoolean("paused", true))
                .put("muted", input.optBoolean("muted", false))
                .put("ended", input.optBoolean("ended", false))
                .put("rs", input.optInt("rs", 0).coerceIn(0, 4))
        }
        return out
    }

    private fun strings(array: JSONArray?, max: Int): List<String> =
        if (array == null) emptyList() else (0 until minOf(array.length(), max)).mapNotNull { array.opt(it) as? String }

    private fun finite(value: Double): Double = if (value.isFinite()) value.coerceIn(-1.0, 86_400.0) else -1.0
}
