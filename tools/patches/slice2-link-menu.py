"""Desktop-parity Slice 2: the long-press menu for page links and images.

Before this, a long-press on a link or image did nothing: the tab set no
ContentDelegate.onContextMenu (text selection already works through GeckoView's built-in
selection toolbar). The tab now turns the engine's context element into a LinkMenu (new file,
pure rules) and BrowserScreen shows it in a trusted dialog (new LinkMenuDialog.kt):
Open in new tab / private tab, Copy link / link text, Open image in new tab, Copy image
address. A tab opened from the menu is added after the current one, unselected, and loads only
when selected (TabManager.openInBackground); the current tab shows a notice with Switch.
"""
from patch_support import apply

TAB = 'app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt'

apply([
    (TAB, [
        (
            '    data object PrivateHttpBlocked : TabNotice\n'
            '}\n',
            '    data object PrivateHttpBlocked : TabNotice\n'
            '\n'
            '    /** A long-press "Open in new tab" added [tab]; it loads when selected. */\n'
            '    data class OpenedInTab(val tab: BrowserTab) : TabNotice\n'
            '\n'
            '    /** A long-press open found every tab slot in use. */\n'
            '    data object OpenTabLimit : TabNotice\n'
            '}\n',
        ),
        (
            '    val find = FindInPage { session.takeIf { open } }\n',
            '    val find = FindInPage { session.takeIf { open } }\n'
            '\n'
            '    /** Long-press menu for a link or image (Slice 2); closes on navigation, tab switch, close and crash. */\n'
            '    var linkMenu: LinkMenu? by mutableStateOf(null)\n'
            '        private set\n'
            '\n'
            '    fun dismissLinkMenu() {\n'
            '        linkMenu = null\n'
            '    }\n',
        ),
        (
            '        prompts.close()\n'
            '        find.close()\n',
            '        prompts.close()\n'
            '        linkMenu = null\n'
            '        find.close()\n',
        ),
        (
            '    fun notifyTabLimit() {\n'
            '        notice = TabNotice.TabLimit\n'
            '    }\n',
            '    fun notifyTabLimit() {\n'
            '        notice = TabNotice.TabLimit\n'
            '    }\n'
            '\n'
            '    /** Result of a long-press open: the new tab, or null at the tab limit. */\n'
            '    fun notifyOpened(tab: BrowserTab?) {\n'
            '        notice = if (tab == null) TabNotice.OpenTabLimit else TabNotice.OpenedInTab(tab)\n'
            '    }\n',
        ),
        (
            '        prompts.reset()\n'
            '        find.close()\n'
            '        media.release(session)\n',
            '        prompts.reset()\n'
            '        linkMenu = null\n'
            '        find.close()\n'
            '        media.release(session)\n',
        ),
        (
            '                prompts.pageStarted()\n',
            '                prompts.pageStarted()\n'
            '                linkMenu = null\n',
        ),
        (
            '                prompts.reset()\n'
            '                find.close()\n'
            '                notice = TabNotice.Crashed\n',
            '                prompts.reset()\n'
            '                linkMenu = null\n'
            '                find.close()\n'
            '                notice = TabNotice.Crashed\n',
        ),
        (
            '            if (session === this@BrowserTab.session) this@BrowserTab.fullScreen = fullScreen\n'
            '        }\n',
            '            if (session === this@BrowserTab.session) this@BrowserTab.fullScreen = fullScreen\n'
            '        }\n'
            '\n'
            '        /** Slice 2: a long-pressed link or image. A page that cancels `contextmenu` gets no call. */\n'
            '        override fun onContextMenu(\n'
            '            session: GeckoSession,\n'
            '            screenX: Int,\n'
            '            screenY: Int,\n'
            '            element: GeckoSession.ContentDelegate.ContextElement,\n'
            '        ) {\n'
            '            if (session !== this@BrowserTab.session || !open || prompts.request != null) return\n'
            '            val image = element.srcUri.takeIf { element.type == GeckoSession.ContentDelegate.ContextElement.TYPE_IMAGE }\n'
            '            linkMenu = LinkMenu.from(element.linkUri, element.linkText, image)\n'
            '        }\n',
        ),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt', [
        (
            '        tabs += tab\n'
            '        selected.permissions.invalidate()\n'
            '        selected.find.close()\n',
            '        tabs += tab\n'
            '        selected.permissions.invalidate()\n'
            '        selected.find.close()\n'
            '        selected.dismissLinkMenu()\n',
        ),
        (
            '    fun select(tab: BrowserTab) {\n'
            '        if (tab in tabs) {\n'
            '            if (selected !== tab) {\n'
            '                selected.permissions.invalidate()\n'
            '                selected.find.close()\n',
            '    /**\n'
            '     * A link or image the user chose to open from a page\'s long-press menu (Slice 2): a new\n'
            '     * tab right after [from], not selected. It loads only when selected, like a restored tab,\n'
            '     * so nothing plays, reaches the network or enters history before the user switches.\n'
            '     * A private tab opens only private tabs. [address] is already a normalized web address.\n'
            '     */\n'
            '    fun openInBackground(address: String, privateMode: Boolean, from: BrowserTab): BrowserTab? {\n'
            '        if (from !in tabs) return null\n'
            '        if (!canOpen) { from.notifyOpened(null); return null }\n'
            '        val mode = privateMode || from.isPrivate\n'
            '        val tab = create(opener = from.takeIf { it.isPrivate == mode }, fromPage = false, privateMode = mode)\n'
            '        tab.prepareRestore(address, "")\n'
            '        tabs.add(tabs.indexOf(from) + 1, tab)\n'
            '        from.notifyOpened(tab)\n'
            '        saveSession()\n'
            '        return tab\n'
            '    }\n'
            '\n'
            '    fun select(tab: BrowserTab) {\n'
            '        if (tab in tabs) {\n'
            '            if (selected !== tab) {\n'
            '                selected.permissions.invalidate()\n'
            '                selected.find.close()\n'
            '                selected.dismissLinkMenu()\n',
        ),
        (
            '        tabs.add(tabs.indexOf(opener) + 1, tab)\n'
            '        selected.permissions.invalidate()\n'
            '        selected.find.close()\n',
            '        tabs.add(tabs.indexOf(opener) + 1, tab)\n'
            '        selected.permissions.invalidate()\n'
            '        selected.find.close()\n'
            '        selected.dismissLinkMenu()\n',
        ),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt', [
        (
            '    PagePromptDialog(tab)\n',
            '    PagePromptDialog(tab)\n'
            '    LinkMenuDialog(tab, tabs)\n',
        ),
        (
            'tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }',
            'tab.notice?.let {\n'
            '                                NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit,\n'
            '                                    onSwitch = { target -> tab.dismissNotice(); tabs.select(target) })\n'
            '                            }',
        ),
        (
            'private fun NoticeCard(notice: TabNotice, onDismiss: () -> Unit, onReload: () -> Unit, onOpenShared: (String) -> Unit) {\n',
            'private fun NoticeCard(\n'
            '    notice: TabNotice,\n'
            '    onDismiss: () -> Unit,\n'
            '    onReload: () -> Unit,\n'
            '    onOpenShared: (String) -> Unit,\n'
            '    onSwitch: (BrowserTab) -> Unit,\n'
            ') {\n',
        ),
        (
            '        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)\n',
            '        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)\n'
            '        is TabNotice.OpenedInTab -> stringResource(if (notice.tab.isPrivate) R.string.notice_opened_private_tab else R.string.notice_opened_tab)\n'
            '        TabNotice.OpenTabLimit -> stringResource(R.string.notice_open_tab_limit, TabManager.MAX_TABS)\n',
        ),
        (
            '    Surface(\n'
            '        color = MaterialTheme.colorScheme.surfaceVariant,\n'
            '        modifier = Modifier\n'
            '            .fillMaxWidth()\n'
            '            .padding(8.dp)\n'
            '            .testTag("notice"),\n',
            '    if (notice is TabNotice.OpenedInTab) {\n'
            '        // Informational only: it goes away by itself; the new tab stays in the tab list.\n'
            '        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }\n'
            '    }\n'
            '    Surface(\n'
            '        color = MaterialTheme.colorScheme.surfaceVariant,\n'
            '        modifier = Modifier\n'
            '            .fillMaxWidth()\n'
            '            .padding(8.dp)\n'
            '            .testTag("notice"),\n',
        ),
        (
            '                TextButton(onClick = onDismiss) { Text(stringResource(R.string.notice_dismiss)) }\n',
            '                if (notice is TabNotice.OpenedInTab) {\n'
            '                    TextButton(onClick = { onSwitch(notice.tab) }, modifier = Modifier.testTag("notice_switch")) {\n'
            '                        Text(stringResource(R.string.notice_switch))\n'
            '                    }\n'
            '                }\n'
            '                TextButton(onClick = onDismiss) { Text(stringResource(R.string.notice_dismiss)) }\n',
        ),
    ]),
    ('app/src/main/res/values/strings.xml', [
        (
            'Close a tab and try again.</string>\n',
            'Close a tab and try again.</string>\n'
            '    <string name="notice_opened_tab">Opened in a new tab. It loads when you switch to it.</string>\n'
            '    <string name="notice_opened_private_tab">Opened in a new private tab. It loads when you switch to it.</string>\n'
            '    <string name="notice_open_tab_limit">No more tabs can be opened (limit: %1$d). Close a tab and try again.</string>\n'
            '    <string name="notice_switch">Switch</string>\n',
        ),
    ]),
])
