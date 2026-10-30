"""Slice 7c: trusted native list controls, saved together with the protection level."""
from patch_support import apply

apply([
    ('app/src/main/java/com/voidhorizon/browser/shield/FilterUpdates.kt', [
        ('    val modeFallback: Boolean = false,', '    val modeFallback: Boolean = false,\n    val selection: ListSelection = ListSelection(),'),
        ('modeFallback = json.optString("modeFallback") == "strict-unavailable")',
         'modeFallback = json.optString("modeFallback") == "strict-unavailable",\n                selection = if (json.has("selection")) ListSelection.decode(json.optJSONObject("selection")) ?: return null else ListSelection())'),
        ('private val saveStrict: (Boolean) -> Unit = {},', 'private val saveConfiguration: (Boolean, ListSelection) -> Unit = { _, _ -> },'),
        ('''    fun setStrict(strict: Boolean): Boolean {
        val current = lists ?: return false
        if (busy || (strict && !current.strictAvailable)) return false''', '''    fun setStrict(strict: Boolean): Boolean {
        val selection = lists?.selection ?: return false
        return changeLists(strict, selection)
    }

    fun setSelection(selection: ListSelection): Boolean = changeLists(lists?.strict == true && selection.fanboy, selection)

    private fun changeLists(strict: Boolean, selection: ListSelection): Boolean {
        val current = lists ?: return false
        if (busy || !selection.valid || (strict && !selection.fanboy) || (strict && !current.strictAvailable)) return false'''),
        ('.put("mode", if (strict) FilterLists.STRICT else FilterLists.BALANCED)',
         '.put("mode", if (strict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", selection.json())'),
        ('                if (ok) saveStrict(strict)',
         '                if (ok) lists?.let { saveConfiguration(it.strict, it.selection) }'),
        ('val (expected, strict) = pendingLevel ?: return', 'val (expected, _) = pendingLevel ?: return'),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt', [
        (').put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED))',
         ').put("mode", if (savedStrict) FilterLists.STRICT else FilterLists.BALANCED).put("selection", savedSelection.json()))'),
        ('    fun saveStrict(strict: Boolean) = preferences.edit().putBoolean(KEY_STRICT, strict).apply()', '''    fun saveStrict(strict: Boolean) = preferences.edit().putBoolean(KEY_STRICT, strict).apply()

    val savedSelection: ListSelection get() = ListSelection.decode(runCatching {
        JSONObject(preferences.getString("listSelection", "")!!)
    }.getOrNull()) ?: ListSelection()

    fun saveConfiguration(strict: Boolean, selection: ListSelection) {
        require(selection.valid && (!strict || selection.fanboy))
        preferences.edit().putBoolean(KEY_STRICT, strict).putString("listSelection", selection.json().toString()).apply()
    }'''),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt', [
        ('saveStrict = protection::saveStrict', 'saveConfiguration = protection::saveConfiguration'),
    ]),
    ('app/src/main/java/com/voidhorizon/browser/ui/FilterListUpdates.kt', [
        ('    if (!lists.strictAvailable) return', '    // Keep the level visible when Fanboy is off, with Strict disabled.'),
        ('enabled = enabled && !privateTab && !updates.busy, role = Role.RadioButton,',
         'enabled = enabled && !privateTab && !updates.busy && (!strict || lists.strictAvailable), role = Role.RadioButton,'),
        ('        Text(stringResource(R.string.shield_level_note), style = MaterialTheme.typography.bodySmall)', '''        Text(stringResource(R.string.shield_level_note), style = MaterialTheme.typography.bodySmall)
        ListChoices(updates, enabled && !privateTab && !updates.busy)
        if (!lists.selection.fanboy) Text(stringResource(R.string.shield_lists_strict_off), style = MaterialTheme.typography.bodySmall)'''),
    ]),
    ('app/src/main/res/values/strings.xml', [
        ('</resources>', '''    <string name="shield_lists_choices">Enabled filter lists</string>
    <string name="shield_lists_minimum">Keep at least one ads/tracker list enabled. Disabled lists are not used or downloaded. Changes apply to future requests without reloading pages.</string>
    <string name="shield_lists_strict_off">Enable Fanboy’s Annoyance List to make Strict available.</string>
    <string name="shield_lists_fanboy_note">Used and downloaded only in Strict.</string>
    <string name="shield_lists_ubo_fixed">uBlock YouTube subset — always included, updated with the app.</string>
</resources>'''),
    ]),
])
