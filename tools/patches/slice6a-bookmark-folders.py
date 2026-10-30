"""Slice 6a: one level of bookmark folders (plus Unfiled), schema 1 -> 2 with a kept v1 backup,
and HTML export through the Android file picker (desktop parity)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt", [
        ('''data class Bookmark(val id: String, val url: String, val title: String, val added: Long)
''', '''/** [folderId] null = Unfiled. */
data class Bookmark(val id: String, val url: String, val title: String, val added: Long, val folderId: String? = null)

/** Slice 6a: one level of folders, as on the desktop. */
data class BookmarkFolder(val id: String, val name: String)
'''),
        ('''    const val MAX_URL = 4_096
''', '''    const val MAX_URL = 4_096
    const val MAX_FOLDERS = 200
    const val MAX_FOLDER_NAME = 80
    const val MAX_ID = 64
    private val unsafeNameChars = Regex("[\\\\p{Cc}\\\\p{Cf}]")

    /** Desktop rule: control/format characters become spaces, whitespace collapses; 1..80 characters, else null. */
    fun folderName(raw: String): String? {
        val name = raw.replace(unsafeNameChars, " ").replace(Regex("\\\\s+"), " ").trim()
        return name.takeIf { it.isNotEmpty() && it.codePointCount(0, it.length) <= MAX_FOLDER_NAME }
    }
'''),
        ('''    enum class Problem { UNREADABLE_KEPT, NEWER_VERSION, WRITE_FAILED }

    val bookmarks = mutableStateListOf<Bookmark>()
''', '''    enum class Problem { UNREADABLE_KEPT, NEWER_VERSION, WRITE_FAILED }

    enum class FolderResult { OK, INVALID, DUPLICATE, LIMIT, READ_ONLY }

    val bookmarks = mutableStateListOf<Bookmark>()

    /** In creation order. */
    val folders = mutableStateListOf<BookmarkFolder>()
'''),
        ('''    private var readOnly = false
''', '''    private var readOnly = false

    /** Schema of the file on disk; the first schema-2 write keeps a copy of a schema-1 file. */
    private var diskVersion = 0
'''),
        ('''    fun rename(id: String, title: String) {
        if (readOnly) return
        val index = bookmarks.indexOfFirst { it.id == id }
        if (index < 0) return
        val old = bookmarks[index]
        bookmarks[index] = old.copy(title = BookmarkRules.cleanTitle(title, old.url))
        save()
    }
''', '''    fun rename(id: String, title: String) {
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
'''),
        ('''            val root = JSONObject(file.readText(Charsets.UTF_8))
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
            }''', '''            val root = JSONObject(file.readText(Charsets.UTF_8))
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
            }'''),
        ('''            Log.w(TAG, "bookmarks unreadable: ${e.javaClass.simpleName}")
            bookmarks.clear()
''', '''            Log.w(TAG, "bookmarks unreadable: ${e.javaClass.simpleName}")
            bookmarks.clear()
            folders.clear()
'''),
        ('''    private fun save() {
        val items = JSONArray()
        for (b in bookmarks) {
            items.put(JSONObject().put("id", b.id).put("url", b.url).put("title", b.title).put("added", b.added))
        }
        val text = JSONObject().put("version", VERSION).put("bookmarks", items).toString()
        val temp = File(dir, "$FILE.tmp")
        try {
            temp.writeText(text, Charsets.UTF_8)
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
            if (problem == Problem.WRITE_FAILED) problem = null''', '''    private fun save() {
        // Schema 1 stays in use until a folder exists, so files without folders keep their old form.
        val version = if (folders.isEmpty() && bookmarks.all { it.folderId == null }) 1 else VERSION
        val items = JSONArray()
        for (b in bookmarks) {
            val item = JSONObject().put("id", b.id).put("url", b.url).put("title", b.title).put("added", b.added)
            b.folderId?.let { item.put("folder", it) }
            items.put(item)
        }
        val root = JSONObject().put("version", version)
        if (version >= 2) root.put("folders", JSONArray().apply { folders.forEach { put(JSONObject().put("id", it.id).put("name", it.name)) } })
        val text = root.put("bookmarks", items).toString()
        val temp = File(dir, "$FILE.tmp")
        try {
            // The first schema-2 write keeps the schema-1 file as it was (once; never overwritten).
            val backup = File(dir, BACKUP_V1)
            if (version >= 2 && diskVersion == 1 && file.exists() && !backup.exists()) {
                Files.copy(file.toPath(), backup.toPath())
            }
            temp.outputStream().use { output ->
                output.write(text.toByteArray(Charsets.UTF_8))
                output.fd.sync()
            }
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
            diskVersion = version
            if (problem == Problem.WRITE_FAILED) problem = null'''),
        ('''        const val FILE = "bookmarks.json"
        const val VERSION = 1
''', '''        const val FILE = "bookmarks.json"
        const val VERSION = 2
        const val BACKUP_V1 = "bookmarks-v1-backup.json"
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/BookmarksTest.kt", [
        ('''        val newer = """{"version":2,"bookmarks":[{"id":"x","url":"https://example.com/n","title":"N","added":1}]}"""''',
         '''        val newer = """{"version":3,"bookmarks":[{"id":"x","url":"https://example.com/n","title":"N","added":1}]}"""'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="bookmarks_problem_write">The last bookmark change could not be saved.</string>
''', '''    <string name="bookmarks_problem_write">The last bookmark change could not be saved.</string>
    <string name="bookmarks_all">All</string>
    <string name="bookmarks_unfiled">Unfiled</string>
    <string name="bookmarks_new_folder">New folder</string>
    <string name="bookmarks_export">Export…</string>
    <string name="bookmarks_folder_rename">Rename folder</string>
    <string name="bookmarks_folder_delete">Delete folder</string>
    <string name="bookmarks_folder_name">Folder name</string>
    <string name="bookmarks_folder_create_title">New folder</string>
    <string name="bookmarks_folder_rename_title">Rename folder</string>
    <string name="bookmarks_folder_invalid">Use 1 to 80 characters.</string>
    <string name="bookmarks_folder_duplicate">A folder already has this name.</string>
    <string name="bookmarks_folder_limit">No more folders can be added (200 at most).</string>
    <string name="bookmarks_folder_delete_title">Delete folder “%1$s”?</string>
    <string name="bookmarks_folder_delete_text">Its bookmarks (%1$d) move to Unfiled. No bookmark is deleted.</string>
    <string name="bookmarks_folder_delete_confirm">Delete folder</string>
    <string name="bookmark_edit_title">Edit bookmark</string>
    <string name="bookmark_folder_label">Folder</string>
    <string name="bookmarks_export_done">Exported %1$d bookmarks.</string>
    <string name="bookmarks_export_failed">Export failed; nothing was written or the file is incomplete.</string>
    <string name="bookmarks_export_too_large">Export failed: the bookmarks file would be larger than 32 MB.</string>
    <string name="bookmarks_export_note">Export writes a standard bookmarks HTML file to a place you choose. It contains your bookmark addresses and titles.</string>
'''),
    ]),
])
