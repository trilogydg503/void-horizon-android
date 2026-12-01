"""Appearance → Theme: Dark (default), Light or System default (desktop 0.1.18 Appearance; owner request
2026-12-01). The choice sets VOID HORIZON's own colours, the system bars and the window background, and the
design websites are told you prefer (GeckoRuntimeSettings.preferredColorScheme). Open pages switch without
reloading. New files (AppearanceSettings.kt, AppearanceButton.kt, AppearanceTest.kt, AppearanceThemeTest.kt)
are written separately."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/ui/theme/Theme.kt", [
        ('''import androidx.compose.material3.darkColorScheme
''', '''import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
'''),
        ('''val VoidError = Color(0xFFFF6B6B)
''', '''val VoidError = Color(0xFFFF6B6B)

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
'''),
        ('''/** VOID design: obsidian surfaces with emerald/cyan accents. */
@Composable
fun VoidHorizonTheme(content: @Composable () -> Unit) {
    MaterialTheme(colorScheme = VoidColors, content = content)
}
''', '''// Container roles are set so dialogs and menus stay on the VOID palette instead of Material's defaults.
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
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [
        ('''import android.content.Intent
''', '''import android.content.Intent
import android.content.res.Configuration
import android.graphics.drawable.ColorDrawable
'''),
        ('''import androidx.activity.enableEdgeToEdge
''', '''import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.LaunchedEffect
'''),
        ('''import com.voidhorizon.browser.browser.IncomingLinks
''', '''import com.voidhorizon.browser.browser.IncomingLinks
import com.voidhorizon.browser.engine.AppearanceSettings
'''),
        ('''import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
''', '''import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import com.voidhorizon.browser.ui.theme.VoidLightBackground
'''),
        ('''    override fun onCreate(savedInstanceState: Bundle?) {
        // The VOID UI is always dark, so system bar icons stay light.
        val bars = SystemBarStyle.dark(VoidObsidian.toArgb())
        enableEdgeToEdge(statusBarStyle = bars, navigationBarStyle = bars)
        super.onCreate(savedInstanceState)''', '''    /** System bar icons and the window background follow Appearance → Theme. */
    private fun applyWindowTheme(dark: Boolean) {
        val color = (if (dark) VoidObsidian else VoidLightBackground).toArgb()
        val bars = if (dark) SystemBarStyle.dark(color) else SystemBarStyle.light(color, color)
        enableEdgeToEdge(statusBarStyle = bars, navigationBarStyle = bars)
        window.setBackgroundDrawable(ColorDrawable(color))
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        val systemDark = (resources.configuration.uiMode and Configuration.UI_MODE_NIGHT_MASK) ==
            Configuration.UI_MODE_NIGHT_YES
        applyWindowTheme(AppearanceSettings.stored(this).isDark(systemDark))
        super.onCreate(savedInstanceState)'''),
        ('''            ReportDrawnWhen { engine.navigationAllowed }
            VoidHorizonTheme {''', '''            ReportDrawnWhen { engine.navigationAllowed }
            // uiMode is handled by this Activity, so System default switches live without recreating it.
            val dark = engine.appearance.theme.isDark(isSystemInDarkTheme())
            LaunchedEffect(dark) { applyWindowTheme(dark) }
            VoidHorizonTheme(dark) {'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
        ('''    val pageDisplay: PageDisplaySettings,
) {''', '''    val pageDisplay: PageDisplaySettings,
    /** Appearance → Theme; also the design websites are told you prefer. */
    val appearance: AppearanceSettings,
) {'''),
        ('''            val pageDisplay = PageDisplaySettings(app)
            val settings = pageDisplay.applyTo(GeckoRuntimeSettings.Builder())''', '''            val pageDisplay = PageDisplaySettings(app)
            val appearance = AppearanceSettings(app)
            val settings = appearance.applyTo(pageDisplay.applyTo(GeckoRuntimeSettings.Builder()))'''),
        ('''            pageDisplay.attach(runtime.settings)
            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies, pageDisplay).also {''', '''            pageDisplay.attach(runtime.settings)
            appearance.attach(runtime.settings)
            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting, cookies, pageDisplay, appearance).also {'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''                                PageDisplayButton(engine.pageDisplay)
''', '''                                PageDisplayButton(engine.pageDisplay)
                                AppearanceButton(engine.appearance)
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/PagePromptDialog.kt", [
        ('''import com.voidhorizon.browser.prompts.PromptValues
import com.voidhorizon.browser.ui.theme.VoidCyan
import com.voidhorizon.browser.ui.theme.VoidEmerald
import com.voidhorizon.browser.ui.theme.VoidObsidian
''', '''import com.voidhorizon.browser.prompts.PromptValues
'''),
        ('''                    // The theme defines no container roles; keep the picker on the VOID palette.
                    TimePicker(state = state, modifier = Modifier.testTag("prompt_time"), colors = TimePickerDefaults.colors(
                        selectorColor = VoidEmerald,
                        clockDialSelectedContentColor = VoidObsidian,
                        timeSelectorSelectedContainerColor = VoidEmerald.copy(alpha = 0.22f),
                        timeSelectorSelectedContentColor = VoidEmerald,
                        periodSelectorSelectedContainerColor = VoidCyan.copy(alpha = 0.22f),
                        periodSelectorSelectedContentColor = VoidCyan,''', '''                    // The dark theme defines no container roles; keep the picker on the VOID accents in both themes.
                    val accents = MaterialTheme.colorScheme
                    TimePicker(state = state, modifier = Modifier.testTag("prompt_time"), colors = TimePickerDefaults.colors(
                        selectorColor = accents.primary,
                        clockDialSelectedContentColor = accents.onPrimary,
                        timeSelectorSelectedContainerColor = accents.primary.copy(alpha = 0.22f),
                        timeSelectorSelectedContentColor = accents.primary,
                        periodSelectorSelectedContainerColor = accents.secondary.copy(alpha = 0.22f),
                        periodSelectorSelectedContentColor = accents.secondary,'''),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ('''        display = display_response(p)
        if display is not None:
            return self.send(*display)
''', '''        display = display_response(p)
        if display is not None:
            return self.send(*display)

        from appearance_fixtures import response as appearance_response
        appearance = appearance_response(p)
        if appearance is not None:
            return self.send(*appearance)
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="page_display_reset">Reset</string>
''', '''    <string name="page_display_reset">Reset</string>
    <string name="appearance_title">Appearance</string>
    <string name="appearance_theme">Theme</string>
    <string name="theme_dark">Dark</string>
    <string name="theme_light">Light</string>
    <string name="theme_system">System default</string>
    <string name="appearance_note">Sets VOID HORIZON\\'s colours and tells websites which design you prefer, in normal and private tabs. Sites that offer both designs switch without reloading. System default follows Android\\'s dark theme.</string>
'''),
    ]),
])
