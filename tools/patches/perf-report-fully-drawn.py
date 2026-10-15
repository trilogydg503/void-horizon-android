"""Performance baseline: report Fully drawn once browsing may start (Shield attached, BUG-036 cleanup done)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [
        ('import androidx.activity.compose.setContent',
         'import androidx.activity.compose.ReportDrawnWhen\nimport androidx.activity.compose.setContent'),
        ('        setContent {\n            VoidHorizonTheme {',
         '        setContent {\n'
         '            // Startup metric (platform "Fully drawn"): navigation may start. No page load is awaited.\n'
         '            ReportDrawnWhen { engine.navigationAllowed }\n'
         '            VoidHorizonTheme {'),
    ]),
])
