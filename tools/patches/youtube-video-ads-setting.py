"""YouTube Y2: "Remove YouTube video ads" becomes its own Shield setting, on by default.

Desktop BUG-128 (2026-10-31) found that YouTube can refuse signed-in playback when player-data
pruning runs. On Android that pruning is uBO's YouTube scriptlets, which ran whenever Shield was
on, with "Off for this site" as the only way out. Owner decision 2026-10-31: a separate switch,
on by default on Android (signed-in playback was owner-confirmed here). Off unregisters the
MAIN-world scriptlets only; network and cosmetic rules are unchanged. Saved after Shield applied
it, sent in INIT before READY, live change without reload, private tabs follow it read-only.
"""
from patch_support import apply

apply([
    ("tools/shield/src/background.js", [
        ('import { checkImageFetch } from "./fetch-check.js";\n',
         'import { checkImageFetch } from "./fetch-check.js";\n'
         'import { DEFAULT_YOUTUBE_ADS, scriptletHostsFor, youtubeAdsSetting } from "./youtube-ads.js";\n'),
        ("const inspection = new Inspection();\n",
         "const inspection = new Inspection();\n"
         '// YouTube Y2: "Remove YouTube video ads" (INIT, then YOUTUBE_ADS from the panel). Off: no scriptlets.\n'
         "let removeYouTubeAds = DEFAULT_YOUTUBE_ADS;\n"),
        ("          startSelection = listSelection(command.selection);\n",
         "          startSelection = listSelection(command.selection);\n"
         "          removeYouTubeAds = youtubeAdsSetting(command.youtubeAds);\n"),
        ("      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {\n"
         "        runCheck(command);\n"
         "      }\n",
         "      } else if (command?.command === 'CHECK' && Number.isInteger(command.request)) {\n"
         "        runCheck(command);\n"
         "      } else if (command?.command === 'YOUTUBE_ADS' && Number.isInteger(command.request)) {\n"
         "        runYouTubeAds(command);\n"
         "      }\n"),
        ("  modeFallback: current.modeFallback || null });\n",
         "  modeFallback: current.modeFallback || null, youtubeAds: removeYouTubeAds });\n"),
        ("// Normal browsing excludes the user's Off sites; private sessions keep protection.\n",
         "// Normal browsing excludes the user's Off sites; private sessions keep protection.\n"
         '// "Remove YouTube video ads" off registers none (YouTube Y2).\n'),
        ("    const plans = hosts.map((host) => ({ host, code: scriptletCode(blocker, host) })).filter((p) => p.code);\n",
         "    const plans = scriptletHostsFor(hosts, removeYouTubeAds)\n"
         "      .map((host) => ({ host, code: scriptletCode(blocker, host) })).filter((p) => p.code);\n"),
        ("// \"Use previous lists\" from the Shield panel; shares the updater's one-at-a-time guard.\n",
         "// YouTube Y2: \"Remove YouTube video ads\" from the Shield panel. Registrations change before the\n"
         "// result, so a Reload sees them; open pages keep what already ran (no reload, media continues).\n"
         "// Shares the updater's one-at-a-time guard; a failed registration keeps the previous state.\n"
         "async function runYouTubeAds(command) {\n"
         "  const done = (extra) => filtersReport(\"YOUTUBE_ADS_RESULT\", command.request, extra);\n"
         "  if (typeof command.enabled !== \"boolean\") return done({ outcome: \"failed\", reason: \"invalid\" });\n"
         "  if (!updater) return done({ outcome: \"failed\", reason: \"starting\" });\n"
         "  if (updater.busy) return done({ outcome: \"failed\", reason: \"busy\" });\n"
         "  const previous = removeYouTubeAds;\n"
         "  if (command.enabled === previous) return done({ outcome: \"applied\" });\n"
         "  updater.busy = true;\n"
         "  try {\n"
         "    removeYouTubeAds = command.enabled;\n"
         "    const scriptlets = await refreshScriptlets(current.blocker, current.info.scriptletHosts || []);\n"
         "    if (scriptlets.error) {\n"
         "      removeYouTubeAds = previous;\n"
         "      return done({ outcome: \"failed\", reason: \"scriptlets\" });\n"
         "    }\n"
         "    scriptletError = null;\n"
         "    return done({ outcome: \"applied\", scriptletHosts: scriptlets.hosts });\n"
         "  } catch {\n"
         "    removeYouTubeAds = previous;\n"
         "    return done({ outcome: \"failed\", reason: \"internal\" });\n"
         "  } finally {\n"
         "    updater.busy = false;\n"
         "  }\n"
         "}\n"
         "\n"
         "// \"Use previous lists\" from the Shield panel; shares the updater's one-at-a-time guard.\n"),
    ]),
    ("tools/shield/package.json", [
        ("bundled-integrity.test.mjs list-selection.test.mjs\"",
         "bundled-integrity.test.mjs list-selection.test.mjs youtube-ads.test.mjs\""),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
        ('        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", savedSelection.json()))\n',
         '        ).put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", savedSelection.json())\n'
         '            .put("youtubeAds", savedYouTubeAds))\n'),
        ("    fun setMode(page: PageProtection, off: Boolean) {\n",
         "    /** YouTube Y2: \"Remove YouTube video ads\"; on unless the user turned it off. Sent in INIT. */\n"
         "    val savedYouTubeAds: Boolean get() = preferences.getBoolean(KEY_YOUTUBE_ADS, true)\n"
         "\n"
         "    fun saveYouTubeAds(on: Boolean) = preferences.edit().putBoolean(KEY_YOUTUBE_ADS, on).apply()\n"
         "\n"
         "    fun setMode(page: PageProtection, off: Boolean) {\n"),
        ('        private const val KEY_STRICT = "strict"\n',
         '        private const val KEY_STRICT = "strict"\n'
         '        private const val KEY_YOUTUBE_ADS = "youtubeAds"\n'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/shield/FilterUpdates.kt", [
        ("    val selection: ListSelection = ListSelection(),\n) {\n",
         "    val selection: ListSelection = ListSelection(),\n"
         "    /** YouTube Y2: Shield registers the YouTube video-ad page scripts (on unless turned off). */\n"
         "    val youtubeAds: Boolean = true,\n"
         ") {\n"),
        ('                selection = if (json.has("selection")) ListSelection.decode(json.optJSONObject("selection")) ?: return null else ListSelection())\n',
         '                selection = if (json.has("selection")) ListSelection.decode(json.optJSONObject("selection")) ?: return null else ListSelection(),\n'
         '                youtubeAds = when (val ads = json.opt("youtubeAds")) { null -> true; is Boolean -> ads; else -> return null })\n'),
        ("    private val saveConfiguration: (Boolean, ListSelection) -> Unit = { _, _ -> },\n",
         "    private val saveConfiguration: (Boolean, ListSelection) -> Unit = { _, _ -> },\n"
         "    /** Saves \"Remove YouTube video ads\" once Shield applied it (sent in INIT). */\n"
         "    private val saveYouTubeAds: (Boolean) -> Unit = {},\n"),
        ("    private var pendingLevel: Pair<Int, Boolean>? = null\n\n"
         "    /** One Shield list operation at a time: a check, Use previous lists or a level change. */\n"
         "    val busy: Boolean get() = checking || reverting || switchingLevel\n",
         "    private var pendingLevel: Pair<Int, Boolean>? = null\n"
         "    var switchingYouTubeAds: Boolean by mutableStateOf(false)\n"
         "        private set\n"
         "    var youtubeAdsResult: LevelResult? by mutableStateOf(null)\n"
         "        private set\n"
         "    private var pendingYouTubeAds: Int? = null\n\n"
         "    /** One Shield list operation at a time: a check, Use previous lists, a level or YouTube change. */\n"
         "    val busy: Boolean get() = checking || reverting || switchingLevel || switchingYouTubeAds\n"),
        ("    /** Debug test server only (Shield refuses this channel in release builds). */\n",
         "    /**\n"
         "     * YouTube Y2: the panel's \"Remove YouTube video ads\". Shield changes its page-script\n"
         "     * registrations without reloading pages; the choice is saved only after Shield applied it.\n"
         "     */\n"
         "    fun setYouTubeAds(on: Boolean): Boolean {\n"
         "        if (busy || lists == null) return false\n"
         "        val request = ++nextRequest\n"
         "        if (!send(JSONObject().put(\"command\", \"YOUTUBE_ADS\").put(\"request\", request).put(\"enabled\", on))) {\n"
         "            youtubeAdsResult = LevelResult(false, \"unavailable\", clock())\n"
         "            return false\n"
         "        }\n"
         "        switchingYouTubeAds = true\n"
         "        pendingYouTubeAds = request\n"
         "        main.postDelayed({\n"
         "            if (pendingYouTubeAds == request) {\n"
         "                pendingYouTubeAds = null\n"
         "                switchingYouTubeAds = false\n"
         "                youtubeAdsResult = LevelResult(false, \"no-answer\", clock())\n"
         "            }\n"
         "        }, YOUTUBE_ADS_TIMEOUT_MS)\n"
         "        return true\n"
         "    }\n"
         "\n"
         "    /** Debug test server only (Shield refuses this channel in release builds). */\n"),
        ("    /** Handles UPDATE_RESULT / REVERT_RESULT / UPDATE_TEST_RESULT from Shield's control port. */\n",
         "    /** Handles UPDATE_RESULT / REVERT_RESULT / UPDATE_TEST_RESULT / *_RESULT from Shield's control port. */\n"),
        ("            \"REVERT_RESULT\" -> {\n                if (pendingRevert != request) return\n",
         "            \"YOUTUBE_ADS_RESULT\" -> {\n"
         "                if (pendingYouTubeAds != request) return\n"
         "                pendingYouTubeAds = null\n"
         "                switchingYouTubeAds = false\n"
         "                FilterLists.decode(json.optJSONObject(\"filters\"))?.let { lists = it }\n"
         "                val ok = json.optString(\"outcome\") == \"applied\"\n"
         "                if (ok) lists?.let { saveYouTubeAds(it.youtubeAds) }\n"
         "                val reason = json.optString(\"reason\").takeIf { !ok && REASON.matches(it) }\n"
         "                youtubeAdsResult = LevelResult(ok, reason ?: if (ok) null else \"internal\", clock())\n"
         "            }\n"
         "            \"REVERT_RESULT\" -> {\n                if (pendingRevert != request) return\n"),
        ("        private const val ANSWER_TIMEOUT_MS = 5 * 60_000L\n",
         "        private const val ANSWER_TIMEOUT_MS = 5 * 60_000L\n"
         "        /** Registering page scripts takes well under a second; Shield answers busy at once. */\n"
         "        private const val YOUTUBE_ADS_TIMEOUT_MS = 30_000L\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ("    val updates = FilterUpdater(context, protection::send, saveConfiguration = protection::saveConfiguration)\n",
         "    val updates = FilterUpdater(context, protection::send, saveConfiguration = protection::saveConfiguration,\n"
         "        saveYouTubeAds = protection::saveYouTubeAds)\n"),
        ('                    Log.i(TAG, "Shield active ruleset=${json.optString("ruleset")} rules=${json.optInt("ruleCount")}")\n',
         '                    Log.i(TAG, "Shield active ruleset=${json.optString("ruleset")} rules=${json.optInt("ruleCount")} " +\n'
         '                        "youtubeAds=${json.optJSONObject("filters")?.optBoolean("youtubeAds", true)}")\n'),
        ('                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT", "SHIELD_MODE_RESULT" -> {\n',
         '                "UPDATE_RESULT", "UPDATE_TEST_RESULT", "REVERT_RESULT", "SHIELD_MODE_RESULT", "YOUTUBE_ADS_RESULT" -> {\n'),
        ('                            "mode=${json.optJSONObject("filters")?.optString("mode")}")\n'
         "                    }\n",
         '                            "mode=${json.optJSONObject("filters")?.optString("mode")}")\n'
         '                    } else if (json.optString("event") == "YOUTUBE_ADS_RESULT") {\n'
         '                        Log.i(TAG, "YouTube video ads outcome=${json.optString("outcome")} reason=${json.optString("reason")} " +\n'
         '                            "youtubeAds=${json.optJSONObject("filters")?.optBoolean("youtubeAds", true)}")\n'
         "                    }\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/ShieldPanel.kt", [
        ("            ShieldLevelChoice(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)\n",
         "            ShieldLevelChoice(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)\n"
         "            YouTubeVideoAds(engine.updates, enabled = active != null && controller.connected, privateTab = tab.isPrivate)\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/FilterListUpdates.kt", [
        ("@Composable\nprivate fun reasonText(reason: String?): String {\n",
         "/**\n"
         " * YouTube Y2: \"Remove YouTube video ads\" (on by default). Off stops uBO's YouTube page scripts\n"
         " * only; changing it never reloads a page or touches media. Read-only in private tabs.\n"
         " */\n"
         "@Composable\n"
         "fun YouTubeVideoAds(updates: FilterUpdater, enabled: Boolean, privateTab: Boolean) {\n"
         "    val lists = updates.lists ?: return\n"
         "    val allowed = enabled && !privateTab && !updates.busy\n"
         "    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {\n"
         "        Text(stringResource(R.string.youtube_ads_title), style = MaterialTheme.typography.titleSmall,\n"
         "            modifier = Modifier.semantics { heading() })\n"
         "        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()\n"
         "            .toggleable(lists.youtubeAds, enabled = allowed, role = Role.Switch,\n"
         "                onValueChange = { updates.setYouTubeAds(it) }).testTag(\"shield_youtube_ads\")) {\n"
         "            Column(Modifier.weight(1f)) {\n"
         "                Text(stringResource(R.string.youtube_ads_switch))\n"
         "                Text(stringResource(if (lists.youtubeAds) R.string.youtube_ads_state_on else R.string.youtube_ads_state_off),\n"
         "                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag(\"shield_youtube_ads_state\"))\n"
         "            }\n"
         "            Switch(lists.youtubeAds, onCheckedChange = null, enabled = allowed)\n"
         "        }\n"
         "        if (updates.switchingYouTubeAds) {\n"
         "            Text(stringResource(R.string.youtube_ads_switching), modifier = Modifier.testTag(\"shield_youtube_ads_switching\"))\n"
         "        }\n"
         "        updates.youtubeAdsResult?.takeIf { !it.ok }?.let {\n"
         "            Text(stringResource(R.string.youtube_ads_failed, reasonText(it.reason)), color = MaterialTheme.colorScheme.error,\n"
         "                modifier = Modifier.testTag(\"shield_youtube_ads_failed\"))\n"
         "        }\n"
         "        if (privateTab) Text(stringResource(R.string.youtube_ads_private), style = MaterialTheme.typography.bodySmall)\n"
         "        Text(stringResource(R.string.youtube_ads_note), style = MaterialTheme.typography.bodySmall)\n"
         "    }\n"
         "}\n"
         "\n"
         "@Composable\nprivate fun reasonText(reason: String?): String {\n"),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ("    <string name=\"shield_lists_ubo_fixed\">uBlock YouTube subset — always included, updated with the app.</string>\n",
         "    <string name=\"shield_lists_ubo_fixed\">uBlock YouTube subset — always included, updated with the app. Its YouTube page scripts follow Remove YouTube video ads.</string>\n"
         "    <string name=\"youtube_ads_title\">YouTube</string>\n"
         "    <string name=\"youtube_ads_switch\">Remove YouTube video ads</string>\n"
         "    <string name=\"youtube_ads_state_on\">On: Shield removes the video-ad entries from YouTube’s player data before the page reads it (uBlock Origin’s YouTube rules). If YouTube refuses to play while you are signed in, turn this off and reload.</string>\n"
         "    <string name=\"youtube_ads_state_off\">Off: YouTube video ads may play. EasyList, EasyPrivacy and the uBlock YouTube network rules still block the ad requests they cover.</string>\n"
         "    <string name=\"youtube_ads_switching\">Changing YouTube video-ad removal…</string>\n"
         "    <string name=\"youtube_ads_failed\">Could not change YouTube video-ad removal: %1$s. The current setting stays active.</string>\n"
         "    <string name=\"youtube_ads_private\">Change this setting from a normal tab.</string>\n"
         "    <string name=\"youtube_ads_note\">Applies to every tab, including private tabs, and is kept after a restart. It takes effect on YouTube pages loaded after the change; open pages are not reloaded and playback is not interrupted. Off for this site still turns all of Shield off for that site.</string>\n"),
    ]),
])
