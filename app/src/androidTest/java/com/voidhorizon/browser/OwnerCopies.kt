package com.voidhorizon.browser

import android.content.Context
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption

/**
 * BUG-091: the run-wide owner recovery copies live in `no_backup`, which Android never clears
 * to free space (`cache` it may). Excluded from backup like the rest of the app's data.
 */
object OwnerCopies {
    const val BOOKMARKS = "vh-owner-bookmarks.bin"
    const val SESSION = "vh-owner-session.json"
    const val DOWNLOADS = "vh-owner-downloads.bin"
    const val FILTER_CHOICE = "vh-owner-filter-choice.json"
    /** Slice 10b; never written to cache, so not part of the legacy move. */
    const val DOWNLOAD_SETTING = "vh-owner-download-setting.txt"
    private val NAMES = listOf(BOOKMARKS, SESSION, DOWNLOADS, FILTER_CHOICE)

    fun file(context: Context, name: String) = File(context.noBackupFilesDir, name)

    fun migrateLegacy(context: Context) = migrateLegacy(context.cacheDir, context.noBackupFilesDir)

    /** Moves copies an older test build left in cache; refuses when both places hold one. */
    fun migrateLegacy(cache: File, noBackup: File, names: List<String> = NAMES) {
        for (name in names) {
            val old = File(cache, name)
            if (!old.exists()) continue
            val new = File(noBackup, name)
            check(!new.exists()) { "Owner copy $name exists in cache and no_backup; both retained" }
            noBackup.mkdirs()
            // Same filesystem (the app's data directory): a rename, never a partial copy.
            Files.move(old.toPath(), new.toPath(), StandardCopyOption.ATOMIC_MOVE)
        }
    }
}
