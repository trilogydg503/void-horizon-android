package com.voidhorizon.browser.engine

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.GeckoRuntimeSettings

/** Appearance → Theme: saved values, the Dark default, and what websites are told. */
class AppearanceThemeTest {

    @Test
    fun savedValuesReadBackAndAnythingElseIsDark() {
        AppTheme.entries.forEach { assertEquals(it, AppTheme.read(it.name)) }
        assertEquals(AppTheme.DARK, AppTheme.DEFAULT)
        listOf(null, "", "dark", "AUTO", 1, true).forEach { assertEquals(AppTheme.DARK, AppTheme.read(it)) }
    }

    @Test
    fun onlySystemDefaultFollowsAndroid() {
        assertTrue(AppTheme.DARK.isDark(systemDark = false))
        assertFalse(AppTheme.LIGHT.isDark(systemDark = true))
        assertTrue(AppTheme.SYSTEM.isDark(systemDark = true))
        assertFalse(AppTheme.SYSTEM.isDark(systemDark = false))
    }

    @Test
    fun websitesAreToldTheSameDesign() {
        assertEquals(GeckoRuntimeSettings.COLOR_SCHEME_DARK, AppTheme.DARK.geckoScheme)
        assertEquals(GeckoRuntimeSettings.COLOR_SCHEME_LIGHT, AppTheme.LIGHT.geckoScheme)
        assertEquals(GeckoRuntimeSettings.COLOR_SCHEME_SYSTEM, AppTheme.SYSTEM.geckoScheme)
    }
}
