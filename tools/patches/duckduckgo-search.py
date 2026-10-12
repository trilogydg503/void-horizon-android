r"""Enable owner-selected DuckDuckGo, local preferences, and BUG-006 privacy guard.

Run: python tools\patches\duckduckgo-search.py
Preflight all anchors/after-states before writing; repeat is a verified no-op.
"""
from patch_support import apply

PKG = "app/src/main/java/com/voidhorizon/browser/"
PATCHES = [
    (PKG + "browser/AddressInput.kt", [
        ("import java.net.URI\n", "import java.net.URI\nimport java.net.URLDecoder\n"),
        ("    /** Looks like a search, but no search provider is configured yet. Nothing is sent. */\n",
         "    /** Search was disabled by the user. Nothing is sent. */\n"),
        ("    data object Empty : AddressResult\n",
         "    data object Empty : AddressResult\n\n    /** Malformed explicit URL: never disclose it to a search provider. */\n    data object InvalidAddress : AddressResult\n"),
        ("    fun resolve(raw: String): AddressResult {\n        val text = raw.trim()\n        if (text.isEmpty()) return AddressResult.Empty\n",
         "    fun resolve(raw: String, provider: SearchProvider = SearchProvider.DUCKDUCKGO): AddressResult {\n        val text = raw.trim()\n        if (text.isEmpty()) return AddressResult.Empty\n        // BUG-006: detect even malformed/encoded separate-network input before any search fallback.\n        separateNetworkInText(text)?.let { return it }\n"),
        ("            val uri = parse(text) ?: return AddressResult.NoSearchProvider\n            val host = uri.host?.lowercase() ?: return AddressResult.NoSearchProvider\n",
         "            val uri = parse(text) ?: return AddressResult.InvalidAddress\n            val host = uri.host?.lowercase() ?: return AddressResult.InvalidAddress\n"),
        ("        if (text.any { it.isWhitespace() }) return separateNetworkInText(text) ?: AddressResult.NoSearchProvider\n\n        val candidate = parse(\"https://$text\") ?: return AddressResult.NoSearchProvider\n        val host = candidate.host?.lowercase() ?: return AddressResult.NoSearchProvider\n        separateNetwork(host)?.let { return it }\n        if (!looksLikeHost(host)) return AddressResult.NoSearchProvider\n",
         "        if (text.any { it.isWhitespace() }) return provider.search(text)\n\n        val candidate = parse(\"https://$text\") ?: return provider.search(text)\n        val host = candidate.host?.lowercase() ?: return provider.search(text)\n        separateNetwork(host)?.let { return it }\n        if (!looksLikeHost(host)) return provider.search(text)\n"),
        ("        val lower = text.lowercase()\n",
         "        // Escape malformed percent signs so one invalid escape cannot hide a valid encoded marker.\n        val escaped = text.replace(Regex(\"%(?![0-9a-fA-F]{2})\"), \"%25\")\n        val decoded = URLDecoder.decode(escaped, \"UTF-8\")\n        val lower = decoded.lowercase().replace('。', '.').replace('．', '.').replace('｡', '.')\n"),
        ('Regex("[a-z0-9-]+\\\\.onion\\\\b")', 'Regex("\\\\.onion\\\\b")'),
        ('Regex("[a-z0-9-]+\\\\.i2p\\\\b")', 'Regex("\\\\.i2p\\\\b")'),
    ]),
    (PKG + "browser/BrowserTab.kt", [
        ("    data object NoSearchProvider : TabNotice\n",
         "    data object NoSearchProvider : TabNotice\n    data object InvalidAddress : TabNotice\n"),
        ("class BrowserTab(private val engine: BrowserEngine) {",
         "class BrowserTab(private val engine: BrowserEngine, val searchSettings: SearchSettings) {"),
        ("when (val r = AddressInput.resolve(text))", "when (val r = AddressInput.resolve(text, searchSettings.provider))"),
        ("            AddressResult.Empty -> Unit\n",
         "            AddressResult.Empty -> Unit\n            AddressResult.InvalidAddress -> notice = TabNotice.InvalidAddress\n"),
    ]),
    (PKG + "VoidHorizonApp.kt", [
        ("import com.voidhorizon.browser.browser.BrowserTab\n", "import com.voidhorizon.browser.browser.BrowserTab\nimport com.voidhorizon.browser.browser.SearchSettings\n"),
        ("BrowserTab(engine()).also", "BrowserTab(engine(), SearchSettings(this)).also"),
    ]),
    (PKG + "ui/BrowserScreen.kt", [
        ("            ShieldStrip(engine)\n", "            ShieldStrip(engine)\n            SearchOptions(tab.searchSettings)\n"),
        ("        TabNotice.NoSearchProvider -> stringResource(R.string.notice_no_search)\n",
         "        TabNotice.NoSearchProvider -> stringResource(R.string.notice_no_search)\n        TabNotice.InvalidAddress -> stringResource(R.string.notice_invalid_address)\n"),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ("Type an address to start.", "Enter a web address or search with DuckDuckGo."),
        ("<string name=\"address_hint\">Enter a web address</string>", "<string name=\"address_hint\">Search or enter an address</string>"),
        ("Search isn\\'t set up yet, so nothing was sent.", "Search is disabled, so nothing was sent."),
        ("    <string name=\"version_label\">Version %1$s</string>\n",
         "    <string name=\"version_label\">Version %1$s</string>\n"
         "    <string name=\"notice_invalid_address\">This web address is invalid. Check it and try again; nothing was sent to search.</string>\n"
         "    <string name=\"search_title\">Search engine</string>\n"
         "    <string name=\"search_duckduckgo\" translatable=\"false\">DuckDuckGo</string>\n"
         "    <string name=\"search_disabled\">Disabled</string>\n"
         "    <string name=\"search_current\">Search: %1$s</string>\n"
         "    <string name=\"search_disclosure\">Search terms are sent to DuckDuckGo over HTTPS only when you press Go. Suggestions are off. Changing this setting does not reload the page.</string>\n"),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/AddressInputTest.kt", [
        ("fun searchLikeTextIsNotSentAnywhere() {\n        assertEquals(AddressResult.NoSearchProvider, nav(\"how to make tea\"))\n        assertEquals(AddressResult.NoSearchProvider, nav(\"tea\"))",
         "fun disabledSearchSendsNothing() {\n        assertEquals(AddressResult.NoSearchProvider, AddressInput.resolve(\"how to make tea\", SearchProvider.NONE))\n        assertEquals(AddressResult.NoSearchProvider, AddressInput.resolve(\"tea\", SearchProvider.NONE))"),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/AddressBarTest.kt", [
        ("    /** Search-like text is never sent anywhere while no search provider exists. */",
         "    /** Disabled search remains local and displays an explicit notice. */"),
        ("    fun searchTextShowsNoticeAndSendsNothing() {\n        val bar = compose.onNodeWithTag(\"address_bar\")\n        bar.performClick()\n        bar.performTextReplacement(\"how to make tea\")\n        bar.performImeAction()\n        compose.waitForIdle()\n        assertEquals(TabNotice.NoSearchProvider, app.tab().notice)\n        compose.onNodeWithTag(\"notice\").assertIsDisplayed()\n    }",
         "    fun disabledSearchShowsNoticeAndSendsNothing() {\n        val settings = app.tab().searchSettings\n        val saved = settings.provider\n        try {\n            compose.runOnIdle { settings.select(com.voidhorizon.browser.browser.SearchProvider.NONE) }\n            val before = app.tab().url\n            val bar = compose.onNodeWithTag(\"address_bar\")\n            bar.performClick()\n            bar.performTextReplacement(\"how to make tea\")\n            bar.performImeAction()\n            compose.waitForIdle()\n            assertEquals(TabNotice.NoSearchProvider, app.tab().notice)\n            assertEquals(before, app.tab().url)\n            compose.onNodeWithTag(\"notice\").assertIsDisplayed()\n        } finally {\n            compose.runOnIdle { settings.select(saved) }\n        }\n    }"),
    ]),
]

if __name__ == "__main__":
    apply(PATCHES)
