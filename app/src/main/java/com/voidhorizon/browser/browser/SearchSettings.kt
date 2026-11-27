package com.voidhorizon.browser.browser

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/** Local preference only, excluded from backup with the rest of the browser state. */
class SearchSettings(context: Context) {
    private val preferences = context.getSharedPreferences("search-settings", Context.MODE_PRIVATE)

    var provider: SearchProvider by mutableStateOf(
        preferences.getString("provider", null)?.let { stored ->
            SearchProvider.entries.firstOrNull { it.name == stored }
        } ?: SearchProvider.DUCKDUCKGO,
    )
        private set

    fun select(provider: SearchProvider) {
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

    /** Inline address completion from bookmarks/history; on by default, as in Brave (owner request 2026-11-26). */
    var inlineCompletion: Boolean by mutableStateOf(preferences.getBoolean("inlineAutocomplete", true))
        private set

    fun enableInlineCompletion(enabled: Boolean) {
        inlineCompletion = enabled
        preferences.edit().putBoolean("inlineAutocomplete", enabled).apply()
    }
}
