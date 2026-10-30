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

/** [folderId] null = Unfiled. */
data class Bookmark(val id: String, val url: String, val title: String, val added: Long, val folderId: String? = null)

/** Slice 6a: one level of folders, as on the desktop. */
data class BookmarkFolder(val id: String, val name: String)

/** Pure bookmark rules (JVM unit-tested). */
object BookmarkRules {
    const val MAX_BOOKMARKS = 5_000
    const val MAX_TITLE = 300
    const val MAX_URL = 4_096
    const val MAX_FOLDERS = 200
    const val MAX_FOLDER_NAME = 80
    const val MAX_ID = 64
    private val unsafeNameChars = Regex("[\\p{Cc}\\p{Cf}]")

    /** Desktop rule: control/format characters become spaces, whitespace collapses; 1..80 characters, else null. */
    fun folderName(raw: String): String? {
        val name = raw.replace(unsafeNameChars, " ").replace(Regex("\\s+"), " ").trim()
        return name.takeIf { it.isNotEmpty() && it.codePointCount(0, it.length) <= MAX_FOLDER_NAME }
    }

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

    enum class FolderResult { OK, INVALID, DUPLICATE, LIMIT, READ_ONLY }

    val bookmarks = mutableStateListOf<Bookmark>()

    /** In creation order. */
    val folders = mutableStateListOf<BookmarkFolder>()

    /** Shown in the manager; null when everything is fine. */
    var problem: Problem? by mutableStateOf(null)
        private set

    private val dir = dir.apply { mkdirs() }
    private val file = File(dir, FILE)
    private var readOnly = false
    private var savingStopped = false
    /** Test-run restoration prevents late callbacks from overwriting restored owner bytes. */
    fun stopSaving() { savingStopped = true }

    /** Schema of the file on disk; the first schema-2 write keeps a copy of a schema-1 file. */
    private var diskVersion = 0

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

    fun folder(id: String?): BookmarkFolder? = id?.let { wanted -> folders.firstOrNull { it.id == wanted } }

    fun createFolder(raw: String): FolderResult {
        if (readOnly) return FolderResult.READ_ONLY
        val name = BookmarkRules.folderName(raw) ?: return FolderResult.INVALID
        if (folders.any { it.name.equals(name, ignoreCase = true) }) return FolderResult.DUPLICATE
        if (folders.size >= BookmarkRules.MAX_FOLDERS) return FolderResult.LIMIT
        folders += BookmarkFolder(UUID.randomUUID().toString(), name)
        save()
        return FolderResult.OK
    }

    fun renameFolder(id: String, raw: String): FolderResult {
        if (readOnly) return FolderResult.READ_ONLY
        val index = folders.indexOfFirst { it.id == id }
        if (index < 0) return FolderResult.INVALID
        val name = BookmarkRules.folderName(raw) ?: return FolderResult.INVALID
        if (folders.any { it.id != id && it.name.equals(name, ignoreCase = true) }) return FolderResult.DUPLICATE
        folders[index] = folders[index].copy(name = name)
        save()
        return FolderResult.OK
    }

    /** Deletes the folder only; its bookmarks move to Unfiled. */
    fun removeFolder(id: String) {
        if (readOnly || folders.none { it.id == id }) return
        folders.removeAll { it.id == id }
        for (i in bookmarks.indices) if (bookmarks[i].folderId == id) bookmarks[i] = bookmarks[i].copy(folderId = null)
        save()
    }

    /** [folderId] null moves the bookmark to Unfiled. */
    fun move(id: String, folderId: String?) {
        if (readOnly || (folderId != null && folder(folderId) == null)) return
        val index = bookmarks.indexOfFirst { it.id == id }
        if (index < 0 || bookmarks[index].folderId == folderId) return
        bookmarks[index] = bookmarks[index].copy(folderId = folderId)
        save()
    }

