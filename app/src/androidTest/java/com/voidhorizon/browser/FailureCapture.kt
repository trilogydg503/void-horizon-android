package com.voidhorizon.browser

import android.app.Activity
import android.graphics.Bitmap
import android.util.Log
import androidx.compose.ui.test.SemanticsNodeInteractionsProvider
import androidx.compose.ui.test.isRoot
import androidx.compose.ui.test.printToLog
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File

/**
 * Evidence for intermittent UI failures (BUG-027): a screenshot in the app's own external
 * files directory (`adb pull /sdcard/Android/data/<package>/files/test-failures/`), every
 * Compose root's semantics tree and the keyboard state in logcat (tag [TAG]).
 * Fixture-only pages are on screen when it runs; it never captures by itself.
 */
object FailureCapture {
    const val TAG = "VHFailure"

    fun capture(name: String, compose: SemanticsNodeInteractionsProvider, activity: Activity) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        var ime = "unknown"
        instrumentation.runOnMainSync {
            val insets = ViewCompat.getRootWindowInsets(activity.window.decorView)
            ime = insets?.isVisible(WindowInsetsCompat.Type.ime())?.toString() ?: "no insets"
        }
        Log.w(TAG, "$name: keyboard visible=$ime")
        runCatching {
            compose.onAllNodes(isRoot(), useUnmergedTree = true).printToLog("$TAG:$name")
        }.onFailure { Log.w(TAG, "$name: semantics dump failed: $it") }
        runCatching {
            val shot: Bitmap = instrumentation.uiAutomation.takeScreenshot() ?: error("no screenshot")
            val dir = File(instrumentation.targetContext.getExternalFilesDir(null), "test-failures").apply { mkdirs() }
            File(dir, "$name.png").outputStream().use { shot.compress(Bitmap.CompressFormat.PNG, 100, it) }
            shot.recycle()
            Log.w(TAG, "$name: screenshot test-failures/$name.png")
        }.onFailure { Log.w(TAG, "$name: screenshot failed: $it") }
    }
}
