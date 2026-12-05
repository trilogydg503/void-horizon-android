package com.voidhorizon.browser.ui

import android.content.ClipboardManager
import android.content.Context
import android.content.pm.ActivityInfo
import androidx.activity.compose.BackHandler
import androidx.activity.compose.LocalActivity
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawingPadding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.contextmenu.builder.item
import androidx.compose.foundation.text.contextmenu.modifier.appendTextContextMenuComponents
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.onFocusChanged
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextRange
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.view.WindowCompat
import androidx.core.view.WindowInsetsCompat
import androidx.core.view.WindowInsetsControllerCompat
import com.voidhorizon.browser.R
import com.voidhorizon.browser.browser.AddressField
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.InlineAutocomplete
import com.voidhorizon.browser.browser.InlineCompletion
import com.voidhorizon.browser.browser.LoadFailure
import com.voidhorizon.browser.browser.LocalNetworkAccess
import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.ImageFetch
import com.voidhorizon.browser.browser.ImageNotice
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.profile.BookmarkRules
import com.voidhorizon.browser.profile.BookmarkStore
import com.voidhorizon.browser.print.PrintSelectionDelegate
import com.voidhorizon.browser.profile.HistoryStore
import org.mozilla.geckoview.GeckoView

@Composable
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
    DownloadSaveAsPicker(downloads)
    CapturePermissionPrompt(tab)
    PagePromptDialog(tab)
    // Slice 10a: Download image / Copy image, one fetch at a time.
    val images = remember(engine, downloads) { ImageFetch(engine, downloads) }
    LinkMenuDialog(tab, tabs, images)

    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        BoxWithConstraints(
            modifier = if (tab.fullScreen) Modifier.fillMaxSize() else Modifier
                .fillMaxSize().safeDrawingPadding().imePadding(),
        ) {
            // Secondary tools start collapsed in every orientation, so the page keeps the space.
            var toolsExpanded by remember { mutableStateOf(false) }
            BackHandler(enabled = !tab.fullScreen && !tab.find.open && toolsExpanded) {
                toolsExpanded = false
            }
            val chromeHeight = maxHeight * 0.65f
            Column(Modifier.fillMaxSize()) {
                if (!tab.fullScreen) {
                    // Bound chrome in short/IME windows; every tool remains reachable by scrolling.
                    Column(
                        Modifier.fillMaxWidth().heightIn(max = chromeHeight)
                            .verticalScroll(rememberScrollState()).testTag("browser_chrome"),
                    ) {
                        if (tab.isPrivate) PrivateTabNotice()
                        Toolbar(tab, tabs, bookmarks, history)
                        if (tab.httpConnection) {
                            Text(stringResource(R.string.connection_http), Modifier.padding(horizontal = 12.dp).testTag("connection_http"),
                                color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodyMedium)
                        }
                        ShieldStrip(engine, tab, toolsExpanded) { toolsExpanded = !toolsExpanded }
                        if (tab.pdf.showing) PdfDocumentNotice()
                        if (toolsExpanded) {
                            FlowRow(verticalArrangement = Arrangement.Center) {
                                SearchOptions(tab.searchSettings)
                                PageDisplayButton(engine.pageDisplay)
                                AppearanceButton(engine.appearance)
                                BookmarkButtons(tab, tabs, bookmarks)
                                HistoryButton(tabs, history)
                            }
                            FlowRow(verticalArrangement = Arrangement.Center) {
                                SitePermissionsButton(tab)
                                FindButton(tab)
                                PageShareButton(tab)
                                DownloadsButton(downloads)
                            }
                        }
                        if (tab.find.open) FindBar(tab.find)
                        if (tab.loading) {
                            LinearProgressIndicator(
                                progress = { tab.progress / 100f },
                                modifier = Modifier.fillMaxWidth(),
                            )
                        }
                        if (!tab.httpWarning) {
                            tab.notice?.let {
                                NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit,
                                    onSwitch = { target -> tab.dismissNotice(); tabs.select(target) },
                                    onOpenHttp = tab::openOverHttp, onAllowLocalNetwork = tab::allowLocalNetwork)
                            }
                        }
                        DownloadStatus(downloads, tab.isPrivate)
                        SessionNotice(tabs.sessionStore)
                    }
                }
                Box(modifier = Modifier.weight(1f).fillMaxWidth().testTag("browser_page")) {
                    if (tab.started) {
                        GeckoHost(tab)
                        if (tab.pendingUrl != null) {
                            Text(
                                text = stringResource(if (!engine.storedPermissionsCleared) R.string.waiting_for_permissions else R.string.waiting_for_shield),
                                modifier = Modifier.align(Alignment.Center).padding(24.dp),
                                color = MaterialTheme.colorScheme.onSurfaceVariant,
                            )
                        }
                    } else {
                        NewTabPanel(versionName, engine.engineUpdate) { tab.submit(MOZILLA_ADVISORIES) }
                    }
                }
            }
        }
    }
}

