package com.voidhorizon.browser.shield

import org.mozilla.geckoview.WebExtension.DisabledFlags
import org.mozilla.geckoview.WebExtensionController.EnableSource

/**
 * BUG-073: after the engine update from GeckoView 158 to 159, Gecko left the built-in Horizon
 * Shield extension user-disabled (DisabledFlags.USER) in the existing profile, so its
 * background never started and navigation stayed gated. The app offers no way to disable
 * Shield in the engine, so USER and APP flags on this built-in can only come from the engine
 * and are cleared. Blocklist, signature, version or unknown flags are never overridden; Shield
 * then fails visibly instead.
 */
object ShieldRecovery {
    private const val RECOVERABLE = DisabledFlags.USER or DisabledFlags.APP

    /** Enable sources to apply: empty when already enabled, null when it must stay disabled. */
    fun enableSources(enabled: Boolean, disabledFlags: Int): List<Int>? {
        if (enabled) return emptyList()
        if (disabledFlags == 0 || disabledFlags and RECOVERABLE.inv() != 0) return null
        return buildList {
            if (disabledFlags and DisabledFlags.USER != 0) add(EnableSource.USER)
            if (disabledFlags and DisabledFlags.APP != 0) add(EnableSource.APP)
        }
    }
}
