package com.voidhorizon.browser

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.ui.graphics.toArgb
import com.voidhorizon.browser.ui.BrowserScreen
import com.voidhorizon.browser.ui.theme.VoidHorizonTheme
import com.voidhorizon.browser.ui.theme.VoidObsidian

class MainActivity : ComponentActivity() {
    override fun onStart() {
        super.onStart()
        // Filter lists may be due for their periodic check (only while the app is open).
        (application as VoidHorizonApp).engine().updates.maybeAutoCheck()
    }

    override fun onStop() {
        (application as VoidHorizonApp).tabs().saveSession()
        super.onStop()
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        // The VOID UI is always dark, so system bar icons stay light.
        val bars = SystemBarStyle.dark(VoidObsidian.toArgb())
        enableEdgeToEdge(statusBarStyle = bars, navigationBarStyle = bars)
        super.onCreate(savedInstanceState)
        val versionName = packageManager.getPackageInfo(packageName, 0).versionName ?: "?"
        val app = application as VoidHorizonApp
        val engine = app.engine()
        val tabs = app.tabs()
        setContent {
            VoidHorizonTheme {
                BrowserScreen(engine = engine, tabs = tabs, bookmarks = app.bookmarks(), history = app.history(), downloads = app.downloads(), versionName = versionName)
            }
        }
    }
}

