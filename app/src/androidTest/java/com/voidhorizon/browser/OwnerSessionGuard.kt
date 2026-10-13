package com.voidhorizon.browser

import android.util.Log
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.SessionStore
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption

/**
 * BUG-028: instrumented tests run in the owner's real profile and navigate/close the
 * owner's tabs (fixture pages in the selected tab, TabsTest keeps only the first tab).
 * The last fixture page used to stay in the saved session, reload on the next launch
 * and land in History after FixtureHistoryCleanup had run.
 *
 * [snapshot] copies the saved session file's bytes when the run starts, without creating
 * the app's TabManager (which would start loading the owner's page). [restore] stops all
 * session saving in this process (SessionStore.stopSaving), drains queued writes and
 * writes the copy back atomically, so the next launch restores the owner's own tabs.
 * The tests run inside the app process, which ends with the run. A run killed midway
 * leaves the tests' tabs; its copy stays in `cache/vh-owner-session.json` and the next
 * completed run restores that copy.
 *
 * Called by FixtureHistoryCleanup, the one registered run listener: in this setup a
 * comma-separated runner argument keeps only its first entry (seen with `class=` and
 * `listener=` lists, 2026-10-13).
 */
object OwnerSessionGuard {
    private const val TAG = "VHOwnerSession"
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val sessionFile get() = File(File(context.filesDir, "profile"), SessionStore.FILE)
    private val backup get() = File(context.cacheDir, "vh-owner-session.json")
    private var original: ByteArray? = null

    fun snapshot() {
        if (backup.isFile) {
            // The previous run never finished: its start copy is the owner's, not the current file.
            original = backup.readBytes()
            Log.w(TAG, "snapshot: previous run did not finish; keeping its copy (${original?.size} bytes)")
            return
        }
        original = if (sessionFile.isFile) sessionFile.readBytes() else null
        original?.let { bytes -> backup.writeBytes(bytes) }
        Log.i(TAG, "snapshot: ${original?.size ?: "no"} bytes")
    }

    fun restore() {
        val bytes = original
        val now = if (sessionFile.isFile) sessionFile.readBytes() else null
        if (if (bytes == null) now == null else now != null && bytes.contentEquals(now)) {
            backup.delete()
            Log.i(TAG, "restore: saved tabs unchanged by the run")
            return
        }
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val app = context.applicationContext as VoidHorizonApp
        var store: SessionStore? = null
        instrumentation.runOnMainSync {
            app.media().stop()
            // Late tab callbacks must not save the tests' tabs over the owner's (seen on the phone).
            store = app.tabs().sessionStore?.also { it.stopSaving() }
        }
        store?.awaitWrites()
        if (bytes == null) {
            sessionFile.delete()
        } else {
            val temp = File(sessionFile.parentFile, "${SessionStore.FILE}.guard")
            temp.outputStream().use { output ->
                output.write(bytes)
                output.fd.sync()
            }
            Files.move(temp.toPath(), sessionFile.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
        }
        backup.delete()
        Log.i(TAG, "restore: owner's saved tabs written back (${bytes?.size ?: "none"} bytes)")
    }
}
