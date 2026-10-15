package com.voidhorizon.browser.permissions

import android.annotation.SuppressLint
import android.os.Handler
import android.os.Looper
import android.util.Log
import org.mozilla.geckoview.GeckoSession.PermissionDelegate
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission
import org.mozilla.geckoview.StorageController

/**
 * BUG-036: GeckoView stores every site-permission answer (forever in normal mode, until the last
 * private tab closes in private mode) and honours a stored ALLOW without asking the app again.
 * Consent here is per document, so the records of the types this app answers are removed:
 * at startup before the first navigation, after each answer, and when a page commits.
 * Autoplay, DRM and tracking-protection records belong to Gecko's own policy and stay.
 */
class StoredSitePermissions(private val storage: StorageController) {
    private val main = Handler(Looper.getMainLooper())

    /** Removes every stored app-answered record; [done] runs once, at the latest after a bounded wait. */
    fun clearAll(done: () -> Unit) {
        var finished = false
        val finish = { if (!finished) { finished = true; done() } }
        main.postDelayed({ if (!finished) Log.w(TAG, "Stored permission check timed out"); finish() }, CLEAR_TIMEOUT_MS)
        storage.allPermissions.accept({ list ->
            forget(list.orEmpty())
            finish()
        }, { error ->
            Log.w(TAG, "Stored permission check failed: ${error?.javaClass?.simpleName ?: "unknown"}")
            finish()
        })
    }

    /**
     * Removes the app-answered records in [perms]; other records are left alone. GeckoView's
     * documented VALUE_PROMPT stores a new "prompt" record for the origin; Gecko's permission
     * manager deletes the record (memory and database) only for UNKNOWN_ACTION (0).
     */
    @SuppressLint("WrongConstant")
    fun forget(perms: Iterable<ContentPermission>) {
        perms.filter { it.permission in APP_ANSWERED }.forEach { storage.setPermission(it, REMOVE) }
    }

    /**
     * Gecko writes its record only after the app answered (for location after the Android step too),
     * so look again on a short bounded schedule. Nothing is retried after the last check.
     */
    fun forgetAfterAnswer(uri: String, privateMode: Boolean, permission: Int) {
        if (permission !in APP_ANSWERED || uri.isEmpty()) return
        for (delay in RECHECK_MS) main.postDelayed({
            storage.getPermissions(uri, privateMode).accept({ list ->
                forget(list.orEmpty().filter { it.permission == permission })
            }, { })
        }, delay)
    }

    companion object {
        private const val TAG = "VHPermissions"
        private const val CLEAR_TIMEOUT_MS = 5_000L

        /** nsIPermissionManager.UNKNOWN_ACTION: PermissionManager::AddInternal removes the entry. */
        private const val REMOVE = 0
        private val RECHECK_MS = longArrayOf(30, 100, 250, 600, 1_500, 4_000)

        /**
         * Content permissions this app answers itself (see CapturePermissions.onContentPermissionRequest).
         * Storage access is excluded: GeckoView never stores a denial, and Gecko's own login
         * heuristics may grant it.
         */
        val APP_ANSWERED = setOf(
            PermissionDelegate.PERMISSION_GEOLOCATION,
            PermissionDelegate.PERMISSION_DESKTOP_NOTIFICATION,
            PermissionDelegate.PERMISSION_PERSISTENT_STORAGE,
            PermissionDelegate.PERMISSION_XR,
            PermissionDelegate.PERMISSION_LOCAL_DEVICE_ACCESS,
            PermissionDelegate.PERMISSION_LOCAL_NETWORK_ACCESS,
        )
    }
}
