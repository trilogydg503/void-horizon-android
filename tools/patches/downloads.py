"""Phase 1: basic downloads.

New files (written directly): download/DownloadNames.kt, download/DownloadController.kt,
ui/DownloadsUi.kt, tests. Wiring here:
  - BrowserTab: ContentDelegate.onExternalResponse hands Gecko's own response
    (cookies, auth and Shield filtering already applied) to the controller; a
    tab without a controller just closes the stream.
  - TabManager/VoidHorizonApp/MainActivity/BrowserScreen: one app-owned
    DownloadController; confirmation prompt + status card.
  - Strings.
  - Fixture server: /download/report.txt, tool.apk, evil (hostile name),
    slow.bin (6 MB streamed slowly for cancel tests).
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
TABS = "app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt"
APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"
ACTIVITY = "app/src/main/java/com/voidhorizon/browser/MainActivity.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
STRINGS = "app/src/main/res/values/strings.xml"
FIXTURE = "tools/fixtures/shield_fixture_server.py"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("import org.mozilla.geckoview.WebRequestError\n",
             "import org.mozilla.geckoview.WebRequestError\nimport org.mozilla.geckoview.WebResponse\n"),
            ("""    fromPage: Boolean = false,
) {""",
             """    fromPage: Boolean = false,
    /** Receives files the engine cannot display (downloads); null closes them unread. */
    private val onDownload: ((WebResponse) -> Unit)? = null,
) {"""),
            ("""        override fun onFullScreen(session: GeckoSession, fullScreen: Boolean) {""",
             """        override fun onExternalResponse(session: GeckoSession, response: WebResponse) {
            val handler = onDownload
            if (session === this@BrowserTab.session && open && handler != null) {
                handler(response)
            } else {
                try {
                    response.body?.close()
                } catch (_: java.io.IOException) {
                }
            }
        }

        override fun onFullScreen(session: GeckoSession, fullScreen: Boolean) {"""),
        ]),
        (TABS, [
            ("import com.voidhorizon.browser.engine.BrowserEngine\n",
             "import com.voidhorizon.browser.download.DownloadController\nimport com.voidhorizon.browser.engine.BrowserEngine\n"),
            ("""    private val media: MediaPlayback,
) {""",
             """    private val media: MediaPlayback,
    private val downloads: DownloadController? = null,
) {"""),
            ("BrowserTab(engine, searchSettings, media, openFromPage = ::openFromPage, opener = opener, fromPage = fromPage)",
             "BrowserTab(\n"
             "            engine, searchSettings, media, openFromPage = ::openFromPage, opener = opener, fromPage = fromPage,\n"
             "            onDownload = downloads?.let { controller -> controller::offer },\n"
             "        )"),
        ]),
        (APP, [
            ("import com.voidhorizon.browser.browser.TabManager\n",
             "import com.voidhorizon.browser.browser.TabManager\nimport com.voidhorizon.browser.download.DownloadController\n"),
            ("    private var bookmarks: BookmarkStore? = null\n",
             "    private var bookmarks: BookmarkStore? = null\n    private var downloads: DownloadController? = null\n"),
            ("TabManager(engine(), SearchSettings(this), media()).also { tabs = it }",
             "TabManager(engine(), SearchSettings(this), media(), downloads()).also { tabs = it }"),
            ("""    @MainThread
    fun bookmarks(): BookmarkStore""",
             """    @MainThread
    fun downloads(): DownloadController = downloads ?: DownloadController(this).also { downloads = it }

    @MainThread
    fun bookmarks(): BookmarkStore"""),
        ]),
        (ACTIVITY, [
            ("bookmarks = app.bookmarks(), versionName = versionName)",
             "bookmarks = app.bookmarks(), downloads = app.downloads(), versionName = versionName)"),
        ]),
        (SCREEN, [
            ("import com.voidhorizon.browser.browser.TabManager\n",
             "import com.voidhorizon.browser.browser.TabManager\nimport com.voidhorizon.browser.download.DownloadController\n"),
            ("fun BrowserScreen(engine: BrowserEngine, tabs: TabManager, bookmarks: BookmarkStore, versionName: String) {",
             "fun BrowserScreen(\n"
             "    engine: BrowserEngine,\n"
             "    tabs: TabManager,\n"
             "    bookmarks: BookmarkStore,\n"
             "    downloads: DownloadController,\n"
             "    versionName: String,\n"
             ") {"),
            ("    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)\n",
             "    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)\n    DownloadPrompt(downloads)\n"),
            ("                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload) }\n",
             "                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload) }\n"
             "                DownloadStatus(downloads)\n"),
        ]),
        (STRINGS, [
            ("    <string name=\"bookmarks_open\">Bookmarks</string>\n",
             "    <string name=\"bookmarks_open\">Bookmarks</string>\n"
             "    <string name=\"download_title\">Download this file?</string>\n"
             "    <string name=\"download_details\">Size: %1$s · From: %2$s</string>\n"
             "    <string name=\"download_size_unknown\">unknown</string>\n"
             "    <string name=\"download_risky\">This is an app or program file. VOID HORIZON will never open it; install or run it only if you trust where it came from.</string>\n"
             "    <string name=\"download_where\">Saved to your phone\\'s Download folder. VOID HORIZON never opens downloaded files by itself.</string>\n"
             "    <string name=\"download_accept\">Download</string>\n"
             "    <string name=\"download_decline\">Cancel</string>\n"
             "    <string name=\"download_running\">Downloading %1$s · %2$s</string>\n"
             "    <string name=\"download_done\">Saved to Download: %1$s</string>\n"
             "    <string name=\"download_failed\">Download failed: %1$s. Nothing was kept.</string>\n"
             "    <string name=\"download_cancelled\">Download cancelled: %1$s. Nothing was kept.</string>\n"
             "    <string name=\"download_cancel\">Cancel download</string>\n"),
        ]),
        (FIXTURE, [
            ("""            if p == "/newtab.html":""",
             """            if p == "/download/report.txt":
                body = (f"VOID HORIZON download fixture run={run}\\n" * 8000).encode()
                return self.send(200, "text/plain; charset=utf-8", body,
                                 {"Content-Disposition": 'attachment; filename="report.txt"'})
            if p == "/download/tool.apk":
                return self.send(200, "application/vnd.android.package-archive", b"PK\\x03\\x04 fixture, not an app\\n",
                                 {"Content-Disposition": 'attachment; filename="tool.apk"'})
            if p == "/download/evil":
                return self.send(200, "application/octet-stream", b"hostile name fixture\\n",
                                 {"Content-Disposition": 'attachment; filename="../../etc/passwd.txt"'})
            if p == "/download/slow.bin":
                return self.send_slow(6 * 1024 * 1024, 'attachment; filename="slow.bin"')
            if p == "/newtab.html":"""),
            ("""    def do_HEAD(self):""",
             """    def send_slow(self, size, disposition):
        \"\"\"Streams zeros slowly (~16 s) so a download can be cancelled midway.\"\"\"
        self.record(200)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", disposition)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        chunk = bytes(64 * 1024)
        sent = 0
        try:
            while sent < size and self.command != "HEAD":
                self.wfile.write(chunk[: min(len(chunk), size - sent)])
                sent += len(chunk)
                time.sleep(0.15)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the browser cancelled

    def do_HEAD(self):"""),
        ]),
    ])
