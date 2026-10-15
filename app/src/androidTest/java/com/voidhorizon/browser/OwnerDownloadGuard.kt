package com.voidhorizon.browser

import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.io.FileOutputStream
import java.nio.file.Files
import java.nio.file.StandardCopyOption

/** Recoverable byte-for-byte snapshot, including an originally absent journal. */
class DownloadJournalGuard(private val file: File, private val backup: File) {
    private var original: ByteArray? = null
    private var ready = false

    fun snapshot() {
        if (backup.exists()) {
            val saved = backup.readBytes()
            require(saved.isNotEmpty() && saved[0].toInt() in 0..1)
            original = if (saved[0].toInt() == 0) null else saved.copyOfRange(1, saved.size)
            ready = true
            return
        }
        original = file.takeIf { it.exists() }?.readBytes()
        backup.parentFile!!.mkdirs()
        val staging = File(backup.parentFile, "${backup.name}.tmp")
        FileOutputStream(staging).use { out ->
            out.write(if (original == null) 0 else 1)
            original?.let(out::write)
            out.fd.sync()
        }
        Files.move(staging.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
        ready = true
    }

    /** Stop future writes and drain queued writes BEFORE restoring. */
    fun restore(quiesce: () -> Unit) {
        check(ready) { "No verified owner-download snapshot" }
        quiesce()
        val bytes = original
        if (bytes == null) {
            check(!file.exists() || file.delete())
        } else {
            file.parentFile!!.mkdirs()
            val temp = File(file.parentFile, "${file.name}.guard")
            FileOutputStream(temp).use { it.write(bytes); it.fd.sync() }
            Files.move(temp.toPath(), file.toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
        }
        check(!backup.exists() || backup.delete())
    }
}

object OwnerDownloadGuard {
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
    private val context get() = instrumentation.targetContext
    private val guard by lazy {
        DownloadJournalGuard(File(context.filesDir, "profile/downloads.json"), File(context.cacheDir, "vh-owner-downloads.bin"))
    }

    fun snapshot() = guard.snapshot()

    fun restore() = guard.restore {
        val app = context.applicationContext as VoidHorizonApp
        instrumentation.runOnMainSync { app.downloads().ledger.stopSaving() }
        app.downloads().ledger.awaitWrites()
    }
}
