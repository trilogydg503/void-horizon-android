package com.voidhorizon.browser

import android.os.SystemClock
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.DownloadItem

/** BUG-039: exact transfer IDs and their returned URIs, never a filename-prefix delete. */
object DownloadTestCleanup {
    fun after(downloads: DownloadController, beforeIds: Set<String>) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        var mine = emptyList<DownloadItem>()
        instrumentation.runOnMainSync {
            downloads.decline()
            mine = downloads.items.filter { it.id !in beforeIds }
            mine.forEach(downloads::cancel)
        }
        val deadline = SystemClock.elapsedRealtime() + 15_000
        while (true) {
            var finished = false
            instrumentation.runOnMainSync { finished = mine.all { it.state != DownloadItem.State.RUNNING } }
            if (finished) break
            check(SystemClock.elapsedRealtime() < deadline) { "Test transfers did not stop; exact cleanup incomplete" }
            SystemClock.sleep(50)
        }
        mine.forEach { it.uri?.let { uri -> instrumentation.targetContext.contentResolver.delete(uri, null, null) } }
        instrumentation.runOnMainSync {
            mine.forEach { item ->
                downloads.ledger.records.find { it.id == item.id }?.let(downloads::removeRecord)
                downloads.dismiss(item)
            }
        }
        downloads.ledger.awaitWrites()
    }
}
