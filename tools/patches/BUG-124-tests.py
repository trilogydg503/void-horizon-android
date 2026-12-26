"""BUG-124 regression test: every form picker, with the app turned sideways.

Only the app's own Activity is turned; no phone rotation setting changes. The date part scrolls the
calendar the way a person would and requires the last week to be whole and clear of the buttons.
"""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/PagePromptsTest.kt", [
        ('''import android.content.Intent
''', '''import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.res.Configuration
'''),
        ('''import androidx.compose.ui.test.assertTextEquals
''', '''import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertTextEquals
'''),
        ('''import androidx.compose.ui.test.performTextInput
''', '''import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeUp
'''),
        ('''    @Test fun dateTimeAndColorPickersReturnExactInputValues() {
        val date = open("date.html?run=pr-date")
''', '''    private val sideways get() =
        compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_LANDSCAPE

    @Test fun dateTimeAndColorPickersReturnExactInputValues() = pickers("pr")

    @Test fun bug124PickersWorkWithThePhoneSideways() {
        val before = compose.activity.requestedOrientation
        compose.runOnIdle { compose.activity.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE }
        try {
            compose.waitUntil(10_000) { sideways }
            pickers("prs")
            assertTrue("The app turned back during the test", sideways)
        } finally {
            compose.runOnIdle { compose.activity.requestedOrientation = before }
        }
    }

    private fun pickers(run: String) {
        val date = open("date.html?run=$run-date")
'''),
        ('''        awaitDialog("prompt_date")
''', '''        awaitDialog("prompt_date")
        if (sideways) compose.onNodeWithTag("prompt_date").performTouchInput { swipeUp() }
'''),
        ('''        days[visible].performClick()
        compose.onNodeWithTag("prompt_ok").performClick()
''', '''        val day = days[visible].fetchSemanticsNode().boundsInWindow
        val ok = compose.onNodeWithTag("prompt_ok").fetchSemanticsNode().boundsInWindow
        assertTrue("October 29 is whole and above the buttons; day=$day ok=$ok",
            day.height >= 36 * compose.activity.resources.displayMetrics.density && day.bottom <= ok.top)
        days[visible].performClick()
        compose.onNodeWithTag("prompt_ok").performClick()
'''),
        ('''        val time = open("time.html?run=pr-time")
''', '''        val time = open("time.html?run=$run-time")
'''),
        ('''        awaitDialog("prompt_time")
''', '''        awaitDialog("prompt_time")
        compose.onNodeWithTag("prompt_ok").assertIsDisplayed()
'''),
        ('''            "month.html?run=pr-month" to''', '''            "month.html?run=$run-month" to'''),
        ('''            "week.html?run=pr-week" to''', '''            "week.html?run=$run-week" to'''),
        ('''            "datetime.html?run=pr-datetime" to''', '''            "datetime.html?run=$run-datetime" to'''),
        ('''        val color = open("color.html?run=pr-color")
''', '''        val color = open("color.html?run=$run-color")
'''),
    ]),
    ("tools/fixtures/verify_page_prompts.py", [
        ('''    "pr-color": ("color", "#12ab34"),
''', '''    "pr-color": ("color", "#12ab34"),
    "prs-time": ("time", "empty"),
    "prs-month": ("month", "2026-11"),
    "prs-week": ("week", "2026-W45"),
    "prs-datetime": ("datetime", "2026-10-30T21:45"),
    "prs-color": ("color", "#12ab34"),
'''),
        ('''    dates = reports("pr-date", "date")
    check("pr-date", dates[-2:] == ["2026-10-29", "empty"], f"date reports={dates}")
''', '''    for run in ("pr-date", "prs-date"):  # prs: the app turned sideways (BUG-124)
        dates = reports(run, "date")
        check(run, dates[-2:] == ["2026-10-29", "empty"], f"date reports={dates}")
'''),
    ]),
])
