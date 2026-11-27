"""Inline address completion, as in Brave (owner request 2026-11-26): typing `yo` fills in
`youtube.com` with the added part highlighted. Local bookmarks and history only, never in
private tabs, its own switch in Search options (on by default, like Brave). Pure rules live in
the new browser/InlineAutocomplete.kt."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
''', '''import com.voidhorizon.browser.browser.AddressField
import com.voidhorizon.browser.browser.AddressResult
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.InlineAutocomplete
import com.voidhorizon.browser.browser.InlineCompletion
'''),
        ('''    var keepSelectAll by remember { mutableStateOf(false) }
    val focus = LocalFocusManager.current''', '''    var keepSelectAll by remember { mutableStateOf(false) }
    // The inline completion on show, if any; Go on exactly its text opens its address.
    var inline by remember { mutableStateOf<InlineCompletion?>(null) }
    val focus = LocalFocusManager.current'''),
        ('''            onValueChange = { value ->
                text = if (keepSelectAll && value.text == text.text) {
                    value.copy(selection = TextRange(0, value.text.length))
                } else {
                    value
                }
                keepSelectAll = false
            },''', '''            onValueChange = { value ->
                if (keepSelectAll && value.text == text.text) {
                    text = value.copy(selection = TextRange(0, value.text.length))
                } else {
                    // Local only and never in private tabs, like the rows (InlineAutocomplete).
                    val complete = !tab.isPrivate && tab.searchSettings.inlineCompletion
                    val (field, shown) = InlineAutocomplete.edit(text.toField(), inline, value.toField()) { typed ->
                        if (complete) {
                            InlineAutocomplete.completion(typed, bookmarks.bookmarks, history.entries, System.currentTimeMillis())
                        } else {
                            null
                        }
                    }
                    text = if (field == value.toField()) value else field.toValue()
                    inline = shown
                }
                keepSelectAll = false
            },'''),
        ('''            keyboardActions = KeyboardActions(onGo = {
                tab.submit(text.text)
                editing = false''', '''            keyboardActions = KeyboardActions(onGo = {
                tab.submit(inline?.takeIf { it.text == text.text }?.url ?: text.text)
                inline = null
                editing = false'''),
        ('''                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))
                        editing = true
                        keepSelectAll = true
                    } else if (!state.isFocused) {
                        editing = false
                        keepSelectAll = false
                    }''', '''                        text = TextFieldValue(tab.url, selection = TextRange(0, tab.url.length))
                        editing = true
                        keepSelectAll = true
                        inline = null
                    } else if (!state.isFocused) {
                        editing = false
                        keepSelectAll = false
                        inline = null
                    }'''),
        ('''    // Slice 5: local only, never in private tabs, and only once the user changed the address.
    if (editing && !tab.isPrivate && tab.searchSettings.suggestions && text.text != tab.url) {
        AddressSuggestionRows(text.text, bookmarks, history) { url ->''', '''    // Slice 5: local only, never in private tabs, and only once the user changed the address.
    // The rows follow what was typed, not an inline completion's highlighted tail.
    val typed = inline?.takeIf { it.text == text.text }?.let { text.text.take(it.typedLength) } ?: text.text
    if (editing && !tab.isPrivate && tab.searchSettings.suggestions && text.text != tab.url) {
        AddressSuggestionRows(typed, bookmarks, history) { url ->'''),
        ('''/** ☆/★ saves or removes the current page; Bookmarks opens the manager. */''', '''private fun TextFieldValue.toField() =
    AddressField(text, selection.start, selection.end, composition?.min ?: -1, composition?.max ?: -1)

private fun AddressField.toValue() =
    TextFieldValue(text, TextRange(start, end), if (composeStart >= 0) TextRange(composeStart, composeEnd) else null)

/** ☆/★ saves or removes the current page; Bookmarks opens the manager. */'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/SearchSettings.kt", [
        ('''    fun enableSuggestions(enabled: Boolean) {
        suggestions = enabled
        preferences.edit().putBoolean("localSuggestions", enabled).apply()
    }
}''', '''    fun enableSuggestions(enabled: Boolean) {
        suggestions = enabled
        preferences.edit().putBoolean("localSuggestions", enabled).apply()
    }

    /** Inline address completion from bookmarks/history; on by default, as in Brave (owner request 2026-11-26). */
    var inlineCompletion: Boolean by mutableStateOf(preferences.getBoolean("inlineAutocomplete", true))
        private set

    fun enableInlineCompletion(enabled: Boolean) {
        inlineCompletion = enabled
        preferences.edit().putBoolean("inlineAutocomplete", enabled).apply()
    }
}'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/SearchOptions.kt", [
        ('''                        Switch(settings.suggestions, onCheckedChange = null)
                    }
''', '''                        Switch(settings.suggestions, onCheckedChange = null)
                    }
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp)
                            .toggleable(settings.inlineCompletion, role = Role.Switch,
                                onValueChange = settings::enableInlineCompletion)
                            .testTag("search_inline"),
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(stringResource(R.string.search_inline_title))
                            Text(stringResource(R.string.search_inline_desc), style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(settings.inlineCompletion, onCheckedChange = null)
                    }
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="suggestion_open">Open %1$s</string>''', '''    <string name="search_inline_title">Complete addresses as you type</string>
    <string name="search_inline_desc">Fills in the rest of a matching address from your bookmarks and history, highlighted. Go opens it; type over it or delete it to ignore it. On this phone only. Nothing you type is sent. Never in private tabs.</string>
    <string name="suggestion_open">Open %1$s</string>'''),
    ]),
])
