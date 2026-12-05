"""PrintSelectionTest: count only this test's own print jobs (2026-12-05).

A print job left in Android's spooler from earlier use (state CREATED, same label, no dialog on screen) made
every test fail: the waits for "exactly one job" never held, and the cleanup pressed Back three times with no
dialog in front, which closed the app's own activity ("Activity has been destroyed already"). Test-only change:
jobs present before the test are ignored, and Back is pressed only while one of this test's jobs is open and the
app has lost focus to the dialog. The spooler is read through the app context, never a destroyed activity.
"""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/PrintSelectionTest.kt", [
        ('''import android.print.PrintJobInfo
''', '''import android.print.PrintJob
import android.print.PrintJobId
import android.print.PrintJobInfo
'''),
        ('''import org.junit.After
''', '''import org.junit.After
import org.junit.Before
'''),
        ('''    private val jobLabel get() = compose.activity.getString(R.string.print_job_name)
''', '''    private val jobLabel get() = instrumentation.targetContext.getString(R.string.print_job_name)
'''),
        ('''    @After fun cleanup() {
        // Never leave Android's print dialog over the app.
        repeat(3) {
            if (openJobs() == 0) return@repeat
            instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
            SystemClock.sleep(1_500)
        }
        compose.runOnIdle { owned.toList().forEach { if (it.open) app.tabs().close(it) } }
    }

    /** Our print jobs still waiting in the print dialog (not printed, not cancelled). */
    private fun openJobs(): Int {
        var count = 0
        instrumentation.runOnMainSync {
            val manager = compose.activity.getSystemService(PrintManager::class.java)!!
            count = manager.printJobs.count { it.info.label == jobLabel && it.info.state == PrintJobInfo.STATE_CREATED }
        }
        return count
    }
''', '''    /** Jobs already in Android's print spooler before this test, such as one left from manual use. */
    private var earlierJobs: Set<PrintJobId> = emptySet()

    @Before fun noteEarlierJobs() {
        earlierJobs = jobs().map { it.id }.toSet()
    }

    @After fun cleanup() {
        // Never leave this test's print dialog over the app. Back is pressed only while one of this
        // test's jobs is open and the dialog has the focus, so it can never close the app itself.
        repeat(3) {
            val dialogInFront = runCatching { !compose.activity.hasWindowFocus() }.getOrDefault(false)
            if (openJobs() == 0 || !dialogInFront) return@repeat
            instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
            SystemClock.sleep(1_500)
        }
        compose.runOnIdle { owned.toList().forEach { if (it.open) app.tabs().close(it) } }
    }

    /** The app's jobs in Android's print spooler, read through the app context. */
    private fun jobs(): List<PrintJob> {
        var list = emptyList<PrintJob>()
        instrumentation.runOnMainSync {
            list = instrumentation.targetContext.getSystemService(PrintManager::class.java)!!.printJobs
        }
        return list
    }

    /** This test's print jobs still waiting in the print dialog (not printed, not cancelled). */
    private fun openJobs(): Int = jobs().count {
        it.id !in earlierJobs && it.info.label == jobLabel && it.info.state == PrintJobInfo.STATE_CREATED
    }
'''),
    ]),
])
