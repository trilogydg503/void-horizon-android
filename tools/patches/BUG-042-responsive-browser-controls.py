"""BUG-042: responsive browser controls, scrollable bounded chrome, and a full-width finder."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ("""import androidx.compose.foundation.layout.Arrangement""",
         """import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll"""),
        ("""import androidx.compose.ui.text.font.FontWeight""",
         """import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow"""),
        ("""@Composable
fun BrowserScreen(
    engine: BrowserEngine,
    tabs: TabManager,
    bookmarks: BookmarkStore,
    history: HistoryStore,
    downloads: DownloadController,
    versionName: String,
) {
    val tab = tabs.selected
    BackHandler(enabled = tab.canGoBack) { tab.goBack() }
    // A tab a page opened returns to its opener once it has no history left.
    BackHandler(enabled = !tab.canGoBack && tab.opener != null) { tabs.close(tab) }
    // Back closes the find bar before it leaves the page.
    BackHandler(enabled = tab.find.open) { tab.find.close() }
    // BUG-017: declared later, so it takes Back first while the page is fullscreen.
    BackHandler(enabled = tab.fullScreen) { tab.exitFullScreen() }
    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)
    PrivateWindow(tabs.tabs.any { it.isPrivate })
    DownloadPrompt(downloads)
    CapturePermissionPrompt(tab)

    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(
            modifier = if (tab.fullScreen) {
                Modifier.fillMaxSize()
            } else {
                Modifier
                    .fillMaxSize()
                    .safeDrawingPadding()
                    .imePadding()
            },
        ) {
            if (!tab.fullScreen) {
                if (tab.isPrivate) PrivateTabNotice()
                Toolbar(tab, tabs)
                ShieldStrip(engine, tab)
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(modifier = Modifier.weight(1f)) { SearchOptions(tab.searchSettings) }
                    BookmarkButtons(tab, tabs, bookmarks)
                    HistoryButton(tabs, history)
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    SitePermissionsButton(tab)
                    FindButton(tab)
                    DownloadsButton(downloads)
                }
                if (tab.find.open) FindBar(tab.find)
                if (tab.loading) {
                    LinearProgressIndicator(
                        progress = { tab.progress / 100f },
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }
                DownloadStatus(downloads)
                SessionNotice(tabs.sessionStore)
            }
            Box(modifier = Modifier.weight(1f).fillMaxWidth()) {
                if (tab.started) {
                    GeckoHost(tab)
                    if (tab.pendingUrl != null) {
                        Text(
                            text = stringResource(R.string.waiting_for_shield),
                            modifier = Modifier.align(Alignment.Center).padding(24.dp),
                            color = MaterialTheme.colorScheme.onSurfaceVariant,
                        )
                    }
                } else {
                    NewTabPanel(versionName)
                }
            }
        }
    }
}

""",
         """@Composable
fun BrowserScreen(
    engine: BrowserEngine,
    tabs: TabManager,
    bookmarks: BookmarkStore,
    history: HistoryStore,
    downloads: DownloadController,
    versionName: String,
) {
    val tab = tabs.selected
    BackHandler(enabled = tab.canGoBack) { tab.goBack() }
    // A tab a page opened returns to its opener once it has no history left.
    BackHandler(enabled = !tab.canGoBack && tab.opener != null) { tabs.close(tab) }
    // Back closes the find bar before it leaves the page.
    BackHandler(enabled = tab.find.open) { tab.find.close() }
    // BUG-017: declared later, so it takes Back first while the page is fullscreen.
    BackHandler(enabled = tab.fullScreen) { tab.exitFullScreen() }
    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)
    PrivateWindow(tabs.tabs.any { it.isPrivate })
    DownloadPrompt(downloads)
    CapturePermissionPrompt(tab)

    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        BoxWithConstraints(
            modifier = if (tab.fullScreen) Modifier.fillMaxSize() else Modifier
                .fillMaxSize().safeDrawingPadding().imePadding(),
        ) {
            Column(Modifier.fillMaxSize()) {
                if (!tab.fullScreen) {
                    // Bound chrome in short/IME windows; every tool remains reachable by scrolling.
                    Column(
                        Modifier.fillMaxWidth().heightIn(max = maxHeight * 0.65f)
                            .verticalScroll(rememberScrollState()).testTag("browser_chrome"),
                    ) {
                        if (tab.isPrivate) PrivateTabNotice()
                        Toolbar(tab, tabs)
                        ShieldStrip(engine, tab)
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
                        if (tab.find.open) FindBar(tab.find)
                        if (tab.loading) {
                            LinearProgressIndicator(
                                progress = { tab.progress / 100f },
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                        tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }
                        DownloadStatus(downloads)
                        SessionNotice(tabs.sessionStore)
                    }
                }
                Box(modifier = Modifier.weight(1f).fillMaxWidth().testTag("browser_page")) {
                    if (tab.started) {
                        GeckoHost(tab)
                        if (tab.pendingUrl != null) {
                            Text(
                                text = stringResource(R.string.waiting_for_shield),
                                modifier = Modifier.align(Alignment.Center).padding(24.dp),
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    } else {
                        NewTabPanel(versionName)
                    }
                }
            }
        }
    }
}

"""),
        ("""    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 4.dp, vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        NavButton""",
         """    ResponsiveToolbar(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp, vertical = 4.dp),
    ) {
        NavButton"""),
        ("""placeholder = { Text(stringResource(R.string.address_hint)) },""",
         """placeholder = { Text(stringResource(R.string.address_hint), maxLines = 1, overflow = TextOverflow.Ellipsis) },"""),
        ("""            modifier = Modifier
                .weight(1f)
                .testTag("address_bar")""",
         """            modifier = Modifier
                .testTag("address_bar")"""),
        ("""        enabled = !tab.isPrivate && tab.started && BookmarkRules.acceptableUrl(tab.url),
        modifier = Modifier
            .size(48.dp)""",
         """        enabled = !tab.isPrivate && tab.started && BookmarkRules.acceptableUrl(tab.url),
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)"""),
        ("""        onClick = onClick,
        modifier = Modifier
            .size(48.dp)
            .semantics { contentDescription = label }
            .testTag("tabs_open"),""",
         """        onClick = onClick,
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)
            .semantics { contentDescription = label }
            .testTag("tabs_open"),"""),
        ("""        enabled = enabled,
        modifier = Modifier
            .size(48.dp)
            .semantics { contentDescription = label },""",
         """        enabled = enabled,
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)
            .semantics { contentDescription = label },"""),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/FindBar.kt", [
        ("""import androidx.compose.foundation.layout.Row""",
         """import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.heightIn"""),
        ("""@Composable
