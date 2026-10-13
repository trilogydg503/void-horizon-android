"""BUG-027: tapping Clear history drops the search field's focus, so the keyboard stays down.

Phone evidence 2026-10-13 (logs/bug027-run3): the Clear dialog's Cancel returned focus
to the history search field, the keyboard slid back up (ime inset 965 px at
13:29:54.248) while the test tapped a row, the sheet moved under the finger and the
tap became a drag: no open, panel still showing (capture history-row-tap.png). The
user tapped Clear, not the search field, so the keyboard should not come back.
The test now waits for the keyboard to be hidden after Cancel (the new behavior).
"""
from patch_support import apply

PANEL = "app/src/main/java/com/voidhorizon/browser/ui/HistoryPanel.kt"
TEST = "app/src/androidTest/java/com/voidhorizon/browser/HistoryTest.kt"

apply([
    (PANEL, [
        ("import androidx.compose.ui.Modifier\n"
         "import androidx.compose.ui.platform.testTag\n",
         "import androidx.compose.ui.Modifier\n"
         "import androidx.compose.ui.platform.LocalFocusManager\n"
         "import androidx.compose.ui.platform.testTag\n"),
        ("    var confirmClear by remember { mutableStateOf(false) }\n"
         "    if (confirmClear) {\n",
         "    var confirmClear by remember { mutableStateOf(false) }\n"
         "    val focus = LocalFocusManager.current\n"
         "    if (confirmClear) {\n"),
        ("                    onClick = { confirmClear = true },\n",
         "                    onClick = {\n"
         "                        // BUG-027: the keyboard must not slide back up after the dialog closes.\n"
         "                        focus.clearFocus()\n"
         "                        confirmClear = true\n"
         "                    },\n"),
    ]),
    (TEST, [
        ("import androidx.compose.ui.test.performTextReplacement\n",
         "import androidx.compose.ui.test.performTextReplacement\n"
         "import androidx.core.view.ViewCompat\n"
         "import androidx.core.view.WindowInsetsCompat\n"),
        ("    private fun history(): HistoryStore = compose.runOnIdle { app.history() }\n",
         "    private fun history(): HistoryStore = compose.runOnIdle { app.history() }\n"
         "    private fun keyboardVisible(): Boolean = compose.runOnIdle {\n"
         "        ViewCompat.getRootWindowInsets(compose.activity.window.decorView)?.isVisible(WindowInsetsCompat.Type.ime()) == true\n"
         "    }\n"),
        ("        compose.onNodeWithTag(\"history_clear_cancel\").performClick()\n"
         "        compose.waitForIdle()\n"
         "        assertEquals(count, history().entries.size)\n",
         "        compose.onNodeWithTag(\"history_clear_cancel\").performClick()\n"
         "        compose.waitForIdle()\n"
         "        assertEquals(count, history().entries.size)\n"
         "        // BUG-027: after Clear the keyboard stays down, so nothing moves under the next tap.\n"
         "        compose.waitUntil(timeoutMillis = 5_000) { !keyboardVisible() }\n"
         "        SystemClock.sleep(600) // longer than the keyboard's slide-in\n"
         "        assertFalse(\"keyboard came back after Clear\", keyboardVisible())\n"),
    ]),
])
