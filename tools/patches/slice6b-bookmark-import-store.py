"""Persist the complete import before publishing it; leave the old store on any failure."""
from patch_support import apply
apply([('app/src/main/java/com/voidhorizon/browser/profile/Bookmarks.kt', [
    ('    private fun save() {\n        if (savingStopped) return', '''    /** Atomic import: reject stale previews; publish nothing until every byte is durable. */
    fun import(plan: BookmarkImport.Plan): Boolean {
        if (readOnly || savingStopped || bookmarks.toList() != plan.before || folders.toList() != plan.beforeFolders) return false
        if (!save(plan.bookmarks, plan.folders)) return false
        bookmarks.clear(); bookmarks.addAll(plan.bookmarks)
        folders.clear(); folders.addAll(plan.folders)
        return true
    }

    private fun save(saved: List<Bookmark> = bookmarks.toList(), groups: List<BookmarkFolder> = folders.toList()): Boolean {
        if (savingStopped) return false'''),
    ('val version = if (folders.isEmpty() && bookmarks.all { it.folderId == null }) 1 else VERSION',
     'val version = if (groups.isEmpty() && saved.all { it.folderId == null }) 1 else VERSION'),
    ('        for (b in bookmarks) {', '        for (b in saved) {'),
    ('if (version >= 2) root.put("folders", JSONArray().apply { folders.forEach { put(JSONObject().put("id", it.id).put("name", it.name)) } })',
     'if (version >= 2) root.put("folders", JSONArray().apply { groups.forEach { put(JSONObject().put("id", it.id).put("name", it.name)) } })'),
    ('            if (problem == Problem.WRITE_FAILED) problem = null',
     '            if (problem == Problem.WRITE_FAILED) problem = null\n            return true'),
    ('            problem = Problem.WRITE_FAILED\n        }\n    }',
     '            problem = Problem.WRITE_FAILED\n            return false\n        }\n    }'),
])])