@Composable
private fun Toolbar(tab: BrowserTab, tabs: TabManager, bookmarks: BookmarkStore, history: HistoryStore) {
    var tabsPanel by remember { mutableStateOf(false) }
    if (tabsPanel) TabsPanel(tabs) { tabsPanel = false }
    var editing by remember { mutableStateOf(false) }
    var text by remember { mutableStateOf(TextFieldValue("")) }
    // BUG-014: the focusing tap's caret placement must not undo select-all.
    var keepSelectAll by remember { mutableStateOf(false) }
    // The inline completion on show, if any; Go on exactly its text opens its address.
    var inline by remember { mutableStateOf<InlineCompletion?>(null) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    val addressLabel = stringResource(R.string.cd_address_bar)
    val pasteAndGoLabel = stringResource(R.string.paste_and_go)
    val context = LocalContext.current

    ResponsiveToolbar(
        modifier = Modifier.fillMaxWidth().padding(horizontal = 4.dp, vertical = 4.dp),
    ) {
        NavButton("←", stringResource(R.string.cd_back), enabled = tab.canGoBack, onClick = tab::goBack)
        NavButton("→", stringResource(R.string.cd_forward), enabled = tab.canGoForward, onClick = tab::goForward)
        OutlinedTextField(
            value = if (editing) text else TextFieldValue(tab.url),
            onValueChange = { value ->
                if (keepSelectAll && value.text == text.text) {
                    text = value.copy(selection = TextRange(0, value.text.length))
                } else {
                    // Local only and never in private tabs, like the rows (InlineAutocomplete).
                    val complete = !tab.isPrivate && tab.searchSettings.inlineCompletion
                    val (field, shown) = InlineAutocomplete.edit(text.toField(), inline, value.toField()) { typed ->
                        if (complete) {
                            InlineAutocomplete.completion(typed, bookmarks.bookmarks, history.entries, System.currentTimeMillis())
                        } else {
                            null
                        }
                    }
                    text = if (field == value.toField()) value else field.toValue()
                    inline = shown
                }
                keepSelectAll = false
            },
            singleLine = true,
            placeholder = { Text(stringResource(R.string.address_hint), maxLines = 1, overflow = TextOverflow.Ellipsis) },
            keyboardOptions = KeyboardOptions(
                keyboardType = KeyboardType.Uri,
                imeAction = ImeAction.Go,
                autoCorrectEnabled = false,
            ),
            keyboardActions = KeyboardActions(onGo = {
                tab.submit(inline?.takeIf { it.text == text.text }?.url ?: text.text)
                inline = null
                editing = false
                keyboard?.hide()
                focus.clearFocus(force = true)
            }),
            textStyle = MaterialTheme.typography.bodyMedium,
            modifier = Modifier
                .testTag("address_bar")
                .semantics { contentDescription = addressLabel }
                // Paste and go (desktop 76d2d83): offered only while the clipboard holds text; its
                // description is checked, the text itself is read only after the tap.
                .appendTextContextMenuComponents {
                    if (clipboardHasText(context)) {
                        item(key = PasteAndGoKey, label = pasteAndGoLabel) {
                            close()
                            if (tab.pasteAndGo(clipboardText(context))) {
                                inline = null
                                editing = false
                                keyboard?.hide()
                                focus.clearFocus(force = true)
                            }
                        }
                    }
                }
                .onFocusChanged { state ->
                    if (state.isFocused && !editing) {
                        // BUG-002: select all so typing replaces the current address.
                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))
                        editing = true
                        keepSelectAll = true
                        inline = null
                    } else if (!state.isFocused) {
                        editing = false
                        keepSelectAll = false
                        inline = null
                    }
                },
        )
        if (tab.loading) {
            NavButton("✕", stringResource(R.string.cd_stop), enabled = true, onClick = tab::stop)
        } else {
            NavButton("↻", stringResource(R.string.cd_reload), enabled = tab.started, onClick = tab::reload)
        }
        TabsButton(tabs.tabs.size) {
            keyboard?.hide()
            focus.clearFocus(force = true)
            tabsPanel = true
        }
    }
    // Slice 5: local only, never in private tabs, and only once the user changed the address.
    // The rows follow what was typed, not an inline completion's highlighted tail.
    val typed = inline?.takeIf { it.text == text.text }?.let { text.text.take(it.typedLength) } ?: text.text
    if (editing && !tab.isPrivate && tab.searchSettings.suggestions && text.text != tab.url) {
        AddressSuggestionRows(typed, bookmarks, history) { url ->
            tab.submit(url)
            editing = false
            keyboard?.hide()
            focus.clearFocus(force = true)
        }
    }
}

