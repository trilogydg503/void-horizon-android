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
 * the app's TabManager, then sets the file aside (BUG-053): otherwise the run's first
 * Activity restored the owner's tabs and loaded the selected page for real, with the
 * owner's cookies and a History visit. [restore] stops all session saving in this process
 * (SessionStore.stopSaving), drains queued writes and writes the copy back atomically, so
 * the next launch restores the owner's own tabs. It never creates the engine.
 * The tests run inside the app process, which ends with the run. A run killed midway
 * leaves the tests' tabs (or none); its copy stays in `no_backup/vh-owner-session.json` and
 * the next completed run restores that copy.
 *
 * Called by FixtureHistoryCleanup, the one registered run listener: in this setup a
 * comma-separated runner argument keeps only its first entry (seen with `class=` and
 * `listener=` lists, 2026-10-13).
 */
object OwnerSessionGuard {
    private const val TAG = "VHOwnerSession"
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val sessionFile get() = File(File(context.filesDir, "profile"), SessionStore.FILE)
    private val backup get() = OwnerCopies.file(context, OwnerCopies.SESSION)
    private var original: ByteArray? = null

    fun snapshot() {
        if (backup.isFile) {
            // The previous run never finished: its start copy is the owner's, not the current file.
            original = backup.readBytes()
            Log.w(TAG, "snapshot: previous run did not finish; keeping its copy (${original?.size} bytes)")
        } else {
            original = if (sessionFile.isFile) sessionFile.readBytes() else null
            original?.let { bytes ->
                backup.outputStream().use { output ->
                    output.write(bytes)
                    output.fd.sync()
                }
            }
            Log.i(TAG, "snapshot: ${original?.size ?: "no"} bytes")
        }
        // BUG-053: set the owner's tabs aside only once the copy is verified on disk.
        val kept = original?.let { bytes -> backup.isFile && backup.readBytes().contentEquals(bytes) } ?: true
        if (!kept) {
            Log.e(TAG, "snapshot: copy not verified; owner's saved tabs left in place")
        } else if (sessionFile.isFile && !sessionFile.delete()) {
            Log.e(TAG, "snapshot: could not set the owner's saved tabs aside")
        }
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
            app.mediaOrNull()?.stop()
            // Late tab callbacks must not save the tests' tabs over the owner's (seen on the phone).
            store = app.tabsOrNull()?.sessionStore?.also { it.stopSaving() }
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
