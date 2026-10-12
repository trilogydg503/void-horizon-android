package com.voidhorizon.browser.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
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

/** VOID design: obsidian surfaces with emerald/cyan accents. */
@Composable
fun VoidHorizonTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = VoidColors, content = content)
}
