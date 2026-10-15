"""Keep the start-page explanation/version reachable in the bounded small page area."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
    ('''            .fillMaxSize()
            .padding(horizontal = 24.dp, vertical = 32.dp),''',
     '''            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 24.dp, vertical = 32.dp),'''),
    ('''            text = stringResource(R.string.version_label, versionName),
            style = MaterialTheme.typography.bodySmall,''',
     '''            text = stringResource(R.string.version_label, versionName),
            modifier = Modifier.testTag("newtab_version"),
            style = MaterialTheme.typography.bodySmall,'''),
])])