fun FindBar(find: FindInPage) {
    val focus = remember { FocusRequester() }
    val keyboard = LocalSoftwareKeyboardController.current
    var text by remember { mutableStateOf(find.query) }
    LaunchedEffect(Unit) { focus.requestFocus() }
    val fieldLabel = stringResource(R.string.find_hint)
    val count = find.matches?.let { if (it.total == 0) stringResource(R.string.find_none) else stringResource(R.string.find_count, it.current, it.total) }.orEmpty()

    Row(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        OutlinedTextField(
            value = text,
            onValueChange = { value ->
                text = value.take(FindInPage.MAX_QUERY)
                find.search(text)
            },
            singleLine = true,
            placeholder = { Text(fieldLabel) },
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search, autoCorrectEnabled = false),
            keyboardActions = KeyboardActions(onSearch = { find.next() }),
            textStyle = MaterialTheme.typography.bodyMedium,
            modifier = Modifier
                .weight(1f)
                .focusRequester(focus)
                .testTag("find_field")
                .semantics { contentDescription = fieldLabel },
        )
        Text(
            count,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier
                .padding(horizontal = 6.dp)
                .testTag("find_count")
                .semantics { liveRegion = LiveRegionMode.Polite },
        )
        FindAction("↑", stringResource(R.string.cd_find_previous), "find_previous", find::previous)
        FindAction("↓", stringResource(R.string.cd_find_next), "find_next", find::next)
        val matchCase = stringResource(R.string.cd_find_match_case)
        TextButton(
            onClick = find::toggleMatchCase,
            modifier = Modifier
                .size(48.dp)
                .testTag("find_match_case")
                .semantics { contentDescription = matchCase; selected = find.matchCase },
        ) {
            Text(
                "Aa",
                fontWeight = if (find.matchCase) FontWeight.Bold else FontWeight.Normal,
                color = if (find.matchCase) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
            )
        }
        FindAction("✕", stringResource(R.string.cd_find_close), "find_close") {
            keyboard?.hide()
            find.close()
        }
    }
}

""",
         """@Composable
fun FindBar(find: FindInPage) {
    val focus = remember { FocusRequester() }
    val keyboard = LocalSoftwareKeyboardController.current
    var text by remember { mutableStateOf(find.query) }
    LaunchedEffect(Unit) { focus.requestFocus() }
    val fieldLabel = stringResource(R.string.find_hint)
    val count = find.matches?.let { if (it.total == 0) stringResource(R.string.find_none) else stringResource(R.string.find_count, it.current, it.total) }.orEmpty()

    Column(modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp)) {
        OutlinedTextField(
            value = text,
            onValueChange = { value ->
                text = value.take(FindInPage.MAX_QUERY)
                find.search(text)
            },
            singleLine = true,
            placeholder = { Text(fieldLabel) },
            keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search, autoCorrectEnabled = false),
            keyboardActions = KeyboardActions(onSearch = { find.next() }),
            textStyle = MaterialTheme.typography.bodyMedium,
            modifier = Modifier
                .fillMaxWidth()
                .focusRequester(focus)
                .testTag("find_field")
                .semantics { contentDescription = fieldLabel },
        )
        FlowRow(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(
                count,
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier
                    .padding(horizontal = 6.dp)
                    .testTag("find_count")
                    .semantics { liveRegion = LiveRegionMode.Polite },
            )
            FindAction("↑", stringResource(R.string.cd_find_previous), "find_previous", find::previous)
            FindAction("↓", stringResource(R.string.cd_find_next), "find_next", find::next)
            val matchCase = stringResource(R.string.cd_find_match_case)
            TextButton(
                onClick = find::toggleMatchCase,
                contentPadding = PaddingValues(0.dp),
                modifier = Modifier
                    .width(48.dp).heightIn(min = 48.dp)
                    .testTag("find_match_case")
                    .semantics { contentDescription = matchCase; selected = find.matchCase },
            ) {
                Text(
                    "Aa",
                    fontWeight = if (find.matchCase) FontWeight.Bold else FontWeight.Normal,
                    color = if (find.matchCase) MaterialTheme.colorScheme.primary else MaterialTheme.colorScheme.onSurfaceVariant,
                )
            }
            FindAction("✕", stringResource(R.string.cd_find_close), "find_close") {
                keyboard?.hide()
                find.close()
            }
        }
    }
}

"""),
        ("""        onClick = onClick,
        modifier = Modifier
            .size(48.dp)""",
         """        onClick = onClick,
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)"""),
    ]),
])
