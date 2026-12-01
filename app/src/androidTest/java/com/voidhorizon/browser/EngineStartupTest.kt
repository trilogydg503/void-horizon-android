package com.voidhorizon.browser

import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.EnginePrefsAsset
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class EngineStartupTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    @Test
    fun shieldAttachesWithRealListsPlusDebugFixtureRules() {
        val app = compose.activity.application as VoidHorizonApp
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield !is ShieldStatus.Starting }
        val status = app.engine().shield
        assertTrue("Shield did not become active: $status", status is ShieldStatus.Active)
        assertEquals("EasyList + EasyPrivacy + uBlock filters + uBlock YouTube + debug fixture rules", (status as ShieldStatus.Active).ruleset)
        assertTrue("too few rules: ${status.ruleCount}", status.ruleCount > 100_000)
    }

    @Test
    fun enginePolicyPrefsAreLoadedAndWritten() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val prefs = EnginePrefsAsset.load(context).associate { it.name to it.value }
        assertEquals(false, prefs["browser.safebrowsing.provider.google5.enabled"])
        assertEquals(true, prefs["extensions.remoteSettings.disabled"])
        assertEquals(true, prefs["dom.security.https_only_mode"])

        compose.activity.application as VoidHorizonApp
        val yaml = File(context.filesDir, "gecko/engine-config.yaml").readText()
        assertTrue(yaml.contains("  browser.safebrowsing.provider.google5.enabled: false\n"))
        assertTrue(yaml.contains("  extensions.remoteSettings.disabled: true\n"))
    }
}
