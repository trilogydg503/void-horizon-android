package com.voidhorizon.browser.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

// Palette shared with the launcher artwork (tools/make_android_icons.py).
val VoidObsidian = Color(0xFF05080B)
val VoidSurface = Color(0xFF0B1014)
val VoidSurfaceHigh = Color(0xFF131A20)
val VoidEmerald = Color(0xFF0FF09E)
val VoidCyan = Color(0xFF21D4ED)
val VoidText = Color(0xFFE6EDF1)
val VoidTextMuted = Color(0xFF9AA8B1)
val VoidOutline = Color(0xFF2A353D)
val VoidError = Color(0xFFFF6B6B)

// Light theme: the desktop light palette (browser.css, 0.1.18), darker emerald/cyan for readable contrast.
val VoidLightBackground = Color(0xFFF3F6F7)
val VoidLightSurface = Color(0xFFFFFFFF)
val VoidLightSurfaceHigh = Color(0xFFEEF3F4)
val VoidLightEmerald = Color(0xFF0A7F6C)
val VoidLightCyan = Color(0xFF1B7F95)
val VoidLightText = Color(0xFF10202A)
val VoidLightTextMuted = Color(0xFF4F6670)
val VoidLightOutline = Color(0xFFC3D2D6)
val VoidLightError = Color(0xFFB3261E)

private val VoidColors = darkColorScheme(
    primary = VoidEmerald,
    onPrimary = VoidObsidian,
    secondary = VoidCyan,
    onSecondary = VoidObsidian,
    tertiary = VoidCyan,
    onTertiary = VoidObsidian,
    background = VoidObsidian,
    onBackground = VoidText,
    surface = VoidSurface,
    onSurface = VoidText,
    surfaceVariant = VoidSurfaceHigh,
    onSurfaceVariant = VoidTextMuted,
    outline = VoidOutline,
    error = VoidError,
    onError = VoidObsidian,
)

// Container roles are set so dialogs and menus stay on the VOID palette instead of Material's defaults.
private val VoidLightColors = lightColorScheme(
    primary = VoidLightEmerald,
    onPrimary = VoidLightSurface,
    primaryContainer = Color(0xFFCFE9E3),
    onPrimaryContainer = VoidLightText,
    secondary = VoidLightCyan,
    onSecondary = VoidLightSurface,
    secondaryContainer = Color(0xFFD5EBE6),
    onSecondaryContainer = VoidLightText,
    tertiary = VoidLightCyan,
    onTertiary = VoidLightSurface,
    background = VoidLightBackground,
    onBackground = VoidLightText,
    surface = VoidLightSurface,
    onSurface = VoidLightText,
    surfaceVariant = VoidLightSurfaceHigh,
    onSurfaceVariant = VoidLightTextMuted,
    surfaceContainerLowest = VoidLightSurface,
    surfaceContainerLow = Color(0xFFF7FAFA),
    surfaceContainer = VoidLightSurfaceHigh,
    surfaceContainerHigh = Color(0xFFE6EEF0),
    surfaceContainerHighest = Color(0xFFDDE7EA),
    outline = VoidLightOutline,
    outlineVariant = Color(0xFFD3DEE1),
    error = VoidLightError,
    onError = VoidLightSurface,
)

/** VOID design: obsidian surfaces with emerald/cyan accents, or the light palette (Appearance → Theme). */
@Composable
fun VoidHorizonTheme(dark: Boolean = true, content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = if (dark) VoidColors else VoidLightColors, content = content)
}