/** Menu key for Paste and go in the address bar's text toolbar. */
private object PasteAndGoKey

/** Reads only the clip's description (no clipboard-access notice): is there text to paste? */
private fun clipboardHasText(context: Context): Boolean =
    context.getSystemService(ClipboardManager::class.java)?.primaryClipDescription?.hasMimeType("text/*") == true

/** The first clip item as text, or its URI; never coerces content (no stream is opened). */
private fun clipboardText(context: Context): CharSequence? =
    context.getSystemService(ClipboardManager::class.java)?.primaryClip
        ?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.let { it.text ?: it.uri?.toString() }

private fun TextFieldValue.toField() =
    AddressField(text, selection.start, selection.end, composition?.min ?: -1, composition?.max ?: -1)

private fun AddressField.toValue() =
    TextFieldValue(text, TextRange(start, end), if (composeStart >= 0) TextRange(composeStart, composeEnd) else null)

/** ☆/★ saves or removes the current page; Bookmarks opens the manager. */
@Composable
private fun BookmarkButtons(tab: BrowserTab, tabs: TabManager, store: BookmarkStore) {
    var panel by remember { mutableStateOf(false) }
    if (panel) BookmarksPanel(store, tabs) { panel = false }
    val saved = store.find(tab.url)
    val label = stringResource(if (saved != null) R.string.bookmark_remove else R.string.bookmark_add)
    TextButton(
        onClick = {
            if (saved != null) store.remove(saved.id) else store.add(tab.url, if (tab.loading) null else tab.title)
        },
        enabled = !tab.isPrivate && tab.started && BookmarkRules.acceptableUrl(tab.url),
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)
            .semantics { contentDescription = label }
            .testTag("bookmark_toggle"),
    ) { Text(if (saved != null) "★" else "☆", style = MaterialTheme.typography.titleLarge) }
    TextButton(onClick = { panel = true }, modifier = Modifier.testTag("bookmarks_open")) {
        Text(stringResource(R.string.bookmarks_open))
    }
}

/** Opens the history panel. */
@Composable
private fun HistoryButton(tabs: TabManager, store: HistoryStore) {
    var panel by remember { mutableStateOf(false) }
    if (panel) HistoryPanel(store, tabs) { panel = false }
    TextButton(onClick = { panel = true }, modifier = Modifier.testTag("history_open")) {
        Text(stringResource(R.string.history_open))
    }
}

@Composable
private fun TabsButton(count: Int, onClick: () -> Unit) {
    val label = stringResource(R.string.cd_tabs, count)
    TextButton(
        onClick = onClick,
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)
            .semantics { contentDescription = label }
            .testTag("tabs_open"),
    ) {
        Text(
            if (count > 99) "∞" else count.toString(),
            style = MaterialTheme.typography.titleMedium,
            modifier = Modifier
                .border(1.5.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(6.dp))
                .padding(horizontal = 6.dp, vertical = 1.dp),
        )
    }
}

@Composable
private fun NavButton(glyph: String, label: String, enabled: Boolean, onClick: () -> Unit) {
    TextButton(
        onClick = onClick,
        enabled = enabled,
        contentPadding = PaddingValues(0.dp),
        modifier = Modifier
            .width(48.dp).heightIn(min = 48.dp)
            .semantics { contentDescription = label },
    ) {
        Text(glyph, style = MaterialTheme.typography.titleLarge)
    }
}

