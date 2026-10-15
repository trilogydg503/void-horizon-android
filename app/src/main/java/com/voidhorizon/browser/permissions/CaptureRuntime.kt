package com.voidhorizon.browser.permissions

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import androidx.core.content.ContextCompat

/** Activity owns the system dialog; application owns only a bounded pending callback. */
class CaptureRuntime(private val context: Context) {
    var launch: ((Array<String>) -> Unit)? = null
    var foreground = false
    private var pending: ((Boolean) -> Unit)? = null

    /** Capture needs every named permission; location needs either precise or approximate. */
    fun granted(names: Set<String>): Boolean {
        val held = { name: String -> ContextCompat.checkSelfPermission(context, name) == PackageManager.PERMISSION_GRANTED }
        return if (names.isNotEmpty() && names.all { it in LOCATION_PERMISSIONS }) names.any(held) else names.all(held)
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

    companion object {
        /** Requested together so Android 12+ can offer Approximate. */
        val LOCATION_PERMISSIONS = setOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
    }
}
