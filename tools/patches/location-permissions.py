"""Page-scoped location consent and removal of Gecko's stored site-permission answers (BUG-036)."""
from patch_support import apply

apply([
    ("app/src/main/AndroidManifest.xml", [(
        '    <uses-feature android:name="android.hardware.microphone" android:required="false" />\n',
        '    <uses-feature android:name="android.hardware.microphone" android:required="false" />\n'
        '    <!--\n'
        '        Only explicit, page-scoped location consent can request these. Both are requested\n'
        '        together so Android 12+ can offer Approximate; either one is enough. Gecko reads\n'
        '        Android\'s LocationManager only (no network geolocation service).\n'
        '    -->\n'
        '    <uses-permission android:name="android.permission.ACCESS_COARSE_LOCATION" />\n'
        '    <uses-permission android:name="android.permission.ACCESS_FINE_LOCATION" />\n'
        '    <uses-feature android:name="android.hardware.location" android:required="false" />\n'
        '    <uses-feature android:name="android.hardware.location.gps" android:required="false" />\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/permissions/CaptureRuntime.kt", [(
        'import android.content.Context\n',
        'import android.Manifest\n'
        'import android.content.Context\n',
    ), (
        '    fun granted(names: Set<String>): Boolean = names.all {\n'
        '        ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED\n'
        '    }\n',
        '    /** Capture needs every named permission; location needs either precise or approximate. */\n'
        '    fun granted(names: Set<String>): Boolean {\n'
        '        val held = { name: String -> ContextCompat.checkSelfPermission(context, name) == PackageManager.PERMISSION_GRANTED }\n'
        '        return if (names.isNotEmpty() && names.all { it in LOCATION_PERMISSIONS }) names.any(held) else names.all(held)\n'
        '    }\n',
    ), (
        '        callback?.invoke(accepted)\n'
        '    }\n'
        '}\n',
        '        callback?.invoke(accepted)\n'
        '    }\n'
        '\n'
        '    companion object {\n'
        '        /** Requested together so Android 12+ can offer Approximate. */\n'
        '        val LOCATION_PERMISSIONS = setOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)\n'
        '    }\n'
        '}\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [(
        '        (application as VoidHorizonApp).engine().captureRuntime.finish(granted.isNotEmpty() && granted.values.all { it })\n',
        '        // The runtime rechecks exactly what the request needs (location: precise or approximate).\n'
        '        (application as VoidHorizonApp).engine().captureRuntime.finish(granted.values.any { it })\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/permissions/CapturePermissions.kt", [(
        "/** One tab/document's camera/mic consent. No grants, device names or private origins go to disk. */\n"
        "class CapturePermissions(private val runtime: CaptureRuntime) : PermissionDelegate {\n"
        "    data class Request(val origin: String, val camera: Boolean, val microphone: Boolean, val appCapability: Boolean)\n",
        "/**\n"
        " * One tab/document's camera, microphone and location consent. No grants, device names or private\n"
        " * origins go to disk; Gecko's own records of the answers are removed (BUG-036).\n"
        " */\n"
        "class CapturePermissions(private val runtime: CaptureRuntime, private val stored: StoredSitePermissions? = null) : PermissionDelegate {\n"
        "    data class Request(val origin: String, val camera: Boolean, val microphone: Boolean, val appCapability: Boolean, val location: Boolean = false)\n",
    ), (
        '    private var finishPending: ((Boolean) -> Unit)? = null\n',
        '    private var finishPending: ((Boolean) -> Unit)? = null\n'
        "    /** This document's revision when its location consent was granted; Gecko's Android step uses it once. */\n"
        '    private var locationToken: Int? = null\n',
    ), (
        '    private fun consent(session: GeckoSession, uri: String, names: Set<String>, appCapability: Boolean = false, complete: (Boolean) -> Unit) {\n',
        '    private fun consent(session: GeckoSession, uri: String, names: Set<String>, appCapability: Boolean = false, location: Boolean = false, complete: (Boolean) -> Unit) {\n',
    ), (
        '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability)\n',
        '        request = Request(origin!!, Manifest.permission.CAMERA in names, Manifest.permission.RECORD_AUDIO in names, appCapability, location)\n',
    ), (
        '        val names = permissions?.toSet().orEmpty()\n'
        '        if (names.isEmpty() || names.any { it !in CAPTURE_PERMISSIONS }) { callback.reject(); return }\n',
        '        val names = permissions?.toSet().orEmpty()\n'
        '        if (names.isNotEmpty() && names.all { it in CaptureRuntime.LOCATION_PERMISSIONS }) {\n'
        "            // Gecko asks only after this app allowed a location request; that consent is used once,\n"
        "            // for the same live document. Approximate location is enough.\n"
        '            val token = locationToken\n'
        '            locationToken = null\n'
        '            if (token == revision && sessionIsCurrent(session) && isCurrent() && runtime.foreground &&\n'
        '                runtime.granted(CaptureRuntime.LOCATION_PERMISSIONS)) callback.grant() else callback.reject()\n'
        '            return\n'
        '        }\n'
        '        if (names.isEmpty() || names.any { it !in CAPTURE_PERMISSIONS }) { callback.reject(); return }\n',
    ), (
        '    override fun onContentPermissionRequest(session: GeckoSession, perm: ContentPermission): GeckoResult<Int>? =\n'
        '        when (perm.permission) {\n'
        "            // Preserve Gecko's existing autoplay/DRM policy; a permission UI must not break user playback.\n"
        '            PermissionDelegate.PERMISSION_AUTOPLAY_AUDIBLE, PermissionDelegate.PERMISSION_AUTOPLAY_INAUDIBLE,\n'
        '            PermissionDelegate.PERMISSION_MEDIA_KEY_SYSTEM_ACCESS -> null\n'
        '            else -> GeckoResult.fromValue(ContentPermission.VALUE_DENY)\n'
        '        }\n',
        '    override fun onContentPermissionRequest(session: GeckoSession, perm: ContentPermission): GeckoResult<Int>? {\n'
        '        when (perm.permission) {\n'
        "            // Preserve Gecko's existing autoplay/DRM policy; a permission UI must not break user playback.\n"
        '            PermissionDelegate.PERMISSION_AUTOPLAY_AUDIBLE, PermissionDelegate.PERMISSION_AUTOPLAY_INAUDIBLE,\n'
        '            PermissionDelegate.PERMISSION_MEDIA_KEY_SYSTEM_ACCESS -> return null\n'
        '        }\n'
        '        val uri: String = perm.uri ?: ""\n'
        '        val result = GeckoResult<Int>()\n'
        '        val answer = { allowed: Boolean ->\n'
        '            result.complete(if (allowed) ContentPermission.VALUE_ALLOW else ContentPermission.VALUE_DENY)\n'
        '            // BUG-036: Gecko stores the answer next; consent must not outlive this document.\n'
        '            stored?.forgetAfterAnswer(uri, perm.privateMode, perm.permission)\n'
        '        }\n'
        "        // Location only, requested by the top-level document's own origin (the principal's origin\n"
        "        // carries a '^…' attribute suffix in private mode). Other site permissions stay denied.\n"
        '        val requester = PermissionOrigin.parse((perm.thirdPartyOrigin ?: "").substringBefore(\'^\'))\n'
        '        if (perm.permission != PermissionDelegate.PERMISSION_GEOLOCATION || requester == null || requester != PermissionOrigin.parse(uri)) {\n'
        '            answer(false)\n'
        '            return result\n'
        '        }\n'
        '        consent(session, uri, CaptureRuntime.LOCATION_PERMISSIONS, location = true) { allowed ->\n'
        '            if (allowed) { active = true; locationToken = revision }\n'
        '            answer(allowed)\n'
        '        }\n'
        '        return result\n'
        '    }\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [(
        '    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)\n',
        '    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)\n'
        '\n'
        "    /** BUG-036: removes Gecko's stored answers to site-permission requests (see StoredSitePermissions). */\n"
        '    val storedPermissions = com.voidhorizon.browser.permissions.StoredSitePermissions(runtime.storageController)\n'
        '\n'
        '    /** False until stored site-permission answers were removed at startup; navigation waits for it. */\n'
        '    var storedPermissionsCleared: Boolean by mutableStateOf(false)\n'
        '        private set\n',
    ), (
        '    /** Navigation may start: Shield is attached, or the user explicitly chose to continue without it. */\n'
        '    val navigationAllowed: Boolean\n'
        '        get() = shield is ShieldStatus.Active || continueWithoutShield\n',
        '    /**\n'
        '     * Navigation may start: Shield is attached, or the user explicitly chose to continue without it,\n'
        '     * and no stored site-permission answer from an earlier run can grant anything (BUG-036).\n'
        '     */\n'
        '    val navigationAllowed: Boolean\n'
        '        get() = (shield is ShieldStatus.Active || continueWithoutShield) && storedPermissionsCleared\n',
    ), (
        '    private fun installShield() {\n',
        '    private fun clearStoredPermissions() {\n'
        '        storedPermissions.clearAll {\n'
        '            storedPermissionsCleared = true\n'
        '            if (navigationAllowed) notifyReady()\n'
        '        }\n'
        '    }\n'
        '\n'
        '    private fun installShield() {\n',
    ), (
        '            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting).also { it.installShield() }\n',
        '            return BrowserEngine(runtime, debuggable, app, connectControlsForTesting).also {\n'
        '                it.installShield()\n'
        '                it.clearStoredPermissions()\n'
        '            }\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [(
        '    val permissions = com.voidhorizon.browser.permissions.CapturePermissions(engine.captureRuntime).also { controller ->\n',
        '    val permissions = com.voidhorizon.browser.permissions.CapturePermissions(engine.captureRuntime, engine.storedPermissions).also { controller ->\n',
    ), (
        '            hasUserGesture: Boolean,\n'
        '        ) {\n'
        '            if (session === this@BrowserTab.session && url != null) {\n',
        '            hasUserGesture: Boolean,\n'
        '        ) {\n'
        "            // BUG-036: a stored site-permission answer must not decide a later request for this page.\n"
        '            engine.storedPermissions.forget(perms)\n'
        '            if (session === this@BrowserTab.session && url != null) {\n',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/ui/SitePermissions.kt", [(
        '            Text(if (tab.permissions.ask) "Camera and microphone: Ask for this page" else "Camera and microphone: Blocked", modifier = Modifier.testTag("permissions_state"))\n'
        '            Text("Each capture request needs your consent and Android permission. Consent is for this page only; navigation and restart reset it. Other origins and background tabs cannot ask.")\n'
        '            Text("Location and site notifications: Blocked. Screen capture is unsupported.")\n',
        '            Text(if (tab.permissions.ask) "Camera, microphone and location: Ask for this page" else "Camera, microphone and location: Blocked", modifier = Modifier.testTag("permissions_state"))\n'
        '            Text("Each request needs your consent and Android permission. Consent is for this page only; navigation and restart reset it, and nothing is remembered for the site. Frames from other sites and background tabs cannot ask.")\n'
        '            Text("Site notifications: Blocked. Screen capture is unsupported.")\n',
    ), (
        '{ Text(if (tab.permissions.active) "Block and reload (stops this page\'s media)" else "Block") }\n',
        '{ Text(if (tab.permissions.active) "Block and reload (stops this page\'s media and location)" else "Block") }\n',
    ), (
        '    val capability = listOfNotNull("camera".takeIf { request.camera }, "microphone".takeIf { request.microphone }).joinToString(" and ")\n',
        '    val capability = listOfNotNull("camera".takeIf { request.camera }, "microphone".takeIf { request.microphone }, "location".takeIf { request.location }).joinToString(" and ")\n',
    ), (
        '            else "${request.origin}\\n\\nAllow this capture request only. Navigation resets consent.") },\n',
        '            else if (request.location) "${request.origin}\\n\\nShare this device\'s location with this page for this request only. Android may ask next; Approximate is enough. A page that keeps watching your location can do so until you leave it or Block and reload."\n'
        '            else "${request.origin}\\n\\nAllow this capture request only. Navigation resets consent.") },\n',
    )]),
    ("tools/fixtures/capture_permission_server.py", [(
        'PORT = 8715\n',
        'PORT = 8715\n'
        '# kind=location watches the position like a map page and reports only that a fix arrived, never coordinates.\n'
        'LOCATION_JS = ("function capture(){let first=true;watch=navigator.geolocation.watchPosition("\n'
        '               "()=>{if(first){first=false;report(\'location-granted\');}},"\n'
        '               "e=>report(\'location-denied-\'+e.code));}")\n',
    ), (
        '            "<button id=\'go\'>Request capture</button><button id=\'stop\'>Stop capture</button>"\n',
        '            f"<button id=\'go\'>{\'Request location\' if kind == \'location\' else \'Request capture\'}</button><button id=\'stop\'>Stop capture</button>"\n',
    ), (
        '            f"const run={json.dumps(run)};let stream=null;"\n',
        '            f"const run={json.dumps(run)};let stream=null;let watch=null;"\n',
    ), (
        '            "async function capture(){try{"\n'
        '            f"stream=await navigator.mediaDevices.getUserMedia({request});"\n'
        '            "report(\'granted\');stream.getTracks().forEach(t=>t.onended=()=>report(\'ended\'));"\n'
        '            "}catch(e){report(\'denied-\'+e.name);}}"\n'
        '            "go.onclick=capture;stop.onclick=()=>{stream?.getTracks().forEach(t=>t.stop());report(\'stopped\');};"\n',
        '            + (LOCATION_JS if kind == "location" else\n'
        '               "async function capture(){try{"\n'
        '               f"stream=await navigator.mediaDevices.getUserMedia({request});"\n'
        '               "report(\'granted\');stream.getTracks().forEach(t=>t.onended=()=>report(\'ended\'));"\n'
        '               "}catch(e){report(\'denied-\'+e.name);}}") +\n'
        '            "go.onclick=capture;stop.onclick=()=>{stream?.getTracks().forEach(t=>t.stop());"\n'
        '            "if(watch!==null)navigator.geolocation.clearWatch(watch);report(\'stopped\');};"\n',
    )]),
    ("app/src/androidTest/java/com/voidhorizon/browser/CapturePermissionsTest.kt", [(
        '        assertEquals(listOf(false), calls)\n'
        '        tap(420)\n',
        '        assertEquals(listOf(false), calls)\n'
        "        // Location follows the page's Ask setting now; with Ask off it and notifications stay denied.\n"
        '        compose.runOnIdle { tab.permissions.block() }\n'
        '        tap(420)\n',
    )]),
    ("app/src/main/assets/gecko/engine-prefs.json", [(
        '  "prefs": [\n'
        '    {\n'
        '      "name": "browser.safebrowsing.provider.google5.enabled",\n',
        '  "prefs": [\n'
        '    {\n'
        '      "name": "geo.provider.use_mls",\n'
        '      "value": false,\n'
        '      "why": "Location comes only from Android\'s LocationManager (GeckoView AndroidLocationProvider). Keeps Gecko\'s network geolocation provider (a remote location service) off. Default false; pinned so a rename is caught.",\n'
        '      "defined_in": ["toolkit/components/geolocation/GeolocationService.cpp"]\n'
        '    },\n'
        '    {\n'
        '      "name": "geo.provider.testing",\n'
        '      "value": false,\n'
        '      "why": "Test-only switch that replaces the Android provider with Gecko\'s network provider. Default false; pinned.",\n'
        '      "defined_in": ["toolkit/components/geolocation/GeolocationService.cpp"]\n'
        '    },\n'
        '    {\n'
        '      "name": "browser.safebrowsing.provider.google5.enabled",\n',
    )]),
])
