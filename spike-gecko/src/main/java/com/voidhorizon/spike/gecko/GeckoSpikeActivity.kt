package com.voidhorizon.spike.gecko

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.util.Log
import android.view.ViewGroup
import android.view.WindowInsets
import android.widget.FrameLayout
import org.json.JSONObject
import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.ContentBlocking
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoRuntime
import org.mozilla.geckoview.GeckoRuntimeSettings
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSessionSettings
import org.mozilla.geckoview.GeckoView
import org.mozilla.geckoview.StorageController
import org.mozilla.geckoview.WebExtension
import java.io.File

/**
 * Drives one fixture case from adb:
 *
 *   adb shell am start -n com.voidhorizon.spike.gecko/.GeckoSpikeActivity \
 *       --es case cold --es run g1 [--es gate ready|installed|none] [--ez private true] [--ez fresh true]
 *
 * Blocking is done by the built-in WebExtension in assets/shield/. Its
 * decisions arrive here as native messages and are logged (tag VHSpike) in the
 * same INTERCEPT format as :spike-webview. The fixture server's own log is
 * the evidence of what reached the network.
 */
class GeckoSpikeActivity : Activity() {

    private lateinit var container: FrameLayout
    private val sessions = mutableListOf<GeckoSession>()
    private val main = Handler(Looper.getMainLooper())

    private var url = ""
    private var gate = "ready"
    private var privateMode = false
    private var fresh = false
    private var loadStarted = false
    private var extensionReady = false
    private var privateAllowed = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val case = intent.getStringExtra(EXTRA_CASE).orEmpty()
        val run = intent.getStringExtra(EXTRA_RUN).orEmpty()
        gate = intent.getStringExtra(EXTRA_GATE) ?: "ready"
        val path = SpikeCases.casePath(case)
        if (path == null || !SpikeCases.isValidRunId(run) || gate !in SpikeCases.GATES) {
            Log.w(TAG, "REJECT case/run/gate not allow-listed")
            finish()
            return
        }
        privateMode = intent.getBooleanExtra(EXTRA_PRIVATE, false)
        fresh = intent.getBooleanExtra(EXTRA_FRESH, false)
        url = SpikeCases.fixtureUrl(path, run)
        privateAllowed = !privateMode

        if (sharedRuntime == null) {
            // Per-run network log: drop the previous run's file before Gecko opens a new one.
            filesDir.listFiles { f -> f.name.startsWith("gecko-net.log") }?.forEach { it.delete() }
            if (intent.getBooleanExtra(EXTRA_RESET_PROFILE, false)) {
                // Spike sandbox only: delete this spike app's own Gecko profile.
                val deleted = File(filesDir, "mozilla").deleteRecursively()
                Log.i(TAG, "RESET_PROFILE spike gecko profile deleted=$deleted")
            }
        }
        val rt = runtime(this)
        Log.i(TAG, "ENGINE gecko=${org.mozilla.geckoview.BuildConfig.MOZILLA_VERSION}")
        Log.i(TAG, "CONFIG case=$case run=$run gate=$gate private=$privateMode fresh=$fresh t=${now()}")

        container = FrameLayout(this)
        container.setOnApplyWindowInsetsListener { v, insets ->
            if (Build.VERSION.SDK_INT >= 30) {
                val bars = insets.getInsets(WindowInsets.Type.systemBars())
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            }
            insets
        }
        setContentView(container)

        val session = newSession("main")
        val view = GeckoView(this)
        container.addView(view, matchParent())
        session.open(rt)
        view.setSession(session)

