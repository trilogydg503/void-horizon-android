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
}
