package com.voidhorizon.browser.profile

import android.content.ContentResolver
import android.net.Uri
import java.io.ByteArrayOutputStream

/** Call off the UI thread. Do not persist the URI grant or log file content/names. */
object BookmarkImportFile {
    fun read(resolver: ContentResolver, uri: Uri): BookmarkImport.Parsed {
        require(uri.scheme == "content") { "Choose a document" }
        return resolver.openInputStream(uri)?.use { input ->
            val out = ByteArrayOutputStream()
            val chunk = ByteArray(8192)
            while (true) {
                val size = input.read(chunk)
                if (size < 0) break
                require(out.size().toLong() + size <= BookmarkImport.MAX_BYTES) { "too-large" }
                out.write(chunk, 0, size)
            }
            BookmarkImport.parse(out.toByteArray())
        } ?: error("unreadable")
    }
}