        rt.webExtensionController.ensureBuiltIn(SHIELD_URI, SHIELD_ID).accept({ ext ->
            if (ext == null) {
                Log.e(TAG, "SHIELD_INSTALL returned null")
                return@accept
            }
            ext.setMessageDelegate(ShieldMessages(), NATIVE_APP)
            Log.i(TAG, "SHIELD_INSTALLED t=${now()}")
            if (privateMode) {
                rt.webExtensionController.setAllowedInPrivateBrowsing(ext, true).accept({
                    Log.i(TAG, "SHIELD_PRIVATE_ALLOWED t=${now()}")
                    privateAllowed = true
                    maybeLoad()
                }, { err -> Log.e(TAG, "SHIELD_PRIVATE_FAILED $err") })
            }
            if (gate == "installed") startLoad("installed") else maybeLoad()
        }, { err -> Log.e(TAG, "SHIELD_INSTALL_FAILED $err") })

        if (gate == "none") startLoad("none")
        if (gate == "ready") {
            main.postDelayed({
                if (!loadStarted) Log.e(TAG, "READY_TIMEOUT no load started; Shield never reported ready")
            }, READY_TIMEOUT_MS)
        }
    }

    override fun onDestroy() {
        main.removeCallbacksAndMessages(null)
        sessions.forEach { it.close() }
        sessions.clear()
        super.onDestroy()
    }

    private fun maybeLoad() {
        if (gate == "ready" && extensionReady && privateAllowed) startLoad("ready")
    }

    private fun startLoad(reason: String) {
        if (loadStarted) return
        loadStarted = true
        val go = {
            Log.i(TAG, "LOAD view=main gate=$reason t=${now()} url=$url")
            sessions.first().loadUri(url)
        }
        if (fresh) {
            runtime(this).storageController.clearData(StorageController.ClearFlags.ALL).accept({
                Log.i(TAG, "FRESH spike storage cleared")
                go()
            }, { err -> Log.e(TAG, "FRESH failed $err"); go() })
        } else {
            go()
        }
    }

    private fun newSession(label: String): GeckoSession {
        val session = GeckoSession(
            GeckoSessionSettings.Builder().usePrivateMode(privateMode).build(),
        )
        session.navigationDelegate = Navigation(label)
        session.progressDelegate = object : GeckoSession.ProgressDelegate {
            override fun onPageStop(session: GeckoSession, success: Boolean) {
                Log.i(TAG, "FINISHED view=$label success=$success")
            }
        }
        session.contentDelegate = object : GeckoSession.ContentDelegate {
            override fun onCrash(session: GeckoSession) {
                Log.w(TAG, "RENDERER_GONE view=$label crashed=true")
            }

            override fun onKill(session: GeckoSession) {
                Log.w(TAG, "RENDERER_GONE view=$label crashed=false")
            }
        }
        sessions += session
        return session
    }

    private inner class Navigation(private val label: String) : GeckoSession.NavigationDelegate {
        override fun onLoadRequest(
            session: GeckoSession,
            request: GeckoSession.NavigationDelegate.LoadRequest,
        ): GeckoResult<AllowOrDeny>? {
            Log.i(TAG, "NAV view=$label decision=ENGINE redirect=${request.isRedirect} url=${request.uri}")
            return null
        }

        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {
            // The extension applies runtime-wide, so Shield covers the popup before it navigates.
            val popup = newSession("popup${sessions.size}")
            val view = GeckoView(this@GeckoSpikeActivity)
            container.addView(view, matchParent())
            view.setSession(popup)
            Log.i(TAG, "POPUP created shield_runtime_wide=true t=${now()} uri=$uri")
            return GeckoResult.fromValue(popup)
        }
    }

    private inner class ShieldMessages : WebExtension.MessageDelegate {
        override fun onMessage(
            nativeApp: String,
            message: Any,
            sender: WebExtension.MessageSender,
        ): GeckoResult<Any>? {
            val json = message as? JSONObject ?: return null
            when (json.optString("event")) {
                "READY" -> {
                    Log.i(TAG, "SHIELD_READY t=${now()}")
                    extensionReady = true
                    maybeLoad()
                }
                "INTERCEPT" -> Log.i(
                    TAG,
                    "INTERCEPT source=ext type=${json.optString("type")} decision=${json.optString("decision")} " +
                        "private=${json.optBoolean("incognito")} url=${json.optString("url")}",
                )
            }
            return null
        }
    }

    private fun matchParent() =
        FrameLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT)

    private fun now() = SystemClock.elapsedRealtime()

    companion object {
        private const val TAG = "VHSpike"
        private const val SHIELD_URI = "resource://android/assets/shield/"
        private const val SHIELD_ID = "shield-spike@voidhorizon.invalid"
        private const val NATIVE_APP = "vhspike"
        private const val READY_TIMEOUT_MS = 15_000L
        const val EXTRA_CASE = "case"
        const val EXTRA_RUN = "run"
        const val EXTRA_GATE = "gate"
        const val EXTRA_PRIVATE = "private"
        const val EXTRA_FRESH = "fresh"
        const val EXTRA_RESET_PROFILE = "reset_profile"

        private var sharedRuntime: GeckoRuntime? = null

        /** One GeckoRuntime per process, as GeckoView requires. */
        fun runtime(activity: Activity): GeckoRuntime {
            sharedRuntime?.let { return it }
            val settings = GeckoRuntimeSettings.Builder()
                .configFilePath(writeConfig(activity))
                .remoteDebuggingEnabled(false)
                .consoleOutput(false)
                .contentBlocking(
                    ContentBlocking.Settings.Builder()
                        .safeBrowsing(ContentBlocking.SafeBrowsing.NONE)
                        .build(),
                )
                .build()
            return GeckoRuntime.create(activity.applicationContext, settings).also { sharedRuntime = it }
        }

        /**
         * Gecko prefs that switch off self-initiated services, plus DNS/HTTP
         * logging to the app's private files so any host Gecko contacts on its
         * own is visible. Spike only.
         */
        private fun writeConfig(activity: Activity): String {
            val logFile = File(activity.filesDir, "gecko-net.log").absolutePath
            val yaml = buildString {
                appendLine("env:")
                appendLine("  MOZ_LOG: \"timestamp,sync,nsHostResolver:5,nsHttp:3\"")
                appendLine("  MOZ_LOG_FILE: \"$logFile\"")
                appendLine("prefs:")
                for ((k, v) in PRIVACY_PREFS) appendLine("  $k: $v")
            }
            val file = File(activity.filesDir, "geckoview-config.yaml")
            file.writeText(yaml)
            return file.absolutePath
        }

        private val PRIVACY_PREFS = listOf(
            "network.captive-portal-service.enabled" to "false",
            "network.connectivity-service.enabled" to "false",
            "toolkit.telemetry.enabled" to "false",
            "datareporting.healthreport.uploadEnabled" to "false",
            "extensions.update.enabled" to "false",
            "extensions.getAddons.cache.enabled" to "false",
            "network.dns.disablePrefetch" to "true",
            "network.prefetch-next" to "false",
            "network.predictor.enabled" to "false",
            "dom.push.connection.enabled" to "false",
            "browser.safebrowsing.malware.enabled" to "false",
            "browser.safebrowsing.phishing.enabled" to "false",
            "browser.safebrowsing.downloads.enabled" to "false",
            "browser.safebrowsing.blockedURIs.enabled" to "false",
            // Owner policy: Safe Browsing off by default (GAP-GK-2). Tracker-list updates stay on.
            "browser.safebrowsing.provider.google5.enabled" to "false",
            "browser.safebrowsing.features.malware.update" to "false",
            "browser.safebrowsing.features.phishing.update" to "false",
            "browser.safebrowsing.features.harmfuladdon.update" to "false",
            "browser.safebrowsing.downloads.remote.enabled" to "false",
            // Owner policy item 1: add-on settings + password recipes syncs off.
            // extensions.blocklist.enabled stays on: it also gates the GPU blocklist (GAP-GK-4).
            "extensions.remoteSettings.disabled" to "true",
            "signon.recipes.remoteRecipes.enabled" to "false",
            // Test-only: allow /popup-auto.html to open its popup without a tap.
            "dom.disable_open_during_load" to "false",
        )
    }
}
