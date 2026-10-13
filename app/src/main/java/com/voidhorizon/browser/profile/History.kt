package com.voidhorizon.browser.profile

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject
import org.mozilla.geckoview.GeckoSession.HistoryDelegate
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

/** One address the user visited in a normal tab; repeat visits update the same entry. */
data class HistoryEntry(val id: String, val url: String, val title: String, val lastVisited: Long, val visits: Int)

/** Pure history rules (JVM unit-tested). */
object HistoryRules {
    const val MAX_ENTRIES = 5_000
    const val MAX_BYTES = 4L * 1024 * 1024
    const val MAX_VISITS = 1_000_000
    const val MAX_ID = 64

    /** Bidi embedding/override/isolate controls could make a title spoof its neighbours; other controls too. */
    private val unsafeTitleChars = Regex("[\\p{Cc}\\u202A-\\u202E\\u2066-\\u2069]")

    /**
     * Records only what the engine reports as a committed top-level visit:
     * no subframes, no redirect hops that only led elsewhere, no error pages.
     */
    fun recordable(flags: Int): Boolean =
        flags and HistoryDelegate.VISIT_TOP_LEVEL != 0 &&
            flags and (HistoryDelegate.VISIT_REDIRECT_SOURCE or HistoryDelegate.VISIT_REDIRECT_SOURCE_PERMANENT or
                HistoryDelegate.VISIT_UNRECOVERABLE_ERROR) == 0

    /** The same ordinary-web-address rule as bookmarks (no .onion/.i2p, no app schemes, bounded). */
    fun acceptableUrl(url: String): Boolean = BookmarkRules.acceptableUrl(url)

    /** Page titles are untrusted: one line, no control/bidi-override characters, bounded. Empty stays empty. */
    fun cleanTitle(title: String?): String =
        title.orEmpty().replace(unsafeTitleChars, " ").replace(Regex("\\s+"), " ").trim().take(BookmarkRules.MAX_TITLE)

    /** A visit moves the address to the top (one entry per address) and counts it. */
    fun afterVisit(entries: List<HistoryEntry>, url: String, now: Long, newId: () -> String): List<HistoryEntry> {
        val old = entries.firstOrNull { it.url == url }
        val visited = old?.copy(lastVisited = maxOf(now, 0L), visits = (old.visits + 1).coerceAtMost(MAX_VISITS))
            ?: HistoryEntry(newId(), url, "", maxOf(now, 0L), 1)
        return trim(listOf(visited) + entries.filter { it.url != url })
    }

    /** Newest first, at most [MAX_ENTRIES], and small enough to save within [MAX_BYTES]. */
    fun trim(entries: List<HistoryEntry>): List<HistoryEntry> {
        var budget = MAX_BYTES - 1_024
        val kept = ArrayList<HistoryEntry>(minOf(entries.size, MAX_ENTRIES))
        for (entry in entries) {
            budget -= estimatedBytes(entry)
            if (kept.size >= MAX_ENTRIES || budget < 0) break
            kept += entry
        }
        return kept
    }

    /** Upper bound for one saved record: JSON escaping can at most double the text (e.g. "/" -> "\/"). */
    fun estimatedBytes(entry: HistoryEntry): Long =
        2L * (entry.url.toByteArray(Charsets.UTF_8).size + entry.title.toByteArray(Charsets.UTF_8).size + entry.id.length) + 96

    /** A stored record, or null when it must not be shown/kept (hostile or damaged input). */
    fun parse(item: Any?, now: Long): HistoryEntry? {
        val o = item as? JSONObject ?: return null
        val id = o.optString("id")
        val url = o.optString("url")
        val time = o.optLong("lastVisited", -1L)
        if (id.isEmpty() || id.length > MAX_ID || !acceptableUrl(url) || time < 0) return null
        // A clock that ran ahead must not pin an entry to the top forever.
        return HistoryEntry(id, url, cleanTitle(o.optString("title")), minOf(time, now),
            o.optInt("visits", 1).coerceIn(1, MAX_VISITS))
    }

    /** Loaded records: one per address (newest wins), newest first, bounded. */
    fun normalize(entries: List<HistoryEntry>): List<HistoryEntry> =
        trim(entries.sortedByDescending { it.lastVisited }.distinctBy { it.url }.distinctBy { it.id })
}

/**
 * History of normal browsing in app-private storage (`files/profile/history.json`,
 * excluded from backup and device transfer with the rest of the profile).
 *
 * Only committed top-level visits that the engine reports for normal sessions are
 * recorded (see [HistoryRules.recordable]); failed loads, downloads and subframes
 * never are. Versioned JSON; one worker coalesces writes, fsyncs and atomically
 * replaces the file. An unreadable file is kept aside (never silently deleted)
 * and history starts empty; a file from a newer app version is left untouched
 * and history stays off for this app version. [clear] really removes everything,
 * including kept-aside copies.
 */
class HistoryStore(private val dir: File, private val clock: () -> Long = System::currentTimeMillis) {

