"""Bounded local history of committed normal-page visits (Phase 2).

New files (created directly): profile/History.kt, ui/HistoryPanel.kt,
tools/fixtures/history_fixtures.py, history tests and the fixture-history
cleanup listener. This script wires them into existing sources.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
TABS = "app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt"
APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"
ACTIVITY = "app/src/main/java/com/voidhorizon/browser/MainActivity.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
STRINGS = "app/src/main/res/values/strings.xml"
SERVER = "tools/fixtures/shield_fixture_server.py"
GRADLE = "app/build.gradle.kts"

apply([
    (TAB, [
        ("import com.voidhorizon.browser.media.MediaPlayback\n",
         "import com.voidhorizon.browser.media.MediaPlayback\n"
         "import com.voidhorizon.browser.profile.HistoryRules\n"
         "import com.voidhorizon.browser.profile.HistoryStore\n"),
        ("    private val onChanged: () -> Unit = {},\n) {\n",
         "    private val onChanged: () -> Unit = {},\n"
         "    /** Records this tab's committed top-level visits; null records nothing. Private sessions never record. */\n"
         "    private val history: HistoryStore? = null,\n) {\n"),
        ("        s.mediaSessionDelegate = media.delegate\n",
         "        s.mediaSessionDelegate = media.delegate\n"
         "        s.historyDelegate = Visits()\n"),
        ("                this@BrowserTab.title = title.orEmpty()\n"
         "                onChanged()\n",
         "                this@BrowserTab.title = title.orEmpty()\n"
         "                onChanged()\n"
         "                // Only names an entry the engine already reported as a visit; blank titles never erase one.\n"
         "                if (!session.settings.usePrivateMode) history?.updateTitle(committedUrl, title)\n"),
        ("    private inner class Progress : GeckoSession.ProgressDelegate {\n",
         "    /**\n"
         "     * History: Gecko reports each top-level visit with flags. Redirect hops that led elsewhere,\n"
         "     * error pages and subframes are not recorded; downloads never commit a visit.\n"
         "     * getVisited is not implemented, so pages cannot probe history through :visited.\n"
         "     */\n"
         "    private inner class Visits : GeckoSession.HistoryDelegate {\n"
         "        override fun onVisited(\n"
         "            session: GeckoSession,\n"
         "            url: String,\n"
         "            lastVisitedURL: String?,\n"
         "            flags: Int,\n"
         "        ): GeckoResult<Boolean>? {\n"
         "            val store = history ?: return null\n"
         "            val record = session === this@BrowserTab.session && open &&\n"
         "                !session.settings.usePrivateMode && HistoryRules.recordable(flags)\n"
         "            return GeckoResult.fromValue(record && store.recordVisit(url))\n"
         "        }\n"
         "    }\n"
         "\n"
         "    private inner class Progress : GeckoSession.ProgressDelegate {\n"),
    ]),
    (TABS, [
        ("import com.voidhorizon.browser.profile.SavedSession\n",
         "import com.voidhorizon.browser.profile.HistoryStore\n"
         "import com.voidhorizon.browser.profile.SavedSession\n"),
        ("    val sessionStore: SessionStore? = null,\n) {\n",
         "    val sessionStore: SessionStore? = null,\n"
         "    private val history: HistoryStore? = null,\n) {\n"),
        ("            onChanged = ::saveSession,\n        )\n",
         "            onChanged = ::saveSession,\n"
         "            history = history,\n        )\n"),
    ]),
    (APP, [
        ("import com.voidhorizon.browser.profile.BookmarkStore\n",
         "import com.voidhorizon.browser.profile.BookmarkStore\n"
         "import com.voidhorizon.browser.profile.HistoryStore\n"),
        ("    private var bookmarks: BookmarkStore? = null\n",
         "    private var bookmarks: BookmarkStore? = null\n"
         "    private var history: HistoryStore? = null\n"),
        ("SessionStore(File(filesDir, \"profile\"))).also { tabs = it }\n",
         "SessionStore(File(filesDir, \"profile\")), history()).also { tabs = it }\n"),
        ("    fun bookmarks(): BookmarkStore = bookmarks ?: BookmarkStore(File(filesDir, \"profile\")).also { bookmarks = it }\n",
         "    fun bookmarks(): BookmarkStore = bookmarks ?: BookmarkStore(File(filesDir, \"profile\")).also { bookmarks = it }\n"
         "\n"
         "    @MainThread\n"
         "    fun history(): HistoryStore = history ?: HistoryStore(File(filesDir, \"profile\")).also { history = it }\n"),
    ]),
    (ACTIVITY, [
        ("bookmarks = app.bookmarks(), downloads",
         "bookmarks = app.bookmarks(), history = app.history(), downloads"),
    ]),
    (SCREEN, [
        ("import com.voidhorizon.browser.profile.BookmarkStore\n",
         "import com.voidhorizon.browser.profile.BookmarkStore\n"
         "import com.voidhorizon.browser.profile.HistoryStore\n"),
        ("    bookmarks: BookmarkStore,\n    downloads: DownloadController,\n",
         "    bookmarks: BookmarkStore,\n    history: HistoryStore,\n    downloads: DownloadController,\n"),
        ("                    BookmarkButtons(tab, tabs, bookmarks)\n",
         "                    BookmarkButtons(tab, tabs, bookmarks)\n"
         "                    HistoryButton(tabs, history)\n"),
        ("@Composable\nprivate fun TabsButton(",
         "/** Opens the history panel. */\n"
         "@Composable\n"
         "private fun HistoryButton(tabs: TabManager, store: HistoryStore) {\n"
         "    var panel by remember { mutableStateOf(false) }\n"
         "    if (panel) HistoryPanel(store, tabs) { panel = false }\n"
         "    TextButton(onClick = { panel = true }, modifier = Modifier.testTag(\"history_open\")) {\n"
         "        Text(stringResource(R.string.history_open))\n"
         "    }\n"
         "}\n"
         "\n"
         "@Composable\nprivate fun TabsButton("),
    ]),
    (STRINGS, [
        ("    <string name=\"bookmarks_problem_write\">The last bookmark change could not be saved.</string>\n",
         "    <string name=\"bookmarks_problem_write\">The last bookmark change could not be saved.</string>\n"
         "    <string name=\"history_open\">History</string>\n"
         "    <string name=\"history_title\">History (%1$d)</string>\n"
         "    <string name=\"history_empty\">No history yet. Pages you open in normal tabs appear here. History stays on this phone.</string>\n"
         "    <string name=\"history_filter\">Search history</string>\n"
         "    <string name=\"history_today\">Today</string>\n"
         "    <string name=\"history_yesterday\">Yesterday</string>\n"
         "    <string name=\"history_open_new\">Open in new tab: %1$s</string>\n"
         "    <string name=\"history_delete\">Delete from history: %1$s</string>\n"
         "    <string name=\"history_clear\">Clear history</string>\n"
         "    <string name=\"history_clear_title\">Clear all history?</string>\n"
         "    <string name=\"history_clear_text\">Removes all %1$d entries from this phone. Bookmarks, open tabs, cookies and site data are kept.</string>\n"
         "    <string name=\"history_problem_unreadable\">The history file could not be read. It was kept unchanged in the app\\'s storage (Clear history removes it), and new history starts fresh.</string>\n"
         "    <string name=\"history_problem_recovery\">The history file could not be read or set aside, so history is off until it can be.</string>\n"
         "    <string name=\"history_problem_newer\">History was saved by a newer version of VOID HORIZON. It is left untouched and nothing is recorded.</string>\n"
         "    <string name=\"history_problem_write\">The last history change could not be saved.</string>\n"),
    ]),
    (SERVER, [
        ("from session_fixtures import restore_media_page\n",
         "from session_fixtures import restore_media_page\n"
         "from history_fixtures import history_response\n"),
        ("            if p == \"/newtab.html\":\n",
         "            if p.startswith(\"/history/\"):\n"
         "                status, ctype, body, extra = history_response(p, run, FIRST)\n"
         "                return self.send(status, ctype, body, extra)\n"
         "            if p == \"/newtab.html\":\n"),
    ]),
    (GRADLE, [
        ("        testInstrumentationRunner = \"androidx.test.runner.AndroidJUnitRunner\"\n",
         "        testInstrumentationRunner = \"androidx.test.runner.AndroidJUnitRunner\"\n"
         "        // Tests run in the owner's real profile: remove the history entries a run's fixture visits create.\n"
         "        testInstrumentationRunnerArguments[\"listener\"] = \"com.voidhorizon.browser.FixtureHistoryCleanup\"\n"),
    ]),
])
