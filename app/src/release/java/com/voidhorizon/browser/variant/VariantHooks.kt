package com.voidhorizon.browser.variant

import android.content.Context
import com.voidhorizon.browser.engine.BrowserEngine

/** Release: no build-type hooks, no test probe. The canary build type has its own VariantHooks (src/canary). */
internal object VariantHooks {
    @Suppress("UNUSED_PARAMETER")
    fun onEngine(context: Context, engine: BrowserEngine) = Unit
}
