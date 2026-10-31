package com.voidhorizon.browser.engine

import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.mozilla.geckoview.ContentBlocking

/**
 * Third-party cookies (owner decision 2026-10-30): Gecko's cookie isolation by default, so
 * embedded content gets a separate cookie jar for each top-level site; "Block all" refuses
 * third-party cookies and storage. One choice for normal and private tabs. Local preference,
 * excluded from backup with the rest of the browser state.
 */
class CookiePolicy(context: Context) {
    private val preferences = context.getSharedPreferences("cookie-settings", Context.MODE_PRIVATE)
    private var settings: ContentBlocking.Settings? = null

    var blockThirdParty: Boolean by mutableStateOf(preferences.getBoolean(KEY, false))
        private set

    /** For a new runtime: the stored choice is in place before the first navigation. */
    fun applyTo(builder: ContentBlocking.Settings.Builder): ContentBlocking.Settings.Builder =
        behavior(blockThirdParty).let { builder.cookieBehavior(it).cookieBehaviorPrivateMode(it) }

    fun attach(settings: ContentBlocking.Settings) {
        this.settings = settings
    }

    /** Applies to pages loaded afterwards; an open page keeps its cookie rules until it is reloaded. */
    fun block(enabled: Boolean) {
        blockThirdParty = enabled
        preferences.edit().putBoolean(KEY, enabled).apply()
        settings?.let { current ->
            val value = behavior(enabled)
            current.setCookieBehavior(value)
            current.setCookieBehaviorPrivateMode(value)
        }
    }

    companion object {
        private const val KEY = "blockThirdParty"

        /** Set explicitly even when off, so a changed GeckoView default cannot silently weaken it. */
        fun behavior(block: Boolean): Int =
            if (block) ContentBlocking.CookieBehavior.ACCEPT_FIRST_PARTY
            else ContentBlocking.CookieBehavior.ACCEPT_FIRST_PARTY_AND_ISOLATE_OTHERS
    }
}