@Composable
private fun ShieldStrip(
    engine: BrowserEngine,
    tab: BrowserTab,
    toolsExpanded: Boolean,
    onToggleTools: () -> Unit,
) {
    var panel by remember { mutableStateOf(false) }
    var inspecting by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current
    val keyboard = LocalSoftwareKeyboardController.current
    if (panel) ShieldPanel(engine, tab, inspect = { panel = false; inspecting = true }) { panel = false }
    if (inspecting) RequestInspectorSheet(engine, tab) { inspecting = false }
    val openPanel = { keyboard?.hide(); focus.clearFocus(force = true); panel = true }
    val status = engine.shield
    val text = when {
        status is ShieldStatus.Starting -> stringResource(R.string.shield_starting)
        status is ShieldStatus.Active && status.ruleset == "none" -> stringResource(R.string.shield_active_none)
        status is ShieldStatus.Active -> when {
            tab.pdf.showing -> stringResource(R.string.pdf_shield_status)
            !engine.protection.connected || tab.protection.state?.url != tab.url -> stringResource(R.string.shield_ready_strip)
            tab.protection.state?.off == true -> stringResource(R.string.shield_site_off_strip)
            engine.updates.lists?.strict == true -> stringResource(R.string.shield_on_strip_strict)
            else -> stringResource(R.string.shield_on_strip)
        }
        engine.continueWithoutShield -> stringResource(R.string.shield_unprotected)
        status is ShieldStatus.Failed -> stringResource(R.string.shield_failed, status.reason)
        else -> ""
    }
    val color = if (status is ShieldStatus.Failed) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.secondary
    Column(
        modifier = Modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface)
            .padding(horizontal = 4.dp),
    ) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = openPanel, modifier = Modifier.weight(1f).testTag("shield_panel_open")) {
                // A failure reason stays readable; the normal states fit one line.
                Text(text, color = color, style = MaterialTheme.typography.bodySmall,
                    maxLines = if (status is ShieldStatus.Failed) 3 else 1, overflow = TextOverflow.Ellipsis,
                    modifier = Modifier.testTag("shield_status"))
            }
            TextButton(onClick = onToggleTools, modifier = Modifier.testTag("tools_toggle")) {
                Text(stringResource(if (toolsExpanded) R.string.browser_tools_hide else R.string.browser_tools_show))
            }
        }
        if (!engine.storedPermissionsCleared) {
            Text(
                stringResource(if (engine.storedPermissionsFailed) R.string.permissions_startup_failed else R.string.permissions_startup_checking),
                color = if (engine.storedPermissionsFailed) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.testTag("permissions_startup_status"),
            )
            if (engine.storedPermissionsFailed) {
                TextButton(onClick = engine::retryStoredPermissions, modifier = Modifier.testTag("permissions_startup_retry")) {
                    Text(stringResource(R.string.permissions_startup_retry))
                }
            }
        }
        // Tools lists Shield details too; tapping the status above opens the same panel.
        if (toolsExpanded) {
            TextButton(onClick = openPanel, modifier = Modifier.testTag("tools_shield_details")) {
                Text(stringResource(R.string.shield_details))
            }
        }
        if (status is ShieldStatus.Failed) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                TextButton(onClick = engine::retryShield) { Text(stringResource(R.string.shield_retry)) }
                if (!engine.continueWithoutShield) {
                    TextButton(onClick = engine::chooseContinueWithoutShield) {
                        Text(stringResource(R.string.shield_continue))
                    }
                }
            }
        }
    }
}

