package com.voidhorizon.browser.download

import android.content.ContentUris
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Build
import android.provider.MediaStore
import androidx.annotation.RequiresApi

/** Only exact journaled, still-owned MediaStore rows. No collection scan or arbitrary URI input. */
class DownloadFiles(private val context: Context) {
    data class Reference(val name: String, val id: Long, val added: Long, val version: String)
    private data class Checked(val uri: Uri, val name: String, val mime: String?)

    fun reference(uri: Uri): Reference? {
        if (Build.VERSION.SDK_INT < 29) return null
        val id = runCatching { ContentUris.parseId(uri) }.getOrNull() ?: return null
        if (uri != ContentUris.withAppendedId(MediaStore.Downloads.EXTERNAL_CONTENT_URI, id)) return null
        return context.contentResolver.query(uri, arrayOf(MediaStore.Downloads.DISPLAY_NAME,
            MediaStore.Downloads.DATE_ADDED, MediaStore.Downloads.OWNER_PACKAGE_NAME), null, null, null)?.use { c ->
            if (!c.moveToFirst() || c.getString(2) != context.packageName) return@use null
            val name = c.getString(0)
            if (name != DownloadNames.sanitize(name)) return@use null
            Reference(name, id, c.getLong(1), MediaStore.getVersion(context))
        }
    }

    @RequiresApi(29)
    private fun checked(record: SavedDownload): Checked? {
        if (!DownloadLedgerRules.valid(record) || record.fileId == null ||
            record.mediaVersion != MediaStore.getVersion(context)) return null
        val uri = ContentUris.withAppendedId(MediaStore.Downloads.EXTERNAL_CONTENT_URI, record.fileId)
        return context.contentResolver.query(uri, arrayOf(MediaStore.Downloads.OWNER_PACKAGE_NAME,
            MediaStore.Downloads.DISPLAY_NAME, MediaStore.Downloads.SIZE, MediaStore.Downloads.DATE_ADDED,
            MediaStore.Downloads.IS_PENDING, MediaStore.Downloads.MIME_TYPE), null, null, null)?.use { c ->
            if (!c.moveToFirst() || c.getString(0) != context.packageName || c.getString(1) != record.name ||
                c.getLong(2) != record.bytes || c.getLong(3) != record.fileAdded || c.getInt(4) != 0) return@use null
            Checked(uri, c.getString(1), DownloadNames.mime(c.getString(5)))
        }
    }

    /** Prepared off the UI thread. The UI launches this only in response to an Open tap. */
    fun openIntent(record: SavedDownload): Intent? {
        if (Build.VERSION.SDK_INT < 29 || record.risky || DownloadNames.risky(record.name, null)) return null
        val file = checked(record) ?: return null
        if (DownloadNames.risky(file.name, file.mime)) return null
        return Intent(Intent.ACTION_VIEW).setDataAndType(file.uri, file.mime ?: "application/octet-stream")
            .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
    }

    /** Caller must first show the specific filename in a confirmation dialog. */
    fun delete(record: SavedDownload): Boolean {
        if (Build.VERSION.SDK_INT < 29) return false
        val file = checked(record) ?: return false
        return context.contentResolver.delete(file.uri, null, null) == 1
    }
}
