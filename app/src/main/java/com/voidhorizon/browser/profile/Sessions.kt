package com.voidhorizon.browser.profile

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.browser.AddressInput
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.SearchProvider
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit

data class SavedTab(val url: String, val title: String)
data class SavedSession(val tabs: List<SavedTab>, val selected: Int)

/** Restores addresses only, never Gecko state, form data, permission grants or media state. */
object SessionRules {
    const val MAX_TABS = 32
    const val MAX_BYTES = 1_048_576L

    fun acceptableUrl(url: String): Boolean = url.isEmpty() ||
        (url.length <= BookmarkRules.MAX_URL &&
            (AddressInput.resolve(url, SearchProvider.NONE) as? AddressResult.Navigate)?.url == url)

    fun acceptable(session: SavedSession): Boolean = session.tabs.size in 1..MAX_TABS &&
        session.selected in session.tabs.indices && session.tabs.all { acceptableUrl(it.url) }
}

/** Versioned, bounded JSON. One worker coalesces writes; replacement is atomic on the same filesystem. */
class SessionStore(private val dir: File) {
    enum class Problem { UNREADABLE_KEPT, RECOVERY_FAILED, NEWER_VERSION, WRITE_FAILED }

    var problem: Problem? by mutableStateOf(null)
        private set
    private val file = File(dir, FILE)
    private var readOnly = false
    private val worker = Executors.newSingleThreadExecutor { task ->
        Thread(task, "VHSessionStore").apply { isDaemon = true }
    }
    private var pending: SavedSession? = null
    private var writing = false
    val restored: SavedSession? = read()

    private fun read(): SavedSession? {
        if (!file.exists()) return null
        try {
            require(file.length() <= SessionRules.MAX_BYTES)
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val version = root.getInt("version")
            if (version > VERSION) {
                readOnly = true
                problem = Problem.NEWER_VERSION
                return null
            }
            require(version == VERSION)
            val items = root.getJSONArray("tabs")
            require(items.length() in 1..SessionRules.MAX_TABS)
            val tabs = (0 until items.length()).map { i ->
                val item = items.getJSONObject(i)
                // Refuse an unexpected private marker rather than restoring private state.
                require(!item.optBoolean("private", false))
                val url = item.getString("url")
                require(SessionRules.acceptableUrl(url))
                SavedTab(url, if (url.isEmpty()) "" else BookmarkRules.cleanTitle(item.getString("title"), url))
            }
            return SavedSession(tabs, root.getInt("selected")).also { require(SessionRules.acceptable(it)) }
        } catch (_: Exception) {
            val kept = File(dir, "session-unreadable-${UUID.randomUUID()}.json")
            if (file.renameTo(kept)) {
                problem = Problem.UNREADABLE_KEPT
            } else {
                readOnly = true
                problem = Problem.RECOVERY_FAILED
            }
            return null
        }
    }

    @Synchronized
    fun save(session: SavedSession) {
        if (readOnly) return
        if (!SessionRules.acceptable(session)) {
            problem = Problem.WRITE_FAILED
            return
        }
        pending = session.copy(tabs = session.tabs.map { it.copy(title =
            if (it.url.isEmpty()) "" else BookmarkRules.cleanTitle(it.title, it.url)) })
        if (writing) return
        writing = true
        worker.execute {
            while (true) {
                val next = synchronized(this) {
                    val value = pending
                    pending = null
                    if (value == null) writing = false
                    value
                } ?: break
                write(next)
            }
        }
    }

    private fun write(session: SavedSession) {
        val temp = File(dir, "$FILE.tmp")
        try {
            check(dir.isDirectory || dir.mkdirs())
            val items = JSONArray()
            session.tabs.forEach { items.put(JSONObject().put("url", it.url).put("title", it.title)) }
            val text = JSONObject().put("version", VERSION).put("selected", session.selected).put("tabs", items).toString()
            require(text.toByteArray(Charsets.UTF_8).size <= SessionRules.MAX_BYTES)
            temp.outputStream().use { output ->
                output.write(text.toByteArray(Charsets.UTF_8))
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
    fun awaitWrites() { worker.submit {}.get(5, TimeUnit.SECONDS) }

    /** Test harness only (BUG-028): no further saves in this process; queued writes still finish. */
    @Synchronized
    fun stopSaving() {
        readOnly = true
    }

    companion object {
        const val FILE = "session.json"
        const val VERSION = 1
    }
}
