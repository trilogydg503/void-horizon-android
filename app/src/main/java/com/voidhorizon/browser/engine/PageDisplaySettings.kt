package com.voidhorizon.browser.engine

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.mozilla.geckoview.GeckoRuntimeSettings

/** One local browser preference, never keyed by a page URL or private browsing history. */
enum class PageTextSize(val percent: Int?) {
    SYSTEM(null), SMALL(75), NORMAL(100), LARGE(125), LARGER(150), EXTRA_LARGE(175), LARGEST(200);

    val factor: Float get() = (percent ?: 100) / 100f

    companion object {
        fun read(value: Any?): PageTextSize = entries.firstOrNull { it.name == value } ?: SYSTEM
    }
}

/** Native runtime controls. Changing a preference never reloads or replaces a session. */
class PageDisplaySettings(context: Context) {
    private val preferences = context.getSharedPreferences(PREFERENCES, Context.MODE_PRIVATE)
    private var runtime: GeckoRuntimeSettings? = null
    var textSize by mutableStateOf(PageTextSize.read(preferences.all[TEXT_SIZE]))
        private set
    var forceZoom by mutableStateOf(preferences.all[FORCE_ZOOM] as? Boolean ?: false)
        private set

    fun applyTo(builder: GeckoRuntimeSettings.Builder): GeckoRuntimeSettings.Builder = builder
        .automaticFontSizeAdjustment(false)
        .fontSizeFactor(textSize.factor)
        .automaticFontSizeAdjustment(textSize == PageTextSize.SYSTEM)
        .forceUserScalableEnabled(forceZoom)

    fun attach(settings: GeckoRuntimeSettings) { runtime = settings }

    fun select(size: PageTextSize) {
        if (textSize == size) return
        runtime?.let {
            // Gecko forbids changing the fixed factor while Android font following is enabled.
            it.setAutomaticFontSizeAdjustment(false)
            it.setFontSizeFactor(size.factor)
            it.setAutomaticFontSizeAdjustment(size == PageTextSize.SYSTEM)
        }
        textSize = size
        preferences.edit().putString(TEXT_SIZE, size.name).apply()
    }

    fun allowZoom(enabled: Boolean) {
        if (forceZoom == enabled) return
        runtime?.setForceUserScalableEnabled(enabled)
        forceZoom = enabled
        preferences.edit().putBoolean(FORCE_ZOOM, enabled).apply()
    }

    fun reset() { select(PageTextSize.SYSTEM); allowZoom(false) }

    companion object {
        const val PREFERENCES = "page-display-settings"
        const val TEXT_SIZE = "textSize"
        const val FORCE_ZOOM = "forceZoom"
    }
}
