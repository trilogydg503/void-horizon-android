package com.voidhorizon.browser.download

import android.content.Context
import android.net.Uri
import androidx.core.content.FileProvider
import java.io.File
import java.util.UUID

/**
 * The one picture Copy image last put on the clipboard per mode (Slice 10a), in app cache,
 * shared with the pasting app only through a read grant on its content URI (FileProvider,
 * not exported). Each copy gets a new random name, so an old clipboard entry never shows a
 * newer picture. Private copies are deleted when the last private tab closes, and never
 * outlive the process; a later paste of one fails.
 */
class CopiedImages(private val context: Context) {
    private val root = File(context.cacheDir, "copied-images")

    /** Incremented when a private session ends; a private write from before it is discarded. */
    @Volatile var privateEpoch = 0
        private set

    init {
        File(root, PRIVATE).deleteRecursively()
    }

    /** Worker thread. Replaces the mode's previous copy; null when the private session ended meanwhile. */
    fun write(bytes: ByteArray, kind: ImageRules.Kind, isPrivate: Boolean, epoch: Int): File? {
        val dir = File(root, if (isPrivate) PRIVATE else NORMAL).apply { mkdirs() }
        dir.listFiles()?.forEach { it.delete() }
        val file = File(dir, "image-${UUID.randomUUID()}.${kind.extension}")
        val temp = File(dir, file.name + ".tmp")
        temp.outputStream().use { it.write(bytes); it.fd.sync() }
        if (!temp.renameTo(file)) {
            temp.delete()
            return null
        }
        if (isPrivate && epoch != privateEpoch) {
            file.delete()
            return null
        }
        return file
    }

    fun uri(file: File): Uri = FileProvider.getUriForFile(context, authority(context), file)

    /** Main thread, from DownloadController.endPrivateSession. */
    fun endPrivateSession() {
        privateEpoch++
        File(root, PRIVATE).deleteRecursively()
    }

    companion object {
        private const val NORMAL = "normal"
        private const val PRIVATE = "private"
        fun authority(context: Context) = "${context.packageName}.images"
    }
}
