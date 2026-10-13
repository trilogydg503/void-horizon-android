package com.voidhorizon.browser.profile

import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.browser.AddressInput
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.SearchProvider
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.IOException
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.UUID

data class Bookmark(val id: String, val url: String, val title: String, val added: Long)

/** Pure bookmark rules (JVM unit-tested). */
object BookmarkRules {
    const val MAX_BOOKMARKS = 5_000
    const val MAX_TITLE = 300
    const val MAX_URL = 4_096

    /** Only ordinary web addresses: http(s) that the navigation policy allows (no .onion/.i2p, no app schemes). */
    fun acceptableUrl(url: String): Boolean {
        if (url.isEmpty() || url.length > MAX_URL) return false
        val scheme = url.substringBefore(':', missingDelimiterValue = "").lowercase()
        return (scheme == "http" || scheme == "https") &&
            AddressInput.resolve(url, SearchProvider.NONE) is AddressResult.Navigate
    }

    /** Page titles are untrusted: one line, bounded; the address stands in for an empty title. */
    fun cleanTitle(title: String?, url: String): String =
        title.orEmpty().replace(Regex("\\s+"), " ").trim().take(MAX_TITLE).ifEmpty { url.take(MAX_TITLE) }
}

/**
 * Bookmarks of normal browsing, in app-private storage (excluded from backup with
 * the rest of the profile). Versioned JSON, written atomically. An unreadable file
 * is kept aside, never deleted, and the store starts empty; a file written by a
 * newer app version is shown read-only and never overwritten.
 */
class BookmarkStore(dir: File) {

    enum class Problem { UNREADABLE_KEPT, NEWER_VERSION, WRITE_FAILED }

    val bookmarks = mutableStateListOf<Bookmark>()

    /** Shown in the manager; null when everything is fine. */
    var problem: Problem? by mutableStateOf(null)
        private set

    private val dir = dir.apply { mkdirs() }
    private val file = File(dir, FILE)
    private var readOnly = false

    init {
        load()
    }

    fun find(url: String): Bookmark? = bookmarks.firstOrNull { it.url == url }

    /** Adds [url] (or returns the existing bookmark for it); null when refused. */
    fun add(url: String, title: String?): Bookmark? {
        if (readOnly || !BookmarkRules.acceptableUrl(url)) return null
        find(url)?.let { return it }
        if (bookmarks.size >= BookmarkRules.MAX_BOOKMARKS) return null
        val bookmark = Bookmark(UUID.randomUUID().toString(), url, BookmarkRules.cleanTitle(title, url), System.currentTimeMillis())
        bookmarks.add(0, bookmark)
        save()
        return bookmark
    }

    fun remove(id: String) {
        if (readOnly) return
        if (bookmarks.removeAll { it.id == id }) save()
    }

    fun rename(id: String, title: String) {
        if (readOnly) return
        val index = bookmarks.indexOfFirst { it.id == id }
        if (index < 0) return
        val old = bookmarks[index]
        bookmarks[index] = old.copy(title = BookmarkRules.cleanTitle(title, old.url))
        save()
    }

    private fun load() {
        if (!file.exists()) return
        try {
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val version = root.getInt("version")
            if (version > VERSION) {
                readOnly = true
                problem = Problem.NEWER_VERSION
            }
            val items = root.getJSONArray("bookmarks")
            for (i in 0 until minOf(items.length(), BookmarkRules.MAX_BOOKMARKS)) {
                val o = items.optJSONObject(i) ?: continue
                val url = o.optString("url")
                val id = o.optString("id")
                if (id.isEmpty() || !BookmarkRules.acceptableUrl(url) || find(url) != null) continue
                bookmarks += Bookmark(id, url, BookmarkRules.cleanTitle(o.optString("title"), url), o.optLong("added"))
            }
        } catch (e: Exception) {
            // Keep the unreadable file for recovery; never delete user data to "fix" it.
            Log.w(TAG, "bookmarks unreadable: ${e.javaClass.simpleName}")
            bookmarks.clear()
            file.renameTo(File(dir, "bookmarks-unreadable-${System.currentTimeMillis()}.json"))
            problem = Problem.UNREADABLE_KEPT
        }
    }

    private fun save() {
        val items = JSONArray()
        for (b in bookmarks) {
            items.put(JSONObject().put("id", b.id).put("url", b.url).put("title", b.title).put("added", b.added))
        }
        val text = JSONObject().put("version", VERSION).put("bookmarks", items).toString()
        val temp = File(dir, "$FILE.tmp")
        try {
            temp.writeText(text, Charsets.UTF_8)
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
            if (problem == Problem.WRITE_FAILED) problem = null
        } catch (e: IOException) {
            Log.w(TAG, "bookmarks not saved: ${e.javaClass.simpleName}")
            temp.delete()
            problem = Problem.WRITE_FAILED
        }
    }

    companion object {
        private const val TAG = "VHBookmarks"
        const val FILE = "bookmarks.json"
        const val VERSION = 1
    }
}
