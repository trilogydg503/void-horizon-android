package com.voidhorizon.browser

import android.content.Intent
import android.content.res.Configuration
import android.graphics.drawable.ColorDrawable
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.ReportDrawnWhen
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.graphics.toArgb
import com.voidhorizon.browser.browser.IncomingLinks
import com.voidhorizon.browser.engine.AppearanceSettings
import com.voidhorizon.browser.ui.BrowserScreen
import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import com.voidhorizon.browser.ui.theme.VoidLightBackground
import com.voidhorizon.browser.ui.theme.VoidObsidian

class MainActivity : ComponentActivity() {
    private val captureLauncher = registerForActivityResult(
        androidx.activity.result.contract.ActivityResultContracts.RequestMultiplePermissions(),
    ) { granted ->
        // The runtime rechecks exactly what the request needs (location: precise or approximate).
        (application as VoidHorizonApp).engine().captureRuntime.finish(granted.values.any { it })
    }
    /** singleTask: links and shared text arrive here while the app is running. */
    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        IncomingLinks.from(intent)?.let { (application as VoidHorizonApp).tabs().openIncoming(it) }
    }

    override fun onStart() {
        super.onStart()
        (application as VoidHorizonApp).engine().captureRuntime.foreground = true
        (application as VoidHorizonApp).media().visible = true
        // Filter lists may be due for their periodic check (only while the app is open).
        (application as VoidHorizonApp).engine().updates.maybeAutoCheck()
    }

    override fun onStop() {
        val app = application as VoidHorizonApp
        app.engine().captureRuntime.foreground = false
        app.media().visible = false
        app.tabs().tabs.forEach { it.permissions.invalidate() }
        app.tabs().saveSession()
        super.onStop()
    }

    override fun onDestroy() {
        val app = application as VoidHorizonApp
        app.engine().captureRuntime.launch = null
        app.engine().captureRuntime.finish(false)
        app.tabs().tabs.forEach { it.permissions.invalidate() }
        super.onDestroy()
    }

    /** System bar icons and the window background follow Appearance → Theme. */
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
        super.onCreate(savedInstanceState)
        val versionName = packageManager.getPackageInfo(packageName, 0).versionName ?: "?"
        val app = application as VoidHorizonApp
        val engine = app.engine()
        engine.captureRuntime.launch = { captureLauncher.launch(it) }
        val tabs = app.tabs()
        // A recreated Activity (savedInstanceState) already handled its launch intent.
        if (savedInstanceState == null) IncomingLinks.from(intent)?.let { tabs.openIncoming(it) }
        setContent {
            // Startup metric (platform "Fully drawn"): navigation may start. No page load is awaited.
            ReportDrawnWhen { engine.navigationAllowed }
            // uiMode is handled by this Activity, so System default switches live without recreating it.
            val dark = engine.appearance.theme.isDark(isSystemInDarkTheme())
            LaunchedEffect(dark) { applyWindowTheme(dark) }
            VoidHorizonTheme(dark) {
                BrowserScreen(engine = engine, tabs = tabs, bookmarks = app.bookmarks(), history = app.history(), downloads = app.downloads(), versionName = versionName)
            }
        }
    }
}

