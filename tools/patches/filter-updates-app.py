"""In-app filter list updates, app side (owner approval 2026-10-14).

ShieldController.send() for trusted control commands; BrowserEngine owns a
FilterUpdater (shield/FilterUpdates.kt), passes READY's filter state to it and
reflects UPDATE results in the Shield status; MainActivity.onStart offers the
automatic check; ShieldPanel shows FilterListUpdates (ui/FilterListUpdates.kt);
strings for the panel, results and network disclosure.
"""
from patch_support import apply

READY_OLD = """                "READY" -> {
                    val lists = json.optJSONArray("lists")
                    val labels = if (lists == null) emptyList() else (0 until lists.length()).map {
                        val list = lists.getJSONObject(it)
                        "${list.optString("title")} · ${list.optString("version")}"
                    }
                    shield = ShieldStatus.Active(json.optString("ruleset", "unknown"), json.optInt("ruleCount", 0), labels)
                    Log.i(TAG, "Shield active ruleset=${json.optString("ruleset")} rules=${json.optInt("ruleCount")}")
                    notifyReady()
                }
"""

READY_NEW = """                "READY" -> {
                    shield = ShieldStatus.Active(json.optString("ruleset", "unknown"), json.optInt("ruleCount", 0), labels(json))
                    Log.i(TAG, "Shield active ruleset=${json.optString("ruleset")} rules=${json.optInt("ruleCount")}")
                    notifyReady()
                    updates.onReady(json.optJSONObject("filters"))
                }
                "UPDATE_RESULT", "UPDATE_TEST_RESULT" -> {
                    updates.onEvent(json)
                    // The strip and panel show the lists actually in use after any swap.
                    val active = shield as? ShieldStatus.Active
                    if (active != null && json.optInt("ruleCount", 0) > 0) {
                        shield = active.copy(ruleCount = json.optInt("ruleCount"), lists = labels(json))
                    }
                    if (json.optString("event") == "UPDATE_RESULT") {
                        Log.i(TAG, "List update outcome=${json.optString("outcome")} reason=${json.optString("reason")}")
                    }
                }
"""

STRINGS_OLD = '    <string name="shield_lists">Bundled lists · no in-app updates yet</string>\n'
STRINGS_NEW = """    <string name="shield_lists">Filter lists</string>
    <string name="shield_lists_bundled">Bundled with this app build.</string>
    <string name="shield_lists_updated">Updated %1$s from easylist.to.</string>
    <string name="shield_lists_updated_fixture">Updated %1$s from the local test server (debug build).</string>
    <string name="shield_lists_fallback_previous">A saved list update was damaged, so the previous update is in use.</string>
    <string name="shield_lists_fallback_bundled">A saved list update was damaged, so the lists bundled with the app are in use.</string>
    <string name="shield_lists_result_updated">Last check %1$s: newer lists installed.</string>
    <string name="shield_lists_result_current">Last check %1$s: lists are up to date.</string>
    <string name="shield_lists_result_failed">Last check %1$s failed: %2$s. The current lists stay active.</string>
    <string name="shield_lists_check">Check for updates</string>
    <string name="shield_lists_checking">Checking for updates…</string>
    <string name="shield_lists_automatic">Automatic updates</string>
    <string name="shield_lists_disclosure">Checks EasyList and EasyPrivacy at easylist.to over HTTPS when they are older than their update period (4 days), and only while VOID HORIZON is open. No cookies or browsing data are sent; easylist.to and its CDN (Cloudflare) see your IP address. A failed, invalid or older download never replaces working lists.</string>
    <string name="shield_reason_network">could not connect</string>
    <string name="shield_reason_timeout">it took too long</string>
    <string name="shield_reason_too_large">the list was too large</string>
    <string name="shield_reason_invalid">the download was not a valid filter list</string>
    <string name="shield_reason_older">the server offered an older list</string>
    <string name="shield_reason_http">the server answered HTTP %1$s</string>
    <string name="shield_reason_checks">the new lists failed safety checks</string>
    <string name="shield_reason_save">the update could not be saved</string>
    <string name="shield_reason_busy">another check is running</string>
    <string name="shield_reason_unavailable">Shield was not ready</string>
    <string name="shield_reason_internal">an internal error occurred</string>
"""

apply([
    ("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
        ("    fun setMode(page: PageProtection, off: Boolean) {\n",
         "    /** Sends a trusted control command to Shield's background; false when not connected. */\n"
         "    fun send(command: JSONObject): Boolean {\n"
         "        val channel = port ?: return false\n"
         "        channel.postMessage(command)\n"
         "        return true\n"
         "    }\n\n"
         "    fun setMode(page: PageProtection, off: Boolean) {\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ("import com.voidhorizon.browser.shield.ShieldController\n",
         "import com.voidhorizon.browser.shield.FilterUpdater\n"
         "import com.voidhorizon.browser.shield.ShieldController\n"),
        ("    val protection = ShieldController(context)\n",
         "    val protection = ShieldController(context)\n\n"
         "    /** In-app EasyList/EasyPrivacy updates: Shield panel, automatic while the app is open. */\n"
         "    val updates = FilterUpdater(context, protection::send)\n"),
        (READY_OLD, READY_NEW),
        ("            // Background messages never invoke page or native code.\n"
         "        }\n",
         "            // Background messages never invoke page or native code.\n"
         "        }\n\n"
         "        private fun labels(json: JSONObject): List<String> {\n"
         "            val lists = json.optJSONArray(\"lists\") ?: return emptyList()\n"
         "            return (0 until minOf(lists.length(), 8)).mapNotNull { lists.optJSONObject(it) }\n"
         "                .map { \"${it.optString(\"title\").take(100)} · ${it.optString(\"version\").take(80)}\" }\n"
         "        }\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [
        ("class MainActivity : ComponentActivity() {\n"
         "    override fun onStop() {\n",
         "class MainActivity : ComponentActivity() {\n"
         "    override fun onStart() {\n"
         "        super.onStart()\n"
         "        // Filter lists may be due for their periodic check (only while the app is open).\n"
         "        (application as VoidHorizonApp).engine().updates.maybeAutoCheck()\n"
         "    }\n\n"
         "    override fun onStop() {\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/ShieldPanel.kt", [
        ("            active?.lists?.forEach { Text(it) }\n",
         "            active?.lists?.forEach { Text(it, modifier = Modifier.testTag(\"shield_list_version\")) }\n"
         "            FilterListUpdates(engine.updates, enabled = active != null && controller.connected)\n"),
    ]),
    ("app/src/main/res/values/strings.xml", [
        (STRINGS_OLD, STRINGS_NEW),
    ]),
])
