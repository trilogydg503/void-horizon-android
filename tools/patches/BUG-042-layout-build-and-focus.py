"""Finish the responsive layout's explicit constraint scope and keep the finder group in view."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('        ) {\n            Column(Modifier.fillMaxSize()) {',
         '        ) {\n            val chromeHeight = maxHeight * 0.65f\n            Column(Modifier.fillMaxSize()) {'),
        ('heightIn(max = maxHeight * 0.65f)', 'heightIn(max = chromeHeight)'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/ResponsiveToolbar.kt", [
        ('import androidx.compose.ui.unit.Constraints', 'import androidx.compose.ui.unit.Constraints\nimport androidx.compose.ui.unit.constrainHeight'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/FindBar.kt", [
        ('import androidx.compose.foundation.layout.Column',
         'import androidx.compose.foundation.layout.Column\nimport androidx.compose.foundation.layout.WindowInsets\nimport androidx.compose.foundation.layout.ime\nimport androidx.compose.foundation.relocation.BringIntoViewRequester\nimport androidx.compose.foundation.relocation.bringIntoViewRequester'),
        ('import androidx.compose.ui.platform.LocalSoftwareKeyboardController',
         'import androidx.compose.ui.platform.LocalSoftwareKeyboardController\nimport androidx.compose.ui.platform.LocalDensity'),
        ('    val focus = remember { FocusRequester() }',
         '''    val focus = remember { FocusRequester() }
    val visibleGroup = remember { BringIntoViewRequester() }
    val imeBottom = WindowInsets.ime.getBottom(LocalDensity.current)
    LaunchedEffect(imeBottom) { visibleGroup.bringIntoView() }'''),
        ('Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp)) {',
         'Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp).bringIntoViewRequester(visibleGroup)) {'),
    ]),
])
