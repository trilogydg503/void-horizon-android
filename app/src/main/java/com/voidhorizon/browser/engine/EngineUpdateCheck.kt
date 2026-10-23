package com.voidhorizon.browser.engine

import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/**
 * Owner decision 2026-10-23: a check for a newer GeckoView engine, only when the user taps it.
 * One anonymous request for Mozilla's public Maven version list; never automatic, never on
 * startup, no cookies or browsing data. The engine ships inside the APK, so the result can only
 * say that a new VOID HORIZON build is needed; nothing is downloaded or installed.
 */
object EngineVersions {
    const val METADATA_URL = "https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/maven-metadata.xml"
    const val MAX_BYTES = 256 * 1024
    private const val MAX_VERSIONS = 5_000

    /** GeckoView release versions are major.minor.buildid (14-digit build timestamp). */
    data class Version(val major: Int, val minor: Int, val build: Long) : Comparable<Version> {
        override fun compareTo(other: Version) = compareValuesBy(this, other, Version::major, Version::minor, Version::build)
    }

    private val VERSION = Regex("""(\d{1,4})\.(\d{1,4})\.(\d{14})""")
    private val ENTRY = Regex("""<version>([^<]{1,40})</version>""")

    fun parse(text: String): Version? = VERSION.matchEntire(text)?.destructured?.let { (major, minor, build) ->
        Version(major.toInt(), minor.toInt(), build.toLong())
    }

    /**
     * The newest listed release version, compared numerically (the file's own order is
     * lexicographic). Null unless the document is the expected artifact's metadata.
     */
    fun newest(metadata: String): String? {
        if (metadata.length > MAX_BYTES || "<!DOCTYPE" in metadata || "<!ENTITY" in metadata) return null
        if ("<groupId>org.mozilla.geckoview</groupId>" !in metadata ||
            "<artifactId>geckoview-arm64-v8a</artifactId>" !in metadata) return null
        val versions = ENTRY.findAll(metadata).mapNotNull { match ->
            parse(match.groupValues[1])?.let { it to match.groupValues[1] }
        }.take(MAX_VERSIONS + 1).toList()
        if (versions.isEmpty() || versions.size > MAX_VERSIONS) return null
        return versions.maxBy { it.first }.second
    }

    fun evaluate(installed: String, body: ByteArray?): EngineUpdateState {
        val mine = parse(installed) ?: return EngineUpdateState.Failed
        if (body == null || body.size > MAX_BYTES) return EngineUpdateState.Failed
        val latest = newest(body.toString(Charsets.UTF_8)) ?: return EngineUpdateState.Failed
        return if (parse(latest)!! > mine) EngineUpdateState.Available(latest) else EngineUpdateState.UpToDate
    }
}

sealed interface EngineUpdateState {
    data object Idle : EngineUpdateState
    data object Checking : EngineUpdateState
    data object UpToDate : EngineUpdateState
    data class Available(val version: String) : EngineUpdateState
    data object Failed : EngineUpdateState
}

/** [fetch] delivers the bounded response body (or null on any failure) on the main thread. */
class EngineUpdateCheck(
    val installed: String,
    private var fetch: (url: String, done: (ByteArray?) -> Unit) -> Unit,
) {
    var state: EngineUpdateState by mutableStateOf(EngineUpdateState.Idle)
        private set

    private val main = Handler(Looper.getMainLooper())
    private val network = fetch
    private var attempt = 0

    /** User tap only. A late answer from an earlier attempt or after the timeout is ignored. */
    fun check() {
        if (state == EngineUpdateState.Checking) return
        val thisAttempt = ++attempt
        state = EngineUpdateState.Checking
        main.postDelayed({
            if (thisAttempt == attempt && state == EngineUpdateState.Checking) state = EngineUpdateState.Failed
        }, TIMEOUT_MS)
        try {
            fetch(EngineVersions.METADATA_URL) { body ->
                if (thisAttempt == attempt && state == EngineUpdateState.Checking) state = EngineVersions.evaluate(installed, body)
            }
        } catch (_: Exception) {
            state = EngineUpdateState.Failed
        }
    }

    /** Instrumentation only (the caller enforces debug builds); null restores the real network fetch. */
    internal fun replaceFetcher(fetcher: ((String, (ByteArray?) -> Unit) -> Unit)?) {
        attempt++ // an in-flight answer from the previous fetcher is ignored
        fetch = fetcher ?: network
        state = EngineUpdateState.Idle
    }

    companion object {
        const val TIMEOUT_MS = 20_000L
    }
}
