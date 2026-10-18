"""BUG-056: collapse secondary tools in short, wide windows without moving the engine view."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
    ('''            val chromeHeight = maxHeight * 0.65f
''', '''            // Short, wide windows need reading space, including resizable landscape windows.
            val compactChrome = maxWidth >= 480.dp && maxWidth > maxHeight && maxHeight < 480.dp
            var toolsExpanded by remember(compactChrome) { mutableStateOf(false) }
            BackHandler(enabled = !tab.fullScreen && !tab.find.open && compactChrome && toolsExpanded) {
                toolsExpanded = false
            }
            val chromeHeight = maxHeight * 0.65f
'''),
    ('''                        ShieldStrip(engine, tab)
                        FlowRow(verticalArrangement = Arrangement.Center) {
                            SearchOptions(tab.searchSettings)
                            BookmarkButtons(tab, tabs, bookmarks)
                            HistoryButton(tabs, history)
                        }
                        FlowRow(verticalArrangement = Arrangement.Center) {
                            SitePermissionsButton(tab)
                            FindButton(tab)
                            DownloadsButton(downloads)
                        }
''', '''                        ShieldStrip(engine, tab, compactChrome, toolsExpanded) { toolsExpanded = !toolsExpanded }
                        if (!compactChrome || toolsExpanded) {
                            FlowRow(verticalArrangement = Arrangement.Center) {
                                SearchOptions(tab.searchSettings)
                                BookmarkButtons(tab, tabs, bookmarks)
                                HistoryButton(tabs, history)
                            }
                            FlowRow(verticalArrangement = Arrangement.Center) {
                                SitePermissionsButton(tab)
                                FindButton(tab)
                                DownloadsButton(downloads)
                            }
                        }
'''),
    ('''private fun ShieldStrip(engine: BrowserEngine, tab: BrowserTab) {
''', '''private fun ShieldStrip(
    engine: BrowserEngine,
    tab: BrowserTab,
    compact: Boolean,
    toolsExpanded: Boolean,
    onToggleTools: () -> Unit,
) {
'''),
    ('''            .padding(horizontal = 16.dp, vertical = 8.dp),
    ) {
        Text(
            text = text,
            style = MaterialTheme.typography.bodySmall,
            color = color,
            modifier = Modifier.testTag("shield_status"),
        )
''', '''            .padding(horizontal = if (compact) 4.dp else 16.dp, vertical = if (compact) 0.dp else 8.dp),
    ) {
        if (compact) {
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                TextButton(
                    onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
                    modifier = Modifier.weight(1f).testTag("shield_panel_open"),
                ) {
                    Text(text, color = color, style = MaterialTheme.typography.bodySmall,
                        maxLines = 1, overflow = TextOverflow.Ellipsis,
                        modifier = Modifier.testTag("shield_status"))
                }
                TextButton(onClick = onToggleTools, modifier = Modifier.testTag("landscape_tools_toggle")) {
                    Text(stringResource(if (toolsExpanded) R.string.browser_tools_hide else R.string.browser_tools_show))
                }
            }
        } else {
            Text(
                text = text,
                style = MaterialTheme.typography.bodySmall,
                color = color,
                modifier = Modifier.testTag("shield_status"),
            )
        }
'''),
    ('''        TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
            modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }
''', '''        if (!compact) {
            TextButton(onClick = { keyboard?.hide(); focus.clearFocus(force = true); panel = true },
                modifier = Modifier.testTag("shield_panel_open")) { Text(stringResource(R.string.shield_details)) }
        }
'''),
]), ("app/src/main/res/values/strings.xml", [
    ('''    <string name="shield_details">Shield details</string>
''', '''    <string name="shield_details">Shield details</string>
    <string name="browser_tools_show">Tools ▾</string>
    <string name="browser_tools_hide">Hide tools ▴</string>
'''),
])])
