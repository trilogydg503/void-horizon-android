package com.voidhorizon.browser

import android.util.Log
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption

/**
 * BUG-108: FixtureHistoryCleanup removes the run's own fixture visits only when the run
 * finishes. A run killed midway (cable, PC memory) used to leave them in the owner's debug
 * history, where they failed the next run's checks and its profile comparison.
 *
 * [begin] records the run's start time in `no_backup/vh-run-started.txt`. If that file is
 * already there, the previous run never finished, and its earlier start time is kept, so this
 * run's end-of-run cleanup also covers the interrupted run's visits (still only test-only
 * addresses, see FixtureHistoryCleanup.isTestVisit). [finish] deletes the file once the run's
 * cleanup and restores are done. tools/release/run_phone_suite.py refuses a normal run while
 * the file exists and offers `--recover` instead.
 */
object InterruptedRunMarker {
    const val NAME = "vh-run-started.txt"
    private const val TAG = "VHRunMarker"
    private val marker get() = OwnerCopies.file(InstrumentationRegistry.getInstrumentation().targetContext, NAME)

    fun begin(now: Long): Long = begin(marker, now)

    fun finish() {
        if (marker.exists() && !marker.delete()) Log.e(TAG, "finish: could not delete the run marker")
    }

    /** Returns the start time the run's cleanup must use. */
    fun begin(file: File, now: Long): Long {
        if (file.isFile) {
            val earlier = runCatching { file.readText().trim().toLong() }.getOrNull()
            if (earlier != null && earlier in 1..now) {
                Log.w(TAG, "begin: previous run did not finish; cleanup covers visits since its start")
                return earlier
            }
            Log.w(TAG, "begin: unreadable run marker replaced")
        }
        file.parentFile!!.mkdirs()
        val temp = File(file.parentFile, "$NAME.tmp")
        temp.outputStream().use { output ->
            output.write(now.toString().toByteArray())
            output.fd.sync()
        }
        Files.move(temp.toPath(), file.toPath(), StandardCopyOption.REPLACE_EXISTING, StandardCopyOption.ATOMIC_MOVE)
        return now
    }
}
