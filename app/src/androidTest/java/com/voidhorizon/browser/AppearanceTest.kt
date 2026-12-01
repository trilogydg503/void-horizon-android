package com.voidhorizon.browser

import android.content.res.Configuration
import android.graphics.drawable.ColorDrawable
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.test.assertIsSelected
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.engine.AppTheme
import com.voidhorizon.browser.engine.AppearanceSettings
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.ui.theme.VoidLightBackground
import com.voidhorizon.browser.ui.theme.VoidObsidian
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoRuntimeSettings

/**
 * Appearance → Theme on the phone: the menu choice changes the browser's colours, the window background and
 * the design an open page is told about, live and without reloading it (the fixture's per-load id stays).
 * Needs port 8711 (tools/fixtures/appearance_fixtures.py). The phone's own dark-mode setting is never
 * changed; System default is checked against whatever the phone reports now. The original choice is restored.
 */
@RunWith(AndroidJUnit4::class)
class AppearanceTest {

    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val app get() = compose.activity.application as VoidHorizonApp
    private val title get() = app.tab().title

    private fun choose(theme: AppTheme) {
        if (compose.onAllNodesWithTag("appearance_open").fetchSemanticsNodes().isEmpty()) {
            compose.onNodeWithTag("tools_toggle").performClick()
        }
        compose.onNodeWithTag("appearance_open").performScrollTo().performClick()
        compose.onNodeWithTag("theme_${theme.name}").performScrollTo().performClick().assertIsSelected()
        compose.onNodeWithTag("appearance_close").performClick()
        compose.waitForIdle()
    }

    private fun waitForTitle(timeout: Long, wanted: String, ok: (String) -> Boolean) {
        try {
            compose.waitUntil(timeoutMillis = timeout) { ok(title) }
        } catch (e: androidx.compose.ui.test.ComposeTimeoutException) {
            throw AssertionError("wanted $wanted; page title is '$title', url ${app.tab().url}", e)
        }
    }

    // Fixture title: "appearance <run> <per-load id> <dark|light>".
    private fun pageReports(load: String, design: String) =
        waitForTitle(10_000, "appearance live $load $design") { it == "appearance live $load $design" }

    private fun windowColor() = compose.runOnIdle {
        (compose.activity.window.decorView.background as ColorDrawable).color
    }

    @Test
    fun themeChoiceSwitchesBrowserAndOpenPageWithoutReloading() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        val appearance = app.engine().appearance
        val original = appearance.theme
        val phoneDark = (compose.activity.resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) ==
            Configuration.UI_MODE_NIGHT_YES
        try {
            // First, before any change in this fresh process: the saved choice reaches pages from startup.
            // (It only tells the difference when the saved choice and the phone's dark mode disagree.)
            val startup = if (original.isDark(phoneDark)) "dark" else "light"
            compose.runOnIdle { app.tab().submit("localhost:8711/appearance.html?run=start") }
            waitForTitle(20_000, "the saved $startup design") { it.startsWith("appearance start ") && it.endsWith(" $startup") }

            compose.runOnIdle { appearance.select(AppTheme.LIGHT) }
            compose.runOnIdle { app.tab().submit("localhost:8711/appearance.html?run=live") }
            waitForTitle(20_000, "the light design") { it.startsWith("appearance live ") && it.endsWith(" light") }
            val load = title.split(" ")[2]

            choose(AppTheme.DARK)
            pageReports(load, "dark")
            choose(AppTheme.LIGHT)
            pageReports(load, "light")
            assertEquals(GeckoRuntimeSettings.COLOR_SCHEME_LIGHT, app.engine().runtime.settings.preferredColorScheme)
            assertEquals(VoidLightBackground.toArgb(), windowColor())
            assertEquals(AppTheme.LIGHT, AppearanceSettings.stored(compose.activity))

            choose(AppTheme.SYSTEM)
            pageReports(load, if (phoneDark) "dark" else "light")
            assertEquals(GeckoRuntimeSettings.COLOR_SCHEME_SYSTEM, app.engine().runtime.settings.preferredColorScheme)
            assertEquals((if (phoneDark) VoidObsidian else VoidLightBackground).toArgb(), windowColor())

            choose(AppTheme.DARK)
            pageReports(load, "dark")
            assertEquals(VoidObsidian.toArgb(), windowColor())
            assertEquals(AppTheme.DARK, AppearanceSettings.stored(compose.activity))
        } finally {
            compose.runOnIdle { appearance.select(original) }
        }
    }
}
