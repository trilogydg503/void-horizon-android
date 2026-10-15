package com.voidhorizon.browser.permissions

import android.Manifest
import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSession.PermissionDelegate
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.MediaSource

/**
 * One tab/document's camera, microphone and location consent. No grants, device names or private
 * origins go to disk; Gecko's own records of the answers are removed (BUG-036).
 */
class CapturePermissions(private val runtime: CaptureRuntime, private val stored: StoredSitePermissions? = null) : PermissionDelegate {
    data class Request(val origin: String, val camera: Boolean, val microphone: Boolean, val appCapability: Boolean, val location: Boolean = false)
    var isCurrent: () -> Boolean = { false }
    var sessionIsCurrent: (GeckoSession) -> Boolean = { false }
    var origin by mutableStateOf<String?>(null)
        private set
    var ask by mutableStateOf(false)
        private set
    var request by mutableStateOf<Request?>(null)
        private set
    var active by mutableStateOf(false)
        private set
    private var revision = 0
    private var resolve: ((Boolean) -> Unit)? = null
    private var finishPending: ((Boolean) -> Unit)? = null
    /** This document's revision when its location consent was granted; Gecko's Android step uses it once. */
    private var locationToken: Int? = null
    private val main = Handler(Looper.getMainLooper())

    fun navigate(uri: String) {
        invalidate()
        origin = PermissionOrigin.parse(uri)
        ask = false
        active = false
    }

    fun committed(uri: String) {
        val next = PermissionOrigin.parse(uri)
        if (next != origin) navigate(uri)
    }

    fun allowAsking() { if (origin != null && isCurrent() && runtime.foreground) ask = true }

    /** Rejects an in-flight prompt. Tab switches/background/close never grant a late result. */
    fun invalidate() {
        revision++
        val callback = finishPending
        finishPending = null
        resolve = null
        request = null
        callback?.invoke(false)
    }

    fun block() { ask = false; invalidate() }

    fun answer(allow: Boolean) {
        val callback = resolve
        resolve = null
        request = null
        callback?.invoke(allow)
    }

    private fun eligible(session: GeckoSession, uri: String): Boolean =
        sessionIsCurrent(session) && isCurrent() && runtime.foreground && ask &&
            origin != null && PermissionOrigin.parse(uri) == origin

    private fun consent(session: GeckoSession, uri: String, names: Set<String>, appCapability: Boolean = false, location: Boolean = false, complete: (Boolean) -> Unit) {
        if (!eligible(session, uri) || finishPending != null || names.isEmpty()) { complete(false); return }
        val token = revision
        val stillValid = { token == revision && eligible(session, uri) }
        var settled = false
        val finish: (Boolean) -> Unit = { allowed ->
            if (!settled) {
                settled = true
                finishPending = null
                resolve = null
                request = null
                complete(allowed)
            }
        }
        finishPending = finish
        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability, location)
        resolve = { allow ->
            if (!allow || !stillValid()) finish(false)
            else runtime.request(names) { granted -> finish(granted && stillValid()) }
        }
        // Bound both native and Android stages. The system dialog itself belongs to Android.
        main.postDelayed({ if (token == revision && finishPending != null) invalidate() }, 60_000)
    }

    override fun onAndroidPermissionsRequest(session: GeckoSession, permissions: Array<out String>?, callback: PermissionDelegate.Callback) {
        val names = permissions?.toSet().orEmpty()
        if (names.isNotEmpty() && names.all { it in CaptureRuntime.LOCATION_PERMISSIONS }) {
            // Gecko asks only after this app allowed a location request; that consent is used once,
            // for the same live document. Approximate location is enough.
            val token = locationToken
            locationToken = null
            if (token == revision && sessionIsCurrent(session) && isCurrent() && runtime.foreground &&
                runtime.granted(CaptureRuntime.LOCATION_PERMISSIONS)) callback.grant() else callback.reject()
            return
        }
        if (names.isEmpty() || names.any { it !in CAPTURE_PERMISSIONS }) { callback.reject(); return }
        val uri = origin ?: run { callback.reject(); return }
        if (eligible(session, uri) && runtime.granted(names)) callback.grant()
        // This engine callback has no requesting URI. It can only prepare an app capability;
        // onMediaPermissionRequest must still validate the actual origin and ask separately.
        else consent(session, uri, names, appCapability = true) { if (it) callback.grant() else callback.reject() }
    }

    override fun onMediaPermissionRequest(session: GeckoSession, uri: String, video: Array<out MediaSource>?, audio: Array<out MediaSource>?, callback: PermissionDelegate.MediaCallback) {
        val camera = video?.firstOrNull { it.source == MediaSource.SOURCE_CAMERA && it.type == MediaSource.TYPE_VIDEO }
        val microphone = audio?.firstOrNull { it.source == MediaSource.SOURCE_MICROPHONE && it.type == MediaSource.TYPE_AUDIO }
        // No screen/system-audio capture or arbitrary source fallback.
        if ((!video.isNullOrEmpty() && camera == null) || (!audio.isNullOrEmpty() && microphone == null)) {
            callback.reject(); return
        }
        val names = buildSet {
            if (camera != null) add(Manifest.permission.CAMERA)
            if (microphone != null) add(Manifest.permission.RECORD_AUDIO)
        }
        consent(session, uri, names) { allowed ->
            if (allowed) { active = true; callback.grant(camera, microphone) } else callback.reject()
        }
    }

    override fun onContentPermissionRequest(session: GeckoSession, perm: ContentPermission): GeckoResult<Int>? {
        when (perm.permission) {
            // Preserve Gecko's existing autoplay/DRM policy; a permission UI must not break user playback.
            PermissionDelegate.PERMISSION_AUTOPLAY_AUDIBLE, PermissionDelegate.PERMISSION_AUTOPLAY_INAUDIBLE,
            PermissionDelegate.PERMISSION_MEDIA_KEY_SYSTEM_ACCESS -> return null
        }
        val uri: String = perm.uri
        val result = GeckoResult<Int>()
        val answer = { allowed: Boolean ->
            result.complete(if (allowed) ContentPermission.VALUE_ALLOW else ContentPermission.VALUE_DENY)
            // BUG-036: Gecko stores the answer next; consent must not outlive this document.
            stored?.forgetAfterAnswer(uri, perm.privateMode, perm.permission)
        }
        // Location only, requested by the top-level document's own origin (the principal's origin
        // carries a '^…' attribute suffix in private mode). Other site permissions stay denied.
        val requester = PermissionOrigin.parse((perm.thirdPartyOrigin ?: "").substringBefore('^'))
        if (perm.permission != PermissionDelegate.PERMISSION_GEOLOCATION || requester == null || requester != PermissionOrigin.parse(uri)) {
            answer(false)
            return result
        }
        consent(session, uri, CaptureRuntime.LOCATION_PERMISSIONS, location = true) { allowed ->
            if (allowed) { active = true; locationToken = revision }
            answer(allowed)
        }
        return result
    }

    companion object {
        val CAPTURE_PERMISSIONS = setOf(Manifest.permission.CAMERA, Manifest.permission.RECORD_AUDIO)
    }
}
