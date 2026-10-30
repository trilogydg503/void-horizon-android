"""Slice 5: local address-bar suggestions (bookmarks + normal-tab history, on by default,
never in private tabs, nothing sent while typing) and Bing as a search choice (owner
decisions 2026-10-30)."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/SearchProvider.kt", [
        ('''/** Search only on deliberate submission; never fetch suggestions or remote configuration. */
enum class SearchProvider {
    DUCKDUCKGO,
    NONE;

    fun search(text: String): AddressResult = when (this) {
        DUCKDUCKGO -> AddressResult.Navigate(
            "https://duckduckgo.com/?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        NONE -> AddressResult.NoSearchProvider
    }
}''', '''/** Search only on deliberate submission; never fetch suggestions or remote configuration. */
enum class SearchProvider {
    DUCKDUCKGO,
    /** Owner decision 2026-10-30: an opt-in choice; bing.com sees the query only after Go. */
    BING,
    NONE;

    fun search(text: String): AddressResult = when (this) {
        DUCKDUCKGO -> AddressResult.Navigate(
            "https://duckduckgo.com/?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        BING -> AddressResult.Navigate(
            "https://www.bing.com/search?q=${URLEncoder.encode(text, "UTF-8")}",
        )
        NONE -> AddressResult.NoSearchProvider
    }
}'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/SearchSettings.kt", [
        ('''    fun select(provider: SearchProvider) {
        this.provider = provider
        preferences.edit().putString("provider", provider.name).apply()
    }
}''', '''    fun select(provider: SearchProvider) {
        this.provider = provider
        preferences.edit().putString("provider", provider.name).apply()
    }

    /** Local bookmark/history suggestions under the address bar; on by default (owner decision 2026-10-30). */
    var suggestions: Boolean by mutableStateOf(preferences.getBoolean("localSuggestions", true))
        private set

    fun enableSuggestions(enabled: Boolean) {
        suggestions = enabled
        preferences.edit().putBoolean("localSuggestions", enabled).apply()
    }
}'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/SearchOptions.kt", [
        ('''import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.foundation.layout.Column
''', '''import androidx.compose.material3.AlertDialog
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
import androidx.compose.ui.Alignment
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.unit.dp
'''),
        ('''    val provider = stringResource(
        if (settings.provider == SearchProvider.DUCKDUCKGO) R.string.search_duckduckgo else R.string.search_disabled,
    )
''', '''    val provider = stringResource(settings.provider.label())
'''),
        ('''                            Text(stringResource(
                                if (choice == SearchProvider.DUCKDUCKGO) R.string.search_duckduckgo else R.string.search_disabled,
                            ))
                        }
                    }
                }
            },''', '''                            Text(stringResource(choice.label()))
                        }
                    }
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.fillMaxWidth().padding(top = 8.dp)
                            .toggleable(settings.suggestions, role = Role.Switch,
                                onValueChange = settings::enableSuggestions)
                            .testTag("search_suggestions"),
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(stringResource(R.string.search_suggestions_title))
                            Text(stringResource(R.string.search_suggestions_desc), style = MaterialTheme.typography.bodySmall)
                        }
                        Switch(settings.suggestions, onCheckedChange = null)
                    }
                }
            },'''),
        ('''            confirmButton = {
                TextButton(onClick = { open = false }) { Text(stringResource(R.string.notice_dismiss)) }
            },
        )
    }
}''', '''            confirmButton = {
                TextButton(onClick = { open = false }) { Text(stringResource(R.string.notice_dismiss)) }
            },
        )
    }
}

private fun SearchProvider.label(): Int = when (this) {
    SearchProvider.DUCKDUCKGO -> R.string.search_duckduckgo
    SearchProvider.BING -> R.string.search_bing
    SearchProvider.NONE -> R.string.search_disabled
}'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="search_duckduckgo" translatable="false">DuckDuckGo</string>
''', '''    <string name="search_duckduckgo" translatable="false">DuckDuckGo</string>
    <string name="search_bing" translatable="false">Bing</string>
'''),
        ('''    <string name="search_disclosure">Search terms are sent to DuckDuckGo over HTTPS only when you press Go. Suggestions are off. Changing this setting does not reload the page.</string>''',
         '''    <string name="search_disclosure">Search terms are sent to the search engine you choose, over HTTPS, only when you press Go. Nothing you type is sent before that. DuckDuckGo is the default; Bing is run by Microsoft. Changing this setting does not reload the page.</string>
    <string name="search_suggestions_title">Suggest from bookmarks and history</string>
    <string name="search_suggestions_desc">Matches addresses from your bookmarks and the last 90 days of normal-tab history, on this phone only. Nothing you type is sent. Never in private tabs.</string>
    <string name="suggestion_open">Open %1$s</string>
    <string name="suggestion_bookmark">Bookmark</string>'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''                        Toolbar(tab, tabs)
''', '''                        Toolbar(tab, tabs, bookmarks, history)
'''),
        ('''@Composable
private fun Toolbar(tab: BrowserTab, tabs: TabManager) {''', '''@Composable
private fun Toolbar(tab: BrowserTab, tabs: TabManager, bookmarks: BookmarkStore, history: HistoryStore) {'''),
        ('''        TabsButton(tabs.tabs.size) {
            keyboard?.hide()
            focus.clearFocus(force = true)
            tabsPanel = true
        }
    }
}''', '''        TabsButton(tabs.tabs.size) {
            keyboard?.hide()
            focus.clearFocus(force = true)
            tabsPanel = true
        }
    }
    // Slice 5: local only, never in private tabs, and only once the user changed the address.
    if (editing && !tab.isPrivate && tab.searchSettings.suggestions && text.text != tab.url) {
        AddressSuggestionRows(text.text, bookmarks, history) { url ->
            tab.submit(url)
            editing = false
            keyboard?.hide()
            focus.clearFocus(force = true)
        }
    }
}'''),
    ]),
])
