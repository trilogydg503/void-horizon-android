package com.voidhorizon.browser

import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.BookmarkStore
import java.io.*
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.security.MessageDigest

/** Test-only two-file recovery, including key absence; never trusts a partial/corrupt copy. */
class BookmarkFilesGuard(private val dir: File, private val backup: File) {
    private val names = listOf(BookmarkStore.FILE, BookmarkStore.BACKUP_V1)
    private var original: List<ByteArray?>? = null
    private fun hash(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes)
    private fun read(): List<ByteArray?> {
        check(backup.length() <= 68L * 1024 * 1024)
        return DataInputStream(backup.inputStream().buffered()).use { input ->
            check(input.readUTF() == "VHBookmarks1")
            val data = names.map {
                val size = input.readInt()
                check(size in -1..(32 * 1024 * 1024))
                if (size < 0) null else ByteArray(size).also { bytes ->
                    val expected = ByteArray(32).also(input::readFully)
                    input.readFully(bytes)
                    check(hash(bytes).contentEquals(expected)) { "Corrupt bookmark recovery copy; retained" }
                }
            }
            check(input.read() == -1)
            data
        }
    }
    fun snapshot() {
        if (!backup.exists()) {
            val data = names.map { File(dir, it).takeIf(File::exists)?.let { f ->
                check(f.length() <= 32L * 1024 * 1024)
                f.readBytes()
            } }
            backup.parentFile!!.mkdirs()
            val stage = File(backup.path + ".tmp")
            FileOutputStream(stage).use { file ->
                val out = DataOutputStream(file)
                out.writeUTF("VHBookmarks1")
                data.forEach { bytes ->
                    out.writeInt(bytes?.size ?: -1)
                    if (bytes != null) { out.write(hash(bytes)); out.write(bytes) }
                }
                out.flush(); file.fd.sync()
            }
            Files.move(stage.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
        }
        original = read() // validate every byte before setting any owner file aside
        names.forEach { check(!File(dir, it).exists() || File(dir, it).delete()) }
    }
    fun restore(quiesce: () -> Unit = {}) {
        val data = original ?: error("No verified bookmark snapshot")
        quiesce()
        names.zip(data).forEach { (name, bytes) ->
            val target = File(dir, name)
            if (bytes == null) check(!target.exists() || target.delete()) else {
                dir.mkdirs()
                val stage = File(dir, name + ".guard")
                FileOutputStream(stage).use { it.write(bytes); it.fd.sync() }
                Files.move(stage.toPath(), target.toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
                check(target.readBytes().contentEquals(bytes))
            }
        }
        check(backup.delete())
    }
}

object OwnerBookmarkGuard {
    private val instrumentation get() = InstrumentationRegistry.getInstrumentation()
    private val context get() = instrumentation.targetContext
    private val guard by lazy { BookmarkFilesGuard(File(context.filesDir, "profile"), File(context.cacheDir, "vh-owner-bookmarks.bin")) }
    fun snapshot() = guard.snapshot()
    fun restore() = guard.restore {
        instrumentation.runOnMainSync { (context.applicationContext as VoidHorizonApp).bookmarks().stopSaving() }
    }
}
