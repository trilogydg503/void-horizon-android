package com.voidhorizon.browser.engine

import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.ApplicationInfo
import android.os.Handler
import android.os.Looper
import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONObject
import com.voidhorizon.browser.shield.FilterUpdater
import com.voidhorizon.browser.shield.ShieldController
import com.voidhorizon.browser.shield.ShieldRecovery
import org.mozilla.geckoview.ContentBlocking
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoRuntime
import org.mozilla.geckoview.GeckoRuntimeSettings
import org.mozilla.geckoview.GeckoWebExecutor
import org.mozilla.geckoview.WebExtension
import org.mozilla.geckoview.WebRequest
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.InputStream
import java.util.concurrent.Executors

/** What Horizon Shield is doing right now. Shown truthfully in the UI. */
sealed interface ShieldStatus {
    data object Starting : ShieldStatus

    /** Shield's listener is attached. [ruleset] "none" means no filter lists are loaded yet. */
    data class Active(val ruleset: String, val ruleCount: Int, val lists: List<String> = emptyList()) : ShieldStatus

    data class Failed(val reason: String) : ShieldStatus
}

/**
 * Owns the single GeckoRuntime (one per process, as GeckoView requires) and
 * Horizon Shield's built-in extension. Must be created on the main thread of
 * the main process only.
 */