@Composable
private fun NoticeCard(
    notice: TabNotice,
    onDismiss: () -> Unit,
    onReload: () -> Unit,
    onOpenShared: (String) -> Unit,
    onSwitch: (BrowserTab) -> Unit,
    onOpenHttp: () -> Unit = {},
    onAllowLocalNetwork: () -> Unit = {},
) {
    val appName = stringResource(R.string.app_name)
    val message = when (notice) {
        is TabNotice.SeparateNetwork -> when (notice.network) {
            AddressResult.Network.TOR -> stringResource(R.string.notice_onion)
            AddressResult.Network.I2P -> stringResource(R.string.notice_i2p)
        }
        is TabNotice.ExternalSchemeBlocked -> stringResource(R.string.notice_external, notice.scheme)
        is TabNotice.UnsupportedScheme -> stringResource(R.string.notice_unsupported, notice.scheme)
        TabNotice.NoSearchProvider -> stringResource(R.string.notice_no_search)
        TabNotice.InvalidAddress -> stringResource(R.string.notice_invalid_address)
        is TabNotice.Shared -> stringResource(if (notice.isLink) R.string.notice_shared_link else R.string.notice_shared_text, notice.text)
        TabNotice.TabLimit -> stringResource(R.string.notice_tab_limit, TabManager.MAX_TABS)
        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)
        TabNotice.PasteTooLong -> stringResource(R.string.notice_paste_too_long)
        is TabNotice.OpenedInTab -> stringResource(if (notice.tab.isPrivate) R.string.notice_opened_private_tab else R.string.notice_opened_tab)
        TabNotice.OpenTabLimit -> stringResource(R.string.notice_open_tab_limit, TabManager.MAX_TABS)
        is TabNotice.Image -> imageMessage(notice)
        TabNotice.Crashed -> stringResource(R.string.notice_crashed)
        is TabNotice.LoadFailed -> if (notice.httpFallback != null) stringResource(R.string.notice_local_http) else when (notice.kind) {
            LoadFailure.OFFLINE -> stringResource(R.string.notice_load_offline)
            LoadFailure.UNKNOWN_HOST -> stringResource(R.string.notice_load_unknown_host)
            LoadFailure.CONNECTION -> stringResource(R.string.notice_load_connection)
            LoadFailure.INSECURE_CONNECTION -> stringResource(R.string.notice_load_insecure)
            LoadFailure.NO_SECURE_VERSION -> stringResource(R.string.notice_load_no_https)
            LoadFailure.REDIRECT_LOOP -> stringResource(R.string.notice_load_redirect_loop)
            LoadFailure.LOCAL_NETWORK -> when (notice.localNetwork) {
                LocalNetworkAccess.MISSING -> stringResource(R.string.notice_local_network_missing, appName)
                LocalNetworkAccess.REFUSED -> stringResource(R.string.notice_local_network_refused, appName)
                else -> stringResource(R.string.notice_local_network_blocked, notice.code)
            }
            LoadFailure.OTHER -> stringResource(R.string.notice_load_other, notice.code)
        }
    }
    if (notice is TabNotice.OpenedInTab) {
        // Informational only: it goes away by itself; the new tab stays in the tab list.
        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }
    }
    if (notice is TabNotice.Image && notice.kind != ImageNotice.FETCHING) {
        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }
    }
    Surface(
        color = MaterialTheme.colorScheme.surfaceVariant,
        modifier = Modifier
            .fillMaxWidth()
            .padding(8.dp)
            .testTag("notice"),
    ) {
        Column(modifier = Modifier.padding(12.dp)) {
            Text(message, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurface)
            // BUG-110: up to three actions; they wrap instead of clipping at large font sizes.
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (notice == TabNotice.Crashed) {
                    TextButton(onClick = onReload) { Text(stringResource(R.string.cd_reload)) }
                }
                if (notice is TabNotice.Shared) {
                    TextButton(onClick = { onOpenShared(notice.text) }, modifier = Modifier.testTag("notice_open_shared")) {
                        Text(stringResource(if (notice.isLink) R.string.notice_open else R.string.notice_search))
                    }
                }
                if (notice is TabNotice.LoadFailed && notice.httpFallback != null) {
                    TextButton(onClick = onOpenHttp, modifier = Modifier.testTag("notice_open_http")) {
                        Text(stringResource(R.string.notice_open_http))
                    }
                }
                if (notice is TabNotice.LoadFailed && notice.localNetwork == LocalNetworkAccess.MISSING) {
                    TextButton(onClick = onAllowLocalNetwork, modifier = Modifier.testTag("notice_allow_local_network")) {
                        Text(stringResource(R.string.notice_allow_local_network))
                    }
                }
                if (notice is TabNotice.LoadFailed) {
                    TextButton(onClick = onReload, modifier = Modifier.testTag("notice_retry")) {
                        Text(stringResource(R.string.notice_retry))
                    }
                }
                if (notice is TabNotice.OpenedInTab) {
                    TextButton(onClick = { onSwitch(notice.tab) }, modifier = Modifier.testTag("notice_switch")) {
                        Text(stringResource(R.string.notice_switch))
                    }
                }
                TextButton(onClick = onDismiss) { Text(stringResource(R.string.notice_dismiss)) }
            }
        }
    }
}

