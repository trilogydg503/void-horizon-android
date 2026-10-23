"""Tap-only GeckoView engine update check on the New Tab panel (owner decision 2026-10-23)."""
from patch_support import apply

apply([
    ("app/build.gradle.kts", [
        ('''        versionName = "0.1.0"
''', '''        versionName = "0.1.0"
        // The bundled engine version, compared by the tap-only engine update check.
        buildConfigField("String", "GECKOVIEW_VERSION", "\\"${libs.versions.geckoview.get()}\\"")
'''),
        ('''        compose = true
''', '''        compose = true
        buildConfig = true
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('''import org.mozilla.geckoview.GeckoRuntimeSettings
import org.mozilla.geckoview.WebExtension
import java.io.File
''', '''import org.mozilla.geckoview.GeckoRuntimeSettings
import org.mozilla.geckoview.GeckoWebExecutor
import org.mozilla.geckoview.WebExtension
import org.mozilla.geckoview.WebRequest
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.InputStream
import java.util.concurrent.Executors
'''),
        ('''    val updates = FilterUpdater(context, protection::send)
''', '''    val updates = FilterUpdater(context, protection::send)

    /** Tap-only engine update check on the New Tab panel; never automatic (owner decision 2026-10-23). */
    val engineUpdate = EngineUpdateCheck(com.voidhorizon.browser.BuildConfig.GECKOVIEW_VERSION, ::fetchVersionList)
    private val reader = Executors.newSingleThreadExecutor()
'''),
        ('''    fun chooseContinueWithoutShield() {
''', '''    /**
     * Mozilla's Maven version list through Gecko's own network stack: anonymous (no cookies),
     * no redirects, not cached, at most [EngineVersions.MAX_BYTES]. [done] runs on the main thread.
     */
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

    /** Debug instrumentation only: substitute the network answer. */
    fun engineUpdateFetcherForTesting(fetcher: (String, (ByteArray?) -> Unit) -> Unit) {
        require(debuggable) { "Engine update fault injection is debug-only" }
        engineUpdate.replaceFetcher(fetcher)
    }

    fun chooseContinueWithoutShield() {
'''),
        ('''    companion object {
        private const val TAG = "VHEngine"
''', '''    companion object {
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
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''                        NewTabPanel(versionName)
''', '''                        NewTabPanel(versionName, engine.engineUpdate) { tab.submit(MOZILLA_ADVISORIES) }
'''),
        ('''private fun NewTabPanel(versionName: String) {
''', '''private fun NewTabPanel(
    versionName: String,
    engineUpdate: com.voidhorizon.browser.engine.EngineUpdateCheck,
    openAdvisories: () -> Unit,
) {
'''),
        ('''        TextButton(onClick = { licences = true }, modifier = Modifier.testTag("licences_open")) {
            Text(stringResource(R.string.licences_open))
        }
''', '''        TextButton(onClick = { licences = true }, modifier = Modifier.testTag("licences_open")) {
            Text(stringResource(R.string.licences_open))
        }
        EngineUpdateSection(engineUpdate, openAdvisories)
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="version_label">Version %1$s</string>
''', '''    <string name="version_label">Version %1$s</string>
    <string name="engine_version_label">Engine: GeckoView %1$s</string>
    <string name="engine_update_check">Check for engine update</string>
    <string name="engine_update_checking">Asking maven.mozilla.org for GeckoView versions…</string>
    <string name="engine_update_current">The engine is up to date.</string>
    <string name="engine_update_available">Newer engine available: GeckoView %1$s. The engine ships inside VOID HORIZON, so it updates with a new VOID HORIZON build installed over this one.</string>
    <string name="engine_update_failed">Could not check for an engine update. Nothing changed; try again later.</string>
    <string name="engine_update_disclosure">Only when you tap: one request to maven.mozilla.org for GeckoView\\'s public version list. No cookies or browsing data are sent; Mozilla sees your IP address.</string>
    <string name="engine_update_advisories">Mozilla security advisories</string>
'''),
    ]),
])