class BrowserEngine private constructor(
    val runtime: GeckoRuntime,
    private val debuggable: Boolean,
    context: Context,
    private val connectControls: Boolean,
    /** Third-party cookie choice (Slice 9); applied to this runtime's content-blocking settings. */
    val cookies: CookiePolicy,
    val pageDisplay: PageDisplaySettings,
    /** Appearance → Theme; also the design websites are told you prefer. */
    val appearance: AppearanceSettings,
) {
    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)

    /** Application context for per-tab helpers such as page-prompt upload copies (BUG-078). */
    val appContext: Context = context.applicationContext

    /** BUG-036: removes Gecko's stored answers to site-permission requests (see StoredSitePermissions). */
    val storedPermissions = com.voidhorizon.browser.permissions.StoredSitePermissions(runtime.storageController)

    /** False until stored site-permission answers were removed at startup; navigation waits for it. */
    var storedPermissionsCleared: Boolean by mutableStateOf(false)
        private set

    /** BUG-054: a failed check keeps navigation blocked and offers an explicit retry. */
    var storedPermissionsFailed: Boolean by mutableStateOf(false)
        private set

    val protection = ShieldController(context)

    /** In-app EasyList/EasyPrivacy updates: Shield panel, automatic while the app is open. */
    val updates = FilterUpdater(context, protection::send, saveConfiguration = protection::saveConfiguration,
        saveYouTubeAds = protection::saveYouTubeAds)

    /** Tap-only engine update check on the New Tab panel; never automatic (owner decision 2026-10-23). */
    val engineUpdate = EngineUpdateCheck(com.voidhorizon.browser.BuildConfig.GECKOVIEW_VERSION, ::fetchVersionList)
    private val reader = Executors.newSingleThreadExecutor()

    var shield: ShieldStatus by mutableStateOf(ShieldStatus.Starting)
        private set

    /** Set only by an explicit user choice after Shield failed to start. */
    var continueWithoutShield: Boolean by mutableStateOf(false)
        private set

    private val main = Handler(Looper.getMainLooper())
    private val readyListeners = mutableListOf<() -> Unit>()
    private var attempt = 0

    /**
     * Navigation may start: Shield is attached, or the user explicitly chose to continue without it,
     * and no stored site-permission answer from an earlier run can grant anything (BUG-036).
     */
    val navigationAllowed: Boolean
        get() = (shield is ShieldStatus.Active || continueWithoutShield) && storedPermissionsCleared

    fun onNavigationAllowed(listener: () -> Unit) {
        readyListeners += listener
    }

    fun removeNavigationListener(listener: () -> Unit) {
        readyListeners -= listener
    }

    fun retryShield() {
        if (shield is ShieldStatus.Active) return
        shield = ShieldStatus.Starting
        installShield()
    }

    /**
     * Mozilla's Maven version list through Gecko's own network stack: anonymous (no cookies),
     * no redirects, not cached, at most [EngineVersions.MAX_BYTES]. [done] runs on the main thread.
     * WrongConstant: GeckoView documents `flags` as a bitfield (values 1, 2, 8, ...), but its
     * @FetchFlags IntDef is not declared with flag = true.
     */
    @SuppressLint("WrongConstant")
    private fun fetchVersionList(url: String, done: (ByteArray?) -> Unit) {
        val request = WebRequest.Builder(url).method("GET").header("Accept", "application/xml")
            .cacheMode(WebRequest.CACHE_MODE_NO_STORE).build()
        GeckoWebExecutor(runtime).fetch(request, GeckoWebExecutor.FETCH_FLAGS_ANONYMOUS or GeckoWebExecutor.FETCH_FLAGS_NO_REDIRECTS)
            .accept({ response ->
                val body = response?.body
                if (response == null || response.statusCode != 200 || response.uri != url || body == null) {
                    runCatching { body?.close() }
                    done(null)
                    return@accept
                }
                response.setReadTimeoutMillis(15_000)
                reader.execute {
                    val bytes = runCatching { body.use { readBounded(it, EngineVersions.MAX_BYTES) } }.getOrNull()
                    main.post { done(bytes) }
                }
            }, { done(null) })
    }

    /** Debug instrumentation only: substitute the network answer; null restores the real fetch. */
    fun engineUpdateFetcherForTesting(fetcher: ((String, (ByteArray?) -> Unit) -> Unit)?) {
        require(debuggable) { "Engine update fault injection is debug-only" }
        engineUpdate.replaceFetcher(fetcher)
    }

    fun chooseContinueWithoutShield() {
        if (shield is ShieldStatus.Failed) {
            continueWithoutShield = true
            notifyReady()
        }
    }

    fun retryStoredPermissions() {
        if (storedPermissionsFailed) clearStoredPermissions()
    }

    private fun clearStoredPermissions(
        readPermissions: () -> GeckoResult<List<org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission>> =
            { runtime.storageController.allPermissions },
        timeoutMs: Long = 5_000L,
    ) {
        storedPermissionsCleared = false
        storedPermissionsFailed = false
        storedPermissions.clearAll(readPermissions, timeoutMs) { success ->
            storedPermissionsCleared = success
            storedPermissionsFailed = !success
            if (navigationAllowed) notifyReady()
        }
    }

    /** Instrumentation fault injection; production callers cannot supply a fake permission result. */
    fun checkStoredPermissionsForTesting(
        readPermissions: () -> GeckoResult<List<org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission>>,
        timeoutMs: Long = 5_000L,
    ) {
        require(debuggable) { "Permission fault injection is debug-only" }
        clearStoredPermissions(readPermissions, timeoutMs)
    }

    private fun installShield() {
        val thisAttempt = ++attempt
        runtime.webExtensionController.ensureBuiltIn(SHIELD_URI, SHIELD_ID).then { ext -> enabled(ext) }.accept({ ext ->
            if (ext == null) {
                fail("Shield extension did not install")
                return@accept
            }
            if (!ext.metaData.enabled) {
                fail("Shield extension is disabled by the engine (flags ${ext.metaData.disabledFlags})")
                return@accept
            }
            protection.attach(ext)
            ext.setMessageDelegate(ShieldMessages(), NATIVE_APP)
            runtime.webExtensionController.setAllowedInPrivateBrowsing(ext, true)
        }, { err ->
            fail("Shield extension failed to install: ${err?.javaClass?.simpleName ?: "unknown"}")
        })
        main.postDelayed({
            if (thisAttempt == attempt && shield is ShieldStatus.Starting) {
                fail("Shield did not start within ${START_TIMEOUT_MS / 1000} s")
            }
        }, START_TIMEOUT_MS)
    }

    /** BUG-073: clears engine-set USER/APP disabled flags on the built-in Shield (ShieldRecovery). */
    private fun enabled(ext: WebExtension?): GeckoResult<WebExtension> {
        if (ext == null) return GeckoResult.fromValue(null)
        val sources = ShieldRecovery.enableSources(ext.metaData.enabled, ext.metaData.disabledFlags)
        if (sources.isNullOrEmpty()) return GeckoResult.fromValue(ext)
        Log.w(TAG, "Shield was disabled by the engine (flags ${ext.metaData.disabledFlags}); re-enabling the built-in")
        return sources.fold(GeckoResult.fromValue(ext)) { result, source ->
            result.then { current -> runtime.webExtensionController.enable(current!!, source) }
        }
    }

    private fun fail(reason: String) {
        Log.w(TAG, "Shield failed: $reason")
        shield = ShieldStatus.Failed(reason)
    }

    private fun notifyReady() {
        val listeners = readyListeners.toList()
        listeners.forEach { it() }
    }

    private inner class ShieldMessages : WebExtension.MessageDelegate {
        override fun onConnect(port: WebExtension.Port) {
            if (connectControls) protection.connect(port, ::receive) else port.disconnect()
        }

        override fun onMessage(
            nativeApp: String,
            message: Any,
            sender: WebExtension.MessageSender,
        ): GeckoResult<Any>? {
            if (nativeApp != NATIVE_APP || sender.webExtension.id != SHIELD_ID ||
                sender.environmentType != WebExtension.MessageSender.ENV_TYPE_EXTENSION || sender.session != null) return null
            val json = message as? JSONObject ?: return null
            receive(json)
            return null
        }

        private fun receive(json: JSONObject) {
            when (json.optString("event")) {
                "READY" -> {
                    shield = ShieldStatus.Active(json.optString("ruleset", "unknown"), json.optInt("ruleCount", 0), labels(json))
                    Log.i(TAG, "Shield active ruleset=${json.optString("ruleset")} rules=${json.optInt("ruleCount")} " +
                        "youtubeAds=${json.optJSONObject("filters")?.optBoolean("youtubeAds", true)}")
                    notifyReady()
                    updates.onReady(json.optJSONObject("filters"))
                }
                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT", "SHIELD_MODE_RESULT", "YOUTUBE_ADS_RESULT" -> {
                    updates.onEvent(json)
                    // The strip and panel show the lists actually in use after any swap.
                    val active = shield as? ShieldStatus.Active
                    if (active != null && json.optInt("ruleCount", 0) > 0) {
                        shield = active.copy(ruleCount = json.optInt("ruleCount"), lists = labels(json))
                    }
                    if (json.optString("event") == "UPDATE_RESULT") {
                        Log.i(TAG, "List update outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    } else if (json.optString("event") == "REVERT_RESULT") {
                        Log.i(TAG, "List revert outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    } else if (json.optString("event") == "SHIELD_MODE_RESULT") {
                        Log.i(TAG, "Shield level outcome=${json.optString("outcome")} reason=${json.optString("reason")} " +
                            "mode=${json.optJSONObject("filters")?.optString("mode")}")
                    } else if (json.optString("event") == "YOUTUBE_ADS_RESULT") {
                        Log.i(TAG, "YouTube video ads outcome=${json.optString("outcome")} reason=${json.optString("reason")} " +
                            "youtubeAds=${json.optJSONObject("filters")?.optBoolean("youtubeAds", true)}")
                    }
                }
                "FAILED" -> fail("Shield could not initialize its rules and site settings")
                "BLOCK" -> if (debuggable && !json.optBoolean("incognito")) {
                    // Debug builds only: fixture URLs. Release builds never log page URLs.
                    Log.i(TAG, "BLOCK type=${json.optString("type")} url=${json.optString("url")}")
                }
            }
            // Background messages never invoke page or native code.
        }

        private fun labels(json: JSONObject): List<String> {
            val lists = json.optJSONArray("lists") ?: return emptyList()
            return (0 until minOf(lists.length(), 8)).mapNotNull { lists.optJSONObject(it) }
                .map { "${it.optString("title").take(100)} · ${it.optString("version").take(80)}" }
        }
    }

    companion object {
        private const val TAG = "VHEngine"

        /** Null when the stream holds more than [limit] bytes. */
        private fun readBounded(input: InputStream, limit: Int): ByteArray? {
            val out = ByteArrayOutputStream()
            val buffer = ByteArray(16 * 1024)
            while (true) {
                val read = input.read(buffer)
                if (read < 0) return out.toByteArray()
                if (out.size() + read > limit) return null
                out.write(buffer, 0, read)
            }
        }
        private const val SHIELD_URI = "resource://android/assets/shield/"
        private const val SHIELD_ID = "horizon-shield@voidhorizon.browser"
        private const val NATIVE_APP = "horizon"
        private const val START_TIMEOUT_MS = 20_000L

        fun create(context: Context, connectControlsForTesting: Boolean = true): BrowserEngine {
            val app = context.applicationContext
            val debuggable = (app.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE) != 0
            require(connectControlsForTesting || debuggable) { "Control fault injection is debug-only" }
            val cookies = CookiePolicy(app)
            val pageDisplay = PageDisplaySettings(app)
            val appearance = AppearanceSettings(app)
            val settings = appearance.applyTo(pageDisplay.applyTo(GeckoRuntimeSettings.Builder()))
                .configFilePath(writeConfig(app))
                .remoteDebuggingEnabled(false)
                .consoleOutput(false)
                .contentBlocking(
                    cookies.applyTo(
                        ContentBlocking.Settings.Builder()
                            .safeBrowsing(ContentBlocking.SafeBrowsing.NONE),
                    ).build(),
                )
                .build()
            val runtime = GeckoRuntime.create(app, settings)
            cookies.attach(runtime.settings.contentBlocking)
            pageDisplay.attach(runtime.settings)
            appearance.attach(runtime.settings)
            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies, pageDisplay, appearance).also {
                it.installShield()
                it.clearStoredPermissions()
                // No-op in debug and release; the canary build type installs its test probe.
                com.voidhorizon.browser.variant.VariantHooks.onEngine(app, it)
            }
        }

        /**
         * Writes the engine config to app-private storage. An explicit
         * configFilePath is honoured in all builds (GeckoRuntime 158). Detailed
         * network logging is disabled, including debug builds: private URLs must
         * never reach disk. UID socket sampling remains available for self-traffic.
         */
        /** Set by the test run listener before runtime creation; never enabled by production UI. */
        @Volatile var httpFixturesForTesting = false

        private fun writeConfig(context: Context): String {
            val dir = File(context.filesDir, "gecko").apply { mkdirs() }
            // Remove only the project's previous debug network logs.
            dir.listFiles { f -> f.name.startsWith("net.log") }?.forEach { it.delete() }
            val file = File(dir, "engine-config.yaml")
            val prefs = EnginePrefsAsset.load(context).toMutableList()
            if (httpFixturesForTesting && context.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE != 0) {
                prefs += EnginePref("network.dns.localDomains", "one.vh-http.invalid,two.vh-http.invalid,stale.vh-http.invalid,restart.vh-http.invalid,slow.vh-http.invalid")
            }
            file.writeText(EngineConfig.render(prefs, emptyMap()))
            return file.absolutePath
        }
    }
}
