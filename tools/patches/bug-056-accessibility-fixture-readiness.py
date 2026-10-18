"""Wait for the resized fixture tree, and exercise Find on a loaded page like its UI requires."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/AccessibilityLayoutTest.kt", [
    ('''import androidx.compose.ui.platform.LocalDensity
''', '''import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.testTag
'''),
    ('''                        Box(Modifier.requiredSize(width, height)) {
''', '''                        Box(Modifier.requiredSize(width, height).testTag("a11y_fixture")) {
'''),
    ('''            runCatching { compose.onNodeWithTag("browser_chrome").fetchSemanticsNode() }.isSuccess
''', '''            runCatching { compose.onNodeWithTag("a11y_fixture").fetchSemanticsNode() }.isSuccess
'''),
    ('''    @Test fun bug042FindQueryKeepsUsableWidthWithNarrowLargeText() {
        render(280, 700, 2f)
''', '''    @Test fun bug042FindQueryKeepsUsableWidthWithNarrowLargeText() {
        // Find's UI is enabled only for a started page, not a session's initial blank callback.
        load("a11yfindgeometry")
        render(280, 700, 2f)
'''),
])])