    enum class Problem { UNREADABLE_KEPT, RECOVERY_FAILED, NEWER_VERSION, WRITE_FAILED }

    /** Newest first. */
    val entries = mutableStateListOf<HistoryEntry>()

    /** Shown in the history panel; null when everything is fine. */
    var problem: Problem? by mutableStateOf(null)
        private set

    /** True when nothing may be recorded or changed (newer schema, or the damaged file could not be set aside). */
    var readOnly: Boolean by mutableStateOf(false)
        private set

    private val file = File(dir, FILE)
    private val worker = Executors.newSingleThreadExecutor { task -> Thread(task, "VHHistoryStore").apply { isDaemon = true } }
    private var pending: List<HistoryEntry>? = null
    private var purgeKept = false
    private var writing = false

    init {
        entries.addAll(read())
    }

    fun find(url: String): HistoryEntry? = entries.firstOrNull { it.url == url }

    /** A committed top-level visit of a normal session. Returns true when it was recorded. */
    fun recordVisit(url: String): Boolean {
        if (readOnly || !HistoryRules.acceptableUrl(url)) return false
        replaceAll(HistoryRules.afterVisit(entries, url, clock()) { UUID.randomUUID().toString() })
        return true
    }

    /** The page at [url] reported its title; only an existing entry is updated, a blank title never erases one. */
    fun updateTitle(url: String, title: String?) {
        if (readOnly) return
        val clean = HistoryRules.cleanTitle(title)
        val index = entries.indexOfFirst { it.url == url }
        if (clean.isEmpty() || index < 0 || entries[index].title == clean) return
        entries[index] = entries[index].copy(title = clean)
        save()
    }

    /** Deletes exactly one entry. */
    fun remove(id: String) {
        if (readOnly) return
        if (entries.removeAll { it.id == id }) save()
    }

    /** Clears all history, including copies kept aside after a damaged file. */
    fun clear() {
        if (readOnly) return
        entries.clear()
        synchronized(this) { purgeKept = true }
        save()
        if (problem == Problem.UNREADABLE_KEPT) problem = null
    }

    private fun replaceAll(next: List<HistoryEntry>) {
        entries.clear()
        entries.addAll(next)
        save()
    }

    private fun read(): List<HistoryEntry> {
        if (!file.exists()) return emptyList()
        try {
            require(file.length() <= HistoryRules.MAX_BYTES)
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val version = root.getInt("version")
            if (version > VERSION) {
                readOnly = true
                problem = Problem.NEWER_VERSION
                return emptyList()
            }
            require(version == VERSION)
            val items = root.getJSONArray("entries")
            val now = clock()
            return HistoryRules.normalize((0 until items.length()).mapNotNull { HistoryRules.parse(items.opt(it), now) })
        } catch (_: Exception) {
            // Keep the damaged file for recovery; never delete user data to "fix" it.
            if (file.renameTo(File(dir, "$KEPT_PREFIX${UUID.randomUUID()}.json"))) {
                problem = Problem.UNREADABLE_KEPT
            } else {
                readOnly = true
                problem = Problem.RECOVERY_FAILED
            }
            return emptyList()
        }
    }

    @Synchronized
    private fun save() {
        pending = entries.toList()
        if (writing) return
        writing = true
        worker.execute {
            while (true) {
                val (next, purge) = synchronized(this) {
                    val value = pending
                    val purgeNow = purgeKept
                    pending = null
                    purgeKept = false
                    if (value == null) writing = false
                    value to purgeNow
                }
                if (purge) purgeKeptCopies()
                write(next ?: break)
            }
        }
    }

    private fun purgeKeptCopies() {
        dir.listFiles { f -> f.name.startsWith(KEPT_PREFIX) && f.name.endsWith(".json") }?.forEach { it.delete() }
    }

    private fun write(snapshot: List<HistoryEntry>) {
        val temp = File(dir, "$FILE.tmp")
        try {
            check(dir.isDirectory || dir.mkdirs())
            val items = JSONArray()
            snapshot.forEach {
                items.put(JSONObject().put("id", it.id).put("url", it.url).put("title", it.title)
                    .put("lastVisited", it.lastVisited).put("visits", it.visits))
            }
            val bytes = JSONObject().put("version", VERSION).put("entries", items).toString().toByteArray(Charsets.UTF_8)
            require(bytes.size <= HistoryRules.MAX_BYTES)
            temp.outputStream().use { output ->
                output.write(bytes)
                output.fd.sync()
            }
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
            if (problem == Problem.WRITE_FAILED) problem = null
        } catch (_: Exception) {
            temp.delete()
            problem = Problem.WRITE_FAILED
        }
    }

    /** Test/diagnostic barrier only; never wait for disk on the UI thread. */
    fun awaitWrites() {
        worker.submit {}.get(5, TimeUnit.SECONDS)
    }

    companion object {
        const val FILE = "history.json"
        const val VERSION = 1
        const val KEPT_PREFIX = "history-unreadable-"
    }
}
