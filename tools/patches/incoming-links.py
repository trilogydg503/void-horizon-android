"""Open http(s) links (VIEW) and shared text (SEND) from other apps; all incoming intents are hostile input."""
from patch_support import apply

apply([
    ("app/src/main/AndroidManifest.xml", [(
        '                <category android:name="android.intent.category.LAUNCHER" />\n'
        '            </intent-filter>\n',
        '                <category android:name="android.intent.category.LAUNCHER" />\n'
        '            </intent-filter>\n'
        '            <!--\n'
        '                Links and shared text from other apps, parsed as hostile input by\n'
        '                browser/IncomingLinks (http/https only, bounded, extras ignored). Links open\n'
        '                in a new normal tab; shared text waits until the user taps Open/Search.\n'
        '            -->\n'
        '            <intent-filter>\n'
        '                <action android:name="android.intent.action.VIEW" />\n'
        '                <category android:name="android.intent.category.DEFAULT" />\n'
        '                <category android:name="android.intent.category.BROWSABLE" />\n'
        '                <data android:scheme="http" />\n'
        '                <data android:scheme="https" />\n'
        '            </intent-filter>\n'
        '            <intent-filter>\n'
        '                <action android:name="android.intent.action.SEND" />\n'
        '                <category android:name="android.intent.category.DEFAULT" />\n'
        '                <data android:mimeType="text/plain" />\n'
        '            </intent-filter>\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [(
        'import android.os.Bundle\n',
        'import android.content.Intent\n'
        'import android.os.Bundle\n',
    ), (
        'import androidx.compose.ui.graphics.toArgb\n',
        'import androidx.compose.ui.graphics.toArgb\n'
        'import com.voidhorizon.browser.browser.IncomingLinks\n',
    ), (
        '        val tabs = app.tabs()\n'
        '        setContent {\n',
        '        val tabs = app.tabs()\n'
        '        // A recreated Activity (savedInstanceState) already handled its launch intent.\n'
        '        if (savedInstanceState == null) IncomingLinks.from(intent)?.let { tabs.openIncoming(it) }\n'
        '        setContent {\n',
    ), (
        '    override fun onStart() {\n',
        '    /** singleTask: links and shared text arrive here while the app is running. */\n'
        '    override fun onNewIntent(intent: Intent) {\n'
        '        super.onNewIntent(intent)\n'
        '        setIntent(intent)\n'
        '        IncomingLinks.from(intent)?.let { (application as VoidHorizonApp).tabs().openIncoming(it) }\n'
        '    }\n'
        '\n'
        '    override fun onStart() {\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [(
        '    fun select(tab: BrowserTab) {\n',
        '    /**\n'
        '     * A link or text from another app: always a new normal tab (never private, never replacing a\n'
        "     * page, so other tabs' playback continues). Links go through the address rules and wait for\n"
        '     * Shield like any first navigation; shared text waits for the user. At the tab limit the\n'
        '     * selected tab only shows a notice.\n'
        '     */\n'
        '    fun openIncoming(incoming: Incoming): BrowserTab? {\n'
        '        val tab = newTab(privateMode = false) ?: run { selected.notifyTabLimit(); return null }\n'
        '        when (incoming) {\n'
        '            is Incoming.Open -> tab.submit(incoming.url)\n'
        '            is Incoming.Shared -> tab.offerShared(incoming.text, incoming.isLink)\n'
        '        }\n'
        '        return tab\n'
        '    }\n'
        '\n'
        '    fun select(tab: BrowserTab) {\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [(
        '/** Something the tab must tell the user. Page-provided text is never shown here. */\n',
        '/**\n'
        ' * Something the tab must tell the user. Page-provided text is never shown here; shared text\n'
        ' * comes from another app and is shown as plain text only.\n'
        ' */\n',
    ), (
        '    data class LoadFailed(val kind: LoadFailure, val code: Int) : TabNotice\n'
        '}\n',
        '    data class LoadFailed(val kind: LoadFailure, val code: Int) : TabNotice\n'
        '\n'
        '    /** Text another app shared; nothing is sent until the user taps Open/Search. */\n'
        '    data class Shared(val text: String, val isLink: Boolean) : TabNotice\n'
        '\n'
        '    /** Another app asked to open a link while every tab slot is in use. */\n'
        '    data object TabLimit : TabNotice\n'
        '}\n',
    ), (
        '    fun dismissNotice() {\n'
        '        notice = null\n'
        '    }\n',
        '    fun dismissNotice() {\n'
        '        notice = null\n'
        '    }\n'
        '\n'
        '    /** Shared text from another app waits here; [submit] runs only when the user taps Open/Search. */\n'
        '    fun offerShared(text: String, isLink: Boolean) {\n'
        '        notice = TabNotice.Shared(text, isLink)\n'
        '    }\n'
        '\n'
        '    fun notifyTabLimit() {\n'
        '        notice = TabNotice.TabLimit\n'
        '    }\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [(
        '                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload) }\n',
        '                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit) }\n',
    ), (
        'private fun NoticeCard(notice: TabNotice, onDismiss: () -> Unit, onReload: () -> Unit) {\n',
        'private fun NoticeCard(notice: TabNotice, onDismiss: () -> Unit, onReload: () -> Unit, onOpenShared: (String) -> Unit) {\n',
    ), (
        '        TabNotice.InvalidAddress -> stringResource(R.string.notice_invalid_address)\n',
        '        TabNotice.InvalidAddress -> stringResource(R.string.notice_invalid_address)\n'
        '        is TabNotice.Shared -> stringResource(if (notice.isLink) R.string.notice_shared_link else R.string.notice_shared_text, notice.text)\n'
        '        TabNotice.TabLimit -> stringResource(R.string.notice_tab_limit, TabManager.MAX_TABS)\n',
    ), (
        '                if (notice is TabNotice.LoadFailed) {\n',
        '                if (notice is TabNotice.Shared) {\n'
        '                    TextButton(onClick = { onOpenShared(notice.text) }, modifier = Modifier.testTag("notice_open_shared")) {\n'
        '                        Text(stringResource(if (notice.isLink) R.string.notice_open else R.string.notice_search))\n'
        '                    }\n'
        '                }\n'
        '                if (notice is TabNotice.LoadFailed) {\n',
    )]),
    ("app/src/main/res/values/strings.xml", [(
        '    <string name="notice_invalid_address">',
        '    <string name="notice_shared_link">Link shared from another app:\\n%1$s\\n\\nNothing has been opened yet.</string>\n'
        '    <string name="notice_shared_text">Text shared from another app:\\n%1$s\\n\\nNothing has been sent. Search sends this text to your search provider.</string>\n'
        '    <string name="notice_open">Open</string>\n'
        '    <string name="notice_search">Search</string>\n'
        '    <string name="notice_tab_limit">Another app asked to open a link, but all %1$d tabs are in use. Close a tab and try again.</string>\n'
        '    <string name="notice_invalid_address">',
    )]),
])
