"""BUG-045: deterministic phone regression for "No compose hierarchies found".

Compose ui-test 1.12.1 counts a root only after its lifecycle reaches ON_RESUME, and
waitForIdle does not wait for a resume. The test pauses the Activity, shows that the old
setContent -> waitForIdle -> query sequence fails with the historical exception, then shows
that render()'s replacement-tree wait succeeds once the Activity resumes.
"""
from patch_support import apply

TEST = 'app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt'

apply([(TEST, [
    ('''import android.view.ViewGroup
''', '''import android.view.ViewGroup
import android.os.SystemClock
import androidx.lifecycle.Lifecycle
'''),
    ('''    private fun view(root: View): GeckoView? = when (root) {
''', '''    /**
     * BUG-045: a root counts only while its Activity is RESUMED; waitForIdle does not wait for
     * a resume. The old sequence fails exactly as the historical run did; render() waits it out.
     */
    @Test fun bug045RenderWaitsForAPausedActivityToResume() {
        val scenario = compose.activityRule.scenario
        scenario.moveToState(Lifecycle.State.STARTED)
        compose.runOnIdle { compose.activity.setContent { Box(Modifier.testTag("bug045_old")) } }
        compose.waitForIdle()
        val old = runCatching { compose.onNodeWithTag("bug045_old").fetchSemanticsNode() }.exceptionOrNull()
        assertTrue("A paused Activity must expose no Compose root, got $old",
            old is IllegalStateException && old.message.orEmpty().startsWith("No compose hierarchies found"))
        val resumeAfterMs = 1_500L
        val started = SystemClock.uptimeMillis()
        val resumer = Thread {
            SystemClock.sleep(resumeAfterMs)
            scenario.moveToState(Lifecycle.State.RESUMED)
        }.apply { start() }
        render(390, 700, 1f)
        resumer.join()
        assertTrue("render() returned before the Activity resumed", SystemClock.uptimeMillis() - started >= resumeAfterMs)
        compose.onNodeWithTag("browser_chrome").assertExists()
    }

    private fun view(root: View): GeckoView? = when (root) {
'''),
])])
