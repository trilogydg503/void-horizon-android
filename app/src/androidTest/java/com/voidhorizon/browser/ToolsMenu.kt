package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.ComposeTestRule
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick

/** Secondary tools sit behind Tools ▾ in every orientation; opens them unless already open. */
fun ComposeTestRule.showTools() {
    if (runCatching { onNodeWithTag("search_settings").fetchSemanticsNode() }.isFailure) {
        onNodeWithTag("tools_toggle").performClick()
        waitForIdle()
    }
}

/** Opens Tools if needed, then taps the tool tagged [tag]. */
fun ComposeTestRule.openTool(tag: String) {
    showTools()
    onNodeWithTag(tag).performClick()
}
