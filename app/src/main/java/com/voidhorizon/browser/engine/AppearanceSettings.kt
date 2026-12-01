package com.voidhorizon.browser.engine

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.mozilla.geckoview.GeckoRuntimeSettings

/**
 * Appearance → Theme, as desktop 0.1.18 (Dark default, Light, Match Windows → System default here). It sets
 * the browser's own colours and the design websites are told you prefer (`prefers-color-scheme`).
 */
enum class AppTheme(val geckoScheme: Int) {
    DARK(GeckoRuntimeSettings.COLOR_SCHEME_DARK),
    LIGHT(GeckoRuntimeSettings.COLOR_SCHEME_LIGHT),
    /** Follows Android's dark theme, including scheduled or automatic switching. */
    SYSTEM(GeckoRuntimeSettings.COLOR_SCHEME_SYSTEM);

    fun isDark(systemDark: Boolean): Boolean = when (this) {
        DARK -> true
        LIGHT -> false
        SYSTEM -> systemDark
    }

    companion object {
        /** The VOID look the app always had, and the desktop default. */
        val DEFAULT = DARK

        fun read(value: Any?): AppTheme = entries.firstOrNull { it.name == value } ?: DEFAULT
    }
}

/**
 * One local preference for the whole runtime: normal and private tabs follow it. Changing it never reloads
 * or replaces a session; Gecko re-evaluates `prefers-color-scheme` in open pages.
 */
class AppearanceSettings(context: Context) {
    private val preferences = context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)
    private var runtime: GeckoRuntimeSettings? = null
    var theme by mutableStateOf(AppTheme.read(preferences.all[THEME]))
        private set

    fun applyTo(builder: GeckoRuntimeSettings.Builder): GeckoRuntimeSettings.Builder =
        builder.preferredColorScheme(theme.geckoScheme)

    fun attach(settings: GeckoRuntimeSettings) {
        runtime = settings
        // Device-checked on GeckoView 161: pages start on Android's own dark mode, and the engine re-reads
        // the builder's choice only when the setting changes. Announce a saved Dark/Light choice once (a
        // device-changed event that Gecko queues until its profile is ready; nothing reloads).
        if (theme != AppTheme.SYSTEM) {
            settings.setPreferredColorScheme(AppTheme.SYSTEM.geckoScheme)
            settings.setPreferredColorScheme(theme.geckoScheme)
        }
    }

    fun select(choice: AppTheme) {
        if (theme == choice) return
        runtime?.setPreferredColorScheme(choice.geckoScheme)
        theme = choice
        preferences.edit().putString(THEME, choice.name).apply()
    }

    companion object {
        const val PREFERENCES = "appearance-settings"
        const val THEME = "theme"

        /** The saved choice, for the window before Compose and the engine exist (no wrong-colour flash). */
        fun stored(context: Context): AppTheme =
            AppTheme.read(context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE).all[THEME])
    }
}
