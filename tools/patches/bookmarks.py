"""Phase 2 (owner-requested now): bookmarks and a bookmark manager.

New files (written directly): profile/Bookmarks.kt (BookmarkStore, rules),
ui/BookmarksPanel.kt. Wiring here:
  - VoidHorizonApp owns the BookmarkStore (files/profile, excluded from backup).
  - BrowserScreen: ☆/★ toggle for the current page and a Bookmarks button,
    beside the search setting (the toolbar row is full).
  - Strings.
"""
from patch_support import apply

APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"
ACTIVITY = "app/src/main/java/com/voidhorizon/browser/MainActivity.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
STRINGS = "app/src/main/res/values/strings.xml"

if __name__ == "__main__":
    apply([
        (APP, [
            ("import com.voidhorizon.browser.media.MediaPlayback\n",
             "import com.voidhorizon.browser.media.MediaPlayback\nimport com.voidhorizon.browser.profile.BookmarkStore\nimport java.io.File\n"),
            ("    private var media: MediaPlayback? = null\n",
             "    private var media: MediaPlayback? = null\n    private var bookmarks: BookmarkStore? = null\n"),
            ("""    /** For the media service: never creates the bridge, so a stray service start plays nothing. */""",
             """    @MainThread
    fun bookmarks(): BookmarkStore = bookmarks ?: BookmarkStore(File(filesDir, "profile")).also { bookmarks = it }

    /** For the media service: never creates the bridge, so a stray service start plays nothing. */"""),
        ]),
        (ACTIVITY, [
            ("BrowserScreen(engine = engine, tabs = tabs, versionName = versionName)",
             "BrowserScreen(engine = engine, tabs = tabs, bookmarks = app.bookmarks(), versionName = versionName)"),
        ]),
        (SCREEN, [
            ("import com.voidhorizon.browser.engine.ShieldStatus\n",
             "import com.voidhorizon.browser.engine.ShieldStatus\n"
             "import com.voidhorizon.browser.profile.BookmarkRules\n"
             "import com.voidhorizon.browser.profile.BookmarkStore\n"),
            ("fun BrowserScreen(engine: BrowserEngine, tabs: TabManager, versionName: String) {",
             "fun BrowserScreen(engine: BrowserEngine, tabs: TabManager, bookmarks: BookmarkStore, versionName: String) {"),
            ("                SearchOptions(tab.searchSettings)\n",
             """                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(modifier = Modifier.weight(1f)) { SearchOptions(tab.searchSettings) }
                    BookmarkButtons(tab, tabs, bookmarks)
                }
"""),
            ("""@Composable
private fun TabsButton(count: Int, onClick: () -> Unit) {""",
             """/** ☆/★ saves or removes the current page; Bookmarks opens the manager. */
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
        enabled = tab.started && BookmarkRules.acceptableUrl(tab.url),
        modifier = Modifier
            .size(48.dp)
            .semantics { contentDescription = label }
            .testTag("bookmark_toggle"),
    ) { Text(if (saved != null) "★" else "☆", style = MaterialTheme.typography.titleLarge) }
    TextButton(onClick = { panel = true }, modifier = Modifier.testTag("bookmarks_open")) {
        Text(stringResource(R.string.bookmarks_open))
    }
}

@Composable
private fun TabsButton(count: Int, onClick: () -> Unit) {"""),
        ]),
        (STRINGS, [
            ("    <string name=\"cd_tabs\">Open tabs: %1$d</string>\n",
             "    <string name=\"cd_tabs\">Open tabs: %1$d</string>\n"
             "    <string name=\"bookmarks_open\">Bookmarks</string>\n"
             "    <string name=\"bookmarks_title\">Bookmarks (%1$d)</string>\n"
             "    <string name=\"bookmark_add\">Bookmark this page</string>\n"
             "    <string name=\"bookmark_remove\">Remove this page from bookmarks</string>\n"
             "    <string name=\"bookmarks_empty\">No bookmarks yet. Tap ☆ to save the page you are on.</string>\n"
             "    <string name=\"bookmarks_filter\">Filter bookmarks</string>\n"
             "    <string name=\"bookmark_open_new\">Open in new tab: %1$s</string>\n"
             "    <string name=\"bookmark_rename\">Rename: %1$s</string>\n"
             "    <string name=\"bookmark_delete\">Delete bookmark: %1$s</string>\n"
             "    <string name=\"bookmark_rename_title\">Rename bookmark</string>\n"
             "    <string name=\"bookmark_save\">Save</string>\n"
             "    <string name=\"bookmark_cancel\">Cancel</string>\n"
             "    <string name=\"bookmarks_problem_unreadable\">The bookmarks file could not be read. It was kept unchanged in the app\\'s storage, and new bookmarks start fresh.</string>\n"
             "    <string name=\"bookmarks_problem_newer\">These bookmarks were saved by a newer version of VOID HORIZON, so they are shown read-only.</string>\n"
             "    <string name=\"bookmarks_problem_write\">The last bookmark change could not be saved.</string>\n"),
        ]),
    ])
