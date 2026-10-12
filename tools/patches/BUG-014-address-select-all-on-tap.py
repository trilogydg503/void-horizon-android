"""BUG-014: a tap on the address bar selects the whole address, so typing replaces it.

Compose applies a touch's caret placement through onValueChange right after
the field gains focus, overwriting the select-all from onFocusChanged. The
first selection-only change after focus is turned back into select-all; any
later tap or text edit behaves normally. Adds a real-tap phone regression.
"""
from patch_support import apply

SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
TEST = "app/src/androidTest/java/com/voidhorizon/browser/AddressBarTest.kt"

if __name__ == "__main__":
    apply([
        (SCREEN, [
            ("""    var text by remember { mutableStateOf(TextFieldValue("")) }
""",
             """    var text by remember { mutableStateOf(TextFieldValue("")) }
    // BUG-014: the focusing tap's caret placement must not undo select-all.
    var keepSelectAll by remember { mutableStateOf(false) }
"""),
            ("""            onValueChange = { text = it },
""",
             """            onValueChange = { value ->
                text = if (keepSelectAll && value.text == text.text) {
                    value.copy(selection = TextRange(0, value.text.length))
                } else {
                    value
                }
                keepSelectAll = false
            },
"""),
            ("""                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))
                        editing = true
                    } else if (!state.isFocused) {
                        editing = false
                    }""",
             """                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))
                        editing = true
                        keepSelectAll = true
                    } else if (!state.isFocused) {
                        editing = false
                        keepSelectAll = false
                    }"""),
        ]),
        (TEST, [
            ("import androidx.compose.ui.test.performImeAction\n",
             "import androidx.compose.ui.test.performImeAction\nimport androidx.compose.ui.test.performTextInput\n"),
            ("import androidx.compose.ui.test.junit4.createAndroidComposeRule\n",
             "import androidx.compose.ui.semantics.SemanticsProperties\n"
             "import androidx.compose.ui.test.junit4.createAndroidComposeRule\n"),
            ("import androidx.test.ext.junit.runners.AndroidJUnit4\n",
             "import androidx.compose.ui.text.TextRange\nimport androidx.test.ext.junit.runners.AndroidJUnit4\n"),
            ("""    /** Disabled search remains local and displays an explicit notice. */""",
             """    /** BUG-014: a real tap selects the whole address, so typing replaces it instead of splicing. */
    @Test
    fun bug014TapSelectsTheWholeAddress() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val address = "http://localhost:8711/cold.html?run=bug014"
        compose.runOnIdle { app.tab().submit("localhost:8711/cold.html?run=bug014") }
        compose.waitUntil(timeoutMillis = 15_000) { app.tab().url == address && !app.tab().loading }
        val bar = compose.onNodeWithTag("address_bar")
        bar.assertIsNotFocused()
        bar.performClick() // touch input at the centre of the field, as a finger tap
        compose.waitForIdle()
        assertEquals(TextRange(0, address.length), bar.fetchSemanticsNode().config[SemanticsProperties.TextSelectionRange])
        bar.performTextInput("example.org")
        compose.waitForIdle()
        assertEquals("example.org", bar.fetchSemanticsNode().config[SemanticsProperties.EditableText].text)
    }

    /** Disabled search remains local and displays an explicit notice. */"""),
        ]),
    ])
