package com.voidhorizon.browser.shield

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test
import org.mozilla.geckoview.WebExtension.DisabledFlags
import org.mozilla.geckoview.WebExtensionController.EnableSource

/** BUG-073: which engine-set disabled flags on the built-in Shield are cleared. */
class ShieldRecoveryTest {
    @Test
    fun enabledShieldNeedsNothing() {
        assertEquals(emptyList<Int>(), ShieldRecovery.enableSources(true, 0))
        assertEquals(emptyList<Int>(), ShieldRecovery.enableSources(true, DisabledFlags.BLOCKLIST))
    }

    @Test
    fun userAndAppFlagsAreCleared() {
        // The state GeckoView 159 left in the owner-shaped 158 profile: flags = 2 (USER).
        assertEquals(listOf(EnableSource.USER), ShieldRecovery.enableSources(false, DisabledFlags.USER))
        assertEquals(listOf(EnableSource.APP), ShieldRecovery.enableSources(false, DisabledFlags.APP))
        assertEquals(
            listOf(EnableSource.USER, EnableSource.APP),
            ShieldRecovery.enableSources(false, DisabledFlags.USER or DisabledFlags.APP),
        )
    }

    @Test
    fun blocklistSignatureVersionAndUnknownFlagsAreNeverOverridden() {
        for (flag in listOf(DisabledFlags.BLOCKLIST, DisabledFlags.SIGNATURE, DisabledFlags.APP_VERSION, DisabledFlags.SOFT_BLOCKLIST)) {
            assertNull("flag $flag", ShieldRecovery.enableSources(false, flag))
            assertNull("USER + $flag", ShieldRecovery.enableSources(false, DisabledFlags.USER or flag))
        }
        assertNull(ShieldRecovery.enableSources(false, 0))
        assertNull(ShieldRecovery.enableSources(false, 1 shl 20))
    }
}
