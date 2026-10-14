"""Distinguish Android app capability preparation from origin-validated site consent."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/permissions/CapturePermissions.kt", [(
        '    data class Request(val origin: String, val camera: Boolean, val microphone: Boolean)',
        '    data class Request(val origin: String, val camera: Boolean, val microphone: Boolean, val appCapability: Boolean)',
    ), (
        '    private fun consent(session: GeckoSession, uri: String, names: Set<String>, complete: (Boolean) -> Unit) {',
        '    private fun consent(session: GeckoSession, uri: String, names: Set<String>, appCapability: Boolean = false, complete: (Boolean) -> Unit) {',
    ), (
        '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names)',
        '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability)',
    ), (
        '        else consent(session, uri, names) { if (it) callback.grant() else callback.reject() }',
        '        // This engine callback has no requesting URI. It can only prepare an app capability;\n'
        '        // onMediaPermissionRequest must still validate the actual origin and ask separately.\n'
        '        else consent(session, uri, names, appCapability = true) { if (it) callback.grant() else callback.reject() }',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/ui/SitePermissions.kt", [(
        '        title = { Text("Allow $capability?") },\n'
        '        text = { Text("${request.origin}\\n\\nAllow this request only. Android may ask for app permission too. A newly authorized device can cause a second site prompt before capture starts.") },',
        '        title = { Text(if (request.appCapability) "Enable $capability for VOID HORIZON?" else "Allow $capability?") },\n'
        '        text = { Text(if (request.appCapability)\n'
        '            "Current page: ${request.origin}\\n\\nAndroid must authorize the app first. This does not approve a website; the requesting site must pass a separate consent check before capture."\n'
        '            else "${request.origin}\\n\\nAllow this capture request only. Navigation resets consent.") },',
    ), (
        'modifier = Modifier.testTag("capture_allow")) { Text("Allow once") }',
        'modifier = Modifier.testTag("capture_allow")) { Text(if (request.appCapability) "Continue to Android" else "Allow once") }',
    )]),
])
