"""BUG-027: evidence for the intermittent History panel row tap that started no load.

Full connected run 2026-10-13: after tapping row 1 the fixture server got no request
and GeckoView logged no navigation. The test now proves row 1 is entry "a" before the
tap, and that the tap reached the tab (submit() changes the address at once, within
5 s); otherwise it saves a screenshot, every Compose root's semantics and the keyboard
state (FailureCapture, logcat tag VHFailure) and fails with a BUG-027 message.
"""
from patch_support import apply

TEST = "app/src/androidTest/java/com/voidhorizon/browser/HistoryTest.kt"

apply([(TEST, [
    ("import android.os.SystemClock\n"
     "import androidx.compose.ui.test.junit4.createAndroidComposeRule\n",
     "import android.os.SystemClock\n"
     "import androidx.compose.ui.test.ComposeTimeoutException\n"
     "import androidx.compose.ui.test.assert\n"
     "import androidx.compose.ui.test.hasText\n"
     "import androidx.compose.ui.test.junit4.createAndroidComposeRule\n"),
    ("        // Open \"a\" (now row 1) in the current tab.\n"
     "        compose.onNodeWithTag(\"history_row_1\").performClick()\n",
     "        // Open \"a\" (now row 1) in the current tab. BUG-027: the row must be \"a\", and the tap\n"
     "        // must reach the tab (submit shows the address at once); otherwise capture evidence.\n"
     "        compose.onNodeWithTag(\"history_row_1\").assert(hasText(\"history ${run}a\", substring = true))\n"
     "        compose.onNodeWithTag(\"history_row_1\").performClick()\n"
     "        try {\n"
     "            compose.waitUntil(timeoutMillis = 5_000) { app.tab().url.contains(\"run=${run}a\") }\n"
     "        } catch (e: ComposeTimeoutException) {\n"
     "            FailureCapture.capture(\"history-row-tap\", compose, compose.activity)\n"
     "            throw AssertionError(\"BUG-027: the history row tap did not open the entry\", e)\n"
     "        }\n"),
])])
