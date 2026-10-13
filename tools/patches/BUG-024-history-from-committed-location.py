"""BUG-024: record history from the tab's committed top-level location, not Gecko's onVisited.

On the phone, GeckoView committed some top-level navigations (onLocationChange: the
YouTube watch page; example.com reached from YouTube) without ever calling
HistoryDelegate.onVisited, so they were missing from History. The committed location
is what the address bar shows; failed loads (halted in onLoadError), downloads,
redirect hops and subframes never commit one, so the same exclusions hold.

patch_support requires each replacement to be new text, so removals span a
neighbouring line (or update an adjacent comment).
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
HISTORY = "app/src/main/java/com/voidhorizon/browser/profile/History.kt"
RULES_TEST = "app/src/test/java/com/voidhorizon/browser/profile/HistoryRulesTest.kt"

VISITS_CLASS = (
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
)

RECORDABLE = (
    "    /**\n"
    "     * Records only what the engine reports as a committed top-level visit:\n"
    "     * no subframes, no redirect hops that only led elsewhere, no error pages.\n"
    "     */\n"
    "    fun recordable(flags: Int): Boolean =\n"
    "        flags and HistoryDelegate.VISIT_TOP_LEVEL != 0 &&\n"
    "            flags and (HistoryDelegate.VISIT_REDIRECT_SOURCE or HistoryDelegate.VISIT_REDIRECT_SOURCE_PERMANENT or\n"
    "                HistoryDelegate.VISIT_UNRECOVERABLE_ERROR) == 0\n"
    "\n"
)

RECORDABLE_TEST = (
    "    @Test\n"
    "    fun onlyCommittedTopLevelVisitsAreRecordable() {\n"
    "        val top = HistoryDelegate.VISIT_TOP_LEVEL\n"
    "        assertTrue(HistoryRules.recordable(top))\n"
    "        assertTrue(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_TEMPORARY))\n"
    "        assertTrue(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_PERMANENT))\n"
    "        assertFalse(HistoryRules.recordable(0)) // subframe\n"
    "        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_SOURCE))\n"
    "        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_REDIRECT_SOURCE_PERMANENT))\n"
    "        assertFalse(HistoryRules.recordable(top or HistoryDelegate.VISIT_UNRECOVERABLE_ERROR))\n"
    "    }\n"
    "\n"
)

apply([
    (TAB, [
        ("import com.voidhorizon.browser.media.MediaPlayback\n"
         "import com.voidhorizon.browser.profile.HistoryRules\n"
         "import com.voidhorizon.browser.profile.HistoryStore\n",
         "import com.voidhorizon.browser.media.MediaPlayback\n"
         "import com.voidhorizon.browser.profile.HistoryStore\n"),
        ("        s.mediaSessionDelegate = media.delegate\n"
         "        s.historyDelegate = Visits()\n"
         "        return s\n",
         "        s.mediaSessionDelegate = media.delegate\n"
         "        return s\n"),
        ("    private var committedUrl: String = \"\"\n",
         "    private var committedUrl: String = \"\"\n"
         "\n"
         "    /** The last address this tab recorded in history: a page committing twice counts once (BUG-024). */\n"
         "    private var lastHistoryUrl: String? = null\n"),
        ("                committedUrl = this@BrowserTab.url\n"
         "                onChanged()\n",
         "                committedUrl = this@BrowserTab.url\n"
         "                // BUG-024: the committed top-level address is the visit (Gecko's onVisited was missing for\n"
         "                // some navigations). Failed loads, downloads, redirect hops and subframes never commit here.\n"
         "                // No HistoryDelegate/getVisited, so pages cannot probe history through :visited.\n"
         "                if (!session.settings.usePrivateMode && committedUrl.isNotEmpty() && committedUrl != lastHistoryUrl &&\n"
         "                    history?.recordVisit(committedUrl) == true\n"
         "                ) {\n"
         "                    lastHistoryUrl = committedUrl\n"
         "                }\n"
         "                onChanged()\n"),
        (VISITS_CLASS + "    private inner class Progress : GeckoSession.ProgressDelegate {\n",
         "    /** Load start/stop and progress: the toolbar's progress bar and loading state. */\n"
         "    private inner class Progress : GeckoSession.ProgressDelegate {\n"),
    ]),
    (HISTORY, [
        ("import org.json.JSONObject\n"
         "import org.mozilla.geckoview.GeckoSession.HistoryDelegate\n"
         "import java.io.File\n",
         "import org.json.JSONObject\n"
         "import java.io.File\n"),
        (RECORDABLE +
         "    /** The same ordinary-web-address rule as bookmarks (no .onion/.i2p, no app schemes, bounded). */\n",
         "    /** History uses the bookmark address rule (no .onion/.i2p, no app schemes, bounded). */\n"),
        (" * Only committed top-level visits that the engine reports for normal sessions are\n"
         " * recorded (see [HistoryRules.recordable]); failed loads, downloads and subframes\n"
         " * never are. Versioned JSON;",
         " * Only committed top-level addresses of normal tabs are recorded (BrowserTab's\n"
         " * onLocationChange, BUG-024); failed loads, downloads, redirect hops and subframes\n"
         " * never commit one. Versioned JSON;"),
    ]),
    (RULES_TEST, [
        ("import org.junit.Test\n"
         "import org.mozilla.geckoview.GeckoSession.HistoryDelegate\n"
         "\n"
         "class HistoryRulesTest {\n",
         "import org.junit.Test\n"
         "\n"
         "class HistoryRulesTest {\n"),
        (RECORDABLE_TEST +
         "    @Test\n"
         "    fun onlyOrdinaryWebAddresses() {\n",
         "    @Test\n"
         "    fun onlyOrdinaryWebAddressesAreRecorded() {\n"),
    ]),
])
