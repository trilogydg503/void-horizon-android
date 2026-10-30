package com.voidhorizon.browser.profile

import android.content.ContentResolver
import android.net.Uri
import android.util.Log

/** Writes an export to the document the user chose in the system file picker. Call off the UI thread. */
object BookmarkExportFile {
    /** True only when every byte was written and the stream closed cleanly; "wt" truncates an older file. */
    fun write(resolver: ContentResolver, uri: Uri, text: String): Boolean = try {
        val stream = resolver.openOutputStream(uri, "wt")
        stream?.use { it.write(text.toByteArray(Charsets.UTF_8)); it.flush() }
        stream != null
    } catch (e: Exception) {
        // Never log the destination or the content.
        Log.w("VHBookmarks", "export failed: ${e.javaClass.simpleName}")
        false
    }
}
