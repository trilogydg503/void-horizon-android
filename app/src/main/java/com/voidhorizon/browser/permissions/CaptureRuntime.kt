package com.voidhorizon.browser.permissions

import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.ContextCompat

/** Activity owns the system dialog; application owns only a bounded pending callback. */
class CaptureRuntime(private val context: Context) {
    var launch: ((Array<String>) -> Unit)? = null
    var foreground = false
    private var pending: ((Boolean) -> Unit)? = null

    fun granted(names: Set<String>): Boolean = names.all {
        ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED
    }

    fun request(names: Set<String>, complete: (Boolean) -> Unit) {
        if (!foreground || launch == null || pending != null || names.isEmpty()) { complete(false); return }
        if (granted(names)) { complete(true); return }
        pending = { accepted -> complete(accepted && granted(names)) }
        try { launch?.invoke(names.toTypedArray()) } catch (_: IllegalStateException) { finish(false) }
    }

    fun finish(accepted: Boolean) {
        val callback = pending
        pending = null
        callback?.invoke(accepted)
    }
}