    private fun load() {
        if (!file.exists()) return
        try {
            val root = JSONObject(file.readText(Charsets.UTF_8))
            val version = root.getInt("version")
            diskVersion = version
            if (version > VERSION) {
                readOnly = true
                problem = Problem.NEWER_VERSION
            }
            if (version >= 2) {
                val stored = root.optJSONArray("folders") ?: JSONArray()
                for (i in 0 until stored.length()) {
                    val o = stored.optJSONObject(i) ?: continue
                    val id = o.optString("id")
                    val name = o.optString("name")
                    if (id.isEmpty() || id.length > BookmarkRules.MAX_ID || BookmarkRules.folderName(name) != name ||
                        folders.size >= BookmarkRules.MAX_FOLDERS || folders.any { it.id == id || it.name.equals(name, ignoreCase = true) }) continue
                    folders += BookmarkFolder(id, name)
                }
            }
            val items = root.getJSONArray("bookmarks")
            for (i in 0 until minOf(items.length(), BookmarkRules.MAX_BOOKMARKS)) {
                val o = items.optJSONObject(i) ?: continue
                val url = o.optString("url")
                val id = o.optString("id")
                if (id.isEmpty() || !BookmarkRules.acceptableUrl(url) || find(url) != null) continue
                // A bookmark naming a missing folder is Unfiled.
                val folderId = o.optString("folder").takeIf { it.isNotEmpty() && folder(it) != null }
                bookmarks += Bookmark(id, url, BookmarkRules.cleanTitle(o.optString("title"), url), o.optLong("added"), folderId)
            }
        } catch (e: Exception) {
            // Keep the unreadable file for recovery; never delete user data to "fix" it.
            Log.w(TAG, "bookmarks unreadable: ${e.javaClass.simpleName}")
            bookmarks.clear()
            folders.clear()
            file.renameTo(File(dir, "bookmarks-unreadable-${System.currentTimeMillis()}.json"))
            problem = Problem.UNREADABLE_KEPT
        }
    }

    /** Atomic import: reject stale previews; publish nothing until every byte is durable. */
    fun import(plan: BookmarkImport.Plan): Boolean {
        if (readOnly || savingStopped || bookmarks.toList() != plan.before || folders.toList() != plan.beforeFolders) return false
        if (!save(plan.bookmarks, plan.folders)) return false
        bookmarks.clear(); bookmarks.addAll(plan.bookmarks)
        folders.clear(); folders.addAll(plan.folders)
        return true
    }

    private fun save(saved: List<Bookmark> = bookmarks.toList(), groups: List<BookmarkFolder> = folders.toList()): Boolean {
        if (savingStopped) return false
        // Schema 1 stays in use until a folder exists, so files without folders keep their old form.
        val version = if (groups.isEmpty() && saved.all { it.folderId == null }) 1 else VERSION
        val items = JSONArray()
        for (b in saved) {
            val item = JSONObject().put("id", b.id).put("url", b.url).put("title", b.title).put("added", b.added)
            b.folderId?.let { item.put("folder", it) }
            items.put(item)
        }
        val root = JSONObject().put("version", version)
        if (version >= 2) root.put("folders", JSONArray().apply { groups.forEach { put(JSONObject().put("id", it.id).put("name", it.name)) } })
        val text = root.put("bookmarks", items).toString()
        val temp = File(dir, "$FILE.tmp")
        try {
            // The first schema-2 write keeps the schema-1 file as it was (once; never overwritten).
            val backup = File(dir, BACKUP_V1)
            if (version >= 2 && diskVersion == 1 && file.exists()) {
                if (backup.exists()) {
                    val valid = runCatching {
                        if (backup.length() > 32L * 1024 * 1024) false else {
                            val kept = JSONObject(backup.readText(Charsets.UTF_8))
                            kept.getInt("version") == 1 && kept.optJSONArray("bookmarks") != null
                        }
                    }.getOrDefault(false)
                    if (!valid) throw IOException("Invalid migration recovery copy; retained")
                } else {
                    val stagedBackup = File(dir, "$BACKUP_V1.tmp")
                    try {
                        val bytes = file.readBytes()
                        stagedBackup.outputStream().use { output -> output.write(bytes); output.fd.sync() }
                        if (!stagedBackup.readBytes().contentEquals(bytes)) throw IOException("Recovery copy mismatch")
                        Files.move(stagedBackup.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
                    } finally { stagedBackup.delete() }
                }
            }
            temp.outputStream().use { output ->
                output.write(text.toByteArray(Charsets.UTF_8))
                output.fd.sync()
            }
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
            diskVersion = version
            if (problem == Problem.WRITE_FAILED) problem = null
            return true
        } catch (e: IOException) {
            Log.w(TAG, "bookmarks not saved: ${e.javaClass.simpleName}")
            temp.delete()
            problem = Problem.WRITE_FAILED
            return false
        }
    }

    companion object {
        private const val TAG = "VHBookmarks"
        const val FILE = "bookmarks.json"
        const val VERSION = 2
        const val BACKUP_V1 = "bookmarks-v1-backup.json"
    }
}
