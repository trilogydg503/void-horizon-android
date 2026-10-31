package com.voidhorizon.browser.download

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue

/** Local preference only, excluded from backup with the rest of the browser state. */
class DownloadSettings(context: Context) {
    private val preferences = context.getSharedPreferences("download-settings", Context.MODE_PRIVATE)

    /** Slice 10b: ask where to save each file; off by default (desktop parity). */
    var askWhere: Boolean by mutableStateOf(preferences.getBoolean("askWhere", false))
        private set

    fun enableAskWhere(enabled: Boolean) {
        askWhere = enabled
        preferences.edit().putBoolean("askWhere", enabled).apply()
    }
}