@Composable
private fun imageMessage(notice: TabNotice.Image): String = when (notice.kind) {
    ImageNotice.FETCHING -> stringResource(R.string.notice_image_fetching)
    ImageNotice.COPIED -> stringResource(R.string.notice_image_copied)
    ImageNotice.BLOCKED -> stringResource(R.string.notice_image_blocked)
    ImageNotice.SHIELD_UNAVAILABLE -> stringResource(R.string.notice_image_shield)
    ImageNotice.PAGE_CHANGED -> stringResource(R.string.notice_image_page_changed)
    ImageNotice.INSECURE -> stringResource(R.string.notice_image_insecure)
    ImageNotice.HTTP_ERROR -> stringResource(R.string.notice_image_http, notice.code)
    ImageNotice.FAILED -> stringResource(R.string.notice_image_failed)
    ImageNotice.NOT_COPYABLE -> stringResource(R.string.notice_image_not_copyable)
    ImageNotice.TOO_LARGE -> stringResource(R.string.notice_image_too_large)
    ImageNotice.BUSY -> stringResource(R.string.notice_image_busy)
    ImageNotice.DOWNLOAD_WAITING -> stringResource(R.string.notice_image_download_waiting)
}

/**
 * BUG-017: in page fullscreen the system bars hide (a swipe shows them briefly) and a
 * landscape video turns the screen sideways; leaving fullscreen restores both.
 */
@Composable
private fun FullScreenWindow(fullScreen: Boolean, landscape: Boolean?) {
    val activity = LocalActivity.current ?: return
    LaunchedEffect(fullScreen, landscape) {
        val bars = WindowCompat.getInsetsController(activity.window, activity.window.decorView)
        if (fullScreen) {
            bars.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            bars.hide(WindowInsetsCompat.Type.systemBars())
            activity.requestedOrientation = if (landscape == true) {
                ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
            } else {
                ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
            }
        } else {
            bars.show(WindowInsetsCompat.Type.systemBars())
            activity.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
        }
    }
}

/** Hosts the tab's GeckoSession. The session is owned by the tab, so releasing the view never closes it. */
@Composable
private fun GeckoHost(tab: BrowserTab) {
    val viewRef = remember { arrayOfNulls<GeckoView>(1) }
    // The selection toolbar with Print added; one per view, never left on a session the view let go of.
    val activity = LocalActivity.current
    val selectionDelegate = remember(activity) { activity?.let(::PrintSelectionDelegate) }
    // BUG-004: after Go, keyboard focus belongs to the page (also outside touch mode).
    LaunchedEffect(tab.contentFocusRequest) {
        if (tab.contentFocusRequest > 0) viewRef[0]?.requestFocus()
    }
    AndroidView(
        factory = { context -> GeckoView(context).also { viewRef[0] = it } },
        update = { view ->
            if (view.session !== tab.session) {
                view.session?.let { old -> selectionDelegate?.detachFrom(old) }
                view.setSession(tab.session)
            }
            selectionDelegate?.attachTo(tab.session)
            // Owner decision 2026-10-29: other apps' text actions (Ask Gemini …) only in normal tabs;
            // private tabs keep Copy, Cut, Paste and Select all. Print is in both (owner 2026-12-05).
            (tab.session.selectionActionDelegate as? org.mozilla.geckoview.BasicSelectionActionDelegate)
                ?.enableExternalActions(!tab.isPrivate)
        },
        onRelease = { view ->
            view.session?.let { old -> selectionDelegate?.detachFrom(old) }
            view.releaseSession()
        },
        modifier = Modifier.fillMaxSize(),
    )
}

@Composable
private fun NewTabPanel(
    versionName: String,
    engineUpdate: com.voidhorizon.browser.engine.EngineUpdateCheck,
    openAdvisories: () -> Unit,
) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 24.dp, vertical = 32.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        Text(
            text = stringResource(R.string.app_name),
            style = MaterialTheme.typography.headlineLarge,
            fontWeight = FontWeight.SemiBold,
            color = MaterialTheme.colorScheme.onBackground,
            modifier = Modifier
                .semantics { heading() }
                .testTag("app_name"),
        )
        Text(
            text = stringResource(R.string.tagline),
            style = MaterialTheme.typography.titleMedium,
            color = MaterialTheme.colorScheme.primary,
        )
        Text(
            text = stringResource(R.string.foundation_note),
            style = MaterialTheme.typography.bodyLarge,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        Text(
            text = stringResource(R.string.version_label, versionName),
            modifier = Modifier.testTag("newtab_version"),
            style = MaterialTheme.typography.bodySmall,
            color = MaterialTheme.colorScheme.onSurfaceVariant,
        )
        var licences by remember { mutableStateOf(false) }
        if (licences) LicencesPanel { licences = false }
        TextButton(onClick = { licences = true }, modifier = Modifier.testTag("licences_open")) {
            Text(stringResource(R.string.licences_open))
        }
        EngineUpdateSection(engineUpdate, openAdvisories)
    }
}
