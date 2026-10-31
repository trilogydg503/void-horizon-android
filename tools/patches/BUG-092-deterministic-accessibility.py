"""Pin geometry-fixture font weight and exercise both regular and system-bold text."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
        ("import androidx.compose.ui.platform.LocalDensity\n", "import androidx.compose.ui.platform.LocalDensity\nimport androidx.compose.ui.platform.LocalFontFamilyResolver\nimport androidx.compose.ui.text.font.createFontFamilyResolver\nimport androidx.compose.runtime.remember\nimport androidx.compose.ui.test.hasScrollToIndexAction\nimport androidx.compose.ui.test.hasTestTag\nimport androidx.compose.ui.test.performScrollToNode\n"),
        ("    private var fontScale by mutableStateOf(1f)\n", "    private var fontScale by mutableStateOf(1f)\n    private var fontWeightAdjustment by mutableStateOf(0)\n"),
        ("    private fun render(w: Int, h: Int, scale: Float) {\n", "    private fun render(w: Int, h: Int, scale: Float, weight: Int = 0) {\n"),
        ("            width = w.dp; height = h.dp; fontScale = scale\n", "            width = w.dp; height = h.dp; fontScale = scale; fontWeightAdjustment = weight\n"),
        ("                CompositionLocalProvider(LocalDensity provides Density(physical.density, fontScale)) {\n", """                // A density override alone inherits the host's font-weight resolver. Build a
                // resolver from an app-only configuration; never change the phone's settings.
                val resolver = remember(fontWeightAdjustment) {
                    val config = Configuration(compose.activity.resources.configuration)
                    if (android.os.Build.VERSION.SDK_INT >= 31) config.fontWeightAdjustment = fontWeightAdjustment
                    createFontFamilyResolver(compose.activity.createConfigurationContext(config))
                }
                CompositionLocalProvider(
                    LocalDensity provides Density(physical.density, fontScale),
                    LocalFontFamilyResolver provides resolver,
                ) {
"""),
        ("    @Test fun bug043TabSwitcherExposesTheSelectedTab() {\n", """    @Test fun bug092NarrowGeometryWithRegularAndBoldText() {
        load("a11yboldgeometry")
        for (weight in listOf(0, 300)) {
            render(280, 700, 2f, weight)
            val address = compose.onNodeWithTag("address_bar").performScrollTo().fetchSemanticsNode()
            assertTrue("weight=$weight address=${address.boundsInRoot.width / density}",
                address.boundsInRoot.width / density >= 180f)
            compose.runOnIdle { app.tab().find.show() }
            compose.waitForIdle()
            val find = compose.onNodeWithTag("find_field").performScrollTo().fetchSemanticsNode()
            assertTrue("weight=$weight find=${find.boundsInRoot.width / density}",
                find.boundsInRoot.width / density >= 240f)
            compose.runOnIdle { app.tab().find.close() }
        }
    }

    private fun scrollToTab(index: Int) {
        compose.onNode(hasScrollToIndexAction()).performScrollToNode(hasTestTag("tab_row_$index"))
    }

    @Test fun bug043TabSwitcherExposesTheSelectedTab() {
"""),
        ("        compose.onNodeWithTag(\"tab_row_$secondIndex\").assertIsSelected()\n", "        scrollToTab(secondIndex)\n        compose.onNodeWithTag(\"tab_row_$secondIndex\").assertIsSelected()\n"),
        ("        compose.onNodeWithTag(\"tab_row_$firstIndex\").assertIsNotSelected()\n", "        scrollToTab(firstIndex)\n        compose.onNodeWithTag(\"tab_row_$firstIndex\").assertIsNotSelected()\n"),
        ("        compose.onNodeWithTag(\"tab_row_$firstIndex\").assertIsSelected()\n", "        scrollToTab(firstIndex)\n        compose.onNodeWithTag(\"tab_row_$firstIndex\").assertIsSelected()\n"),
        ("        compose.onNodeWithTag(\"tab_row_$secondIndex\").assertIsNotSelected()\n", "        scrollToTab(secondIndex)\n        compose.onNodeWithTag(\"tab_row_$secondIndex\").assertIsNotSelected()\n"),
    ]),
])
