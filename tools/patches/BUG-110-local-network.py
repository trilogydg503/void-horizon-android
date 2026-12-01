"""BUG-110: routers and other local-network pages never load (engine error 195).

Android 17 blocks the app's local-network traffic until the user grants Nearby devices
(ACCESS_LOCAL_NETWORK). A local-network failure now explains this and offers Allow, which opens
Android's prompt and retries the failed address once granted. Like desktop BUG-136, a local
address that refuses HTTPS offers Open over HTTP in normal tabs; certificate errors and public
sites never do. New files (LocalNetwork.kt, LocalNetworkTest.kt) are written separately."""
from patch_support import apply

apply([
    ("app/src/main/AndroidManifest.xml", [
        ('''    <uses-permission android:name="android.permission.INTERNET" />
''', '''    <uses-permission android:name="android.permission.INTERNET" />
    <!-- BUG-110: Android 17 blocks local-network traffic (routers, NAS) without it. Requested only
         after a local-network load fails and the user taps Allow. -->
    <uses-permission android:name="android.permission.ACCESS_LOCAL_NETWORK" />
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/LoadFailure.kt", [
        ('''    REDIRECT_LOOP,
    OTHER,''', '''    REDIRECT_LOOP,
    /** BUG-110: Android or the engine blocked a local-network address (router, NAS). */
    LOCAL_NETWORK,
    OTHER,'''),
        ('''            WebRequestError.ERROR_REDIRECT_LOOP -> REDIRECT_LOOP
''', '''            WebRequestError.ERROR_REDIRECT_LOOP -> REDIRECT_LOOP
            WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED -> LOCAL_NETWORK
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''    data class LoadFailed(val kind: LoadFailure, val code: Int) : TabNotice
''', '''    /**
     * [httpFallback]: BUG-110, the `http:` address offered after a local device refused HTTPS (normal
     * tabs only). [localNetwork]: Android's permission state behind a [LoadFailure.LOCAL_NETWORK] failure.
     */
    data class LoadFailed(
        val kind: LoadFailure,
        val code: Int,
        val httpFallback: String? = null,
        val localNetwork: LocalNetworkAccess? = null,
    ) : TabNotice
'''),
        ('''        if (target != null && LoadFailure.retryable(target)) load(target) else session.reload()
    }
''', '''        if (target != null && LoadFailure.retryable(target)) load(target) else session.reload()
    }

    /** BUG-110: the Android permission state behind a local-network failure. */
    private fun localNetworkAccess(): LocalNetworkAccess =
        if (LocalNetwork.permissionMissing(android.os.Build.VERSION.SDK_INT,
                engine.captureRuntime.granted(setOf(LocalNetwork.PERMISSION)))) LocalNetworkAccess.MISSING
        else LocalNetworkAccess.GRANTED

    /** BUG-110: Allow opens Android's Nearby devices prompt; once granted, the failed address loads again. */
    fun allowLocalNetwork() {
        val failed = notice as? TabNotice.LoadFailed ?: return
        if (failed.localNetwork != LocalNetworkAccess.MISSING) return
        engine.captureRuntime.request(setOf(LocalNetwork.PERMISSION)) { granted ->
            if (!open || notice !== failed) return@request
            if (granted) retryFailedLoad() else notice = failed.copy(localNetwork = LocalNetworkAccess.REFUSED)
        }
    }

    /** BUG-110: loads the tab's own stored HTTP offer after a tap; the UI never supplies the address. */
    fun openOverHttp() {
        val target = (notice as? TabNotice.LoadFailed)?.httpFallback ?: return
        if (isPrivate) return
        url = target
        load(target)
    }
'''),
        ('''            notice = if (isPrivate && privateHttpFailure(uri, kind)) TabNotice.PrivateHttpBlocked
                else TabNotice.LoadFailed(kind, error.code)
''', '''            notice = if (isPrivate && privateHttpFailure(uri, kind)) TabNotice.PrivateHttpBlocked
                else TabNotice.LoadFailed(kind, error.code,
                    // BUG-110: private tabs never fall back to HTTP.
                    httpFallback = if (isPrivate) null else LocalNetwork.httpFallback(uri, error.code),
                    localNetwork = if (kind == LoadFailure.LOCAL_NETWORK) localNetworkAccess() else null)
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''import com.voidhorizon.browser.browser.LoadFailure
''', '''import com.voidhorizon.browser.browser.LoadFailure
import com.voidhorizon.browser.browser.LocalNetworkAccess
'''),
        ('''                                NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit,
                                    onSwitch = { target -> tab.dismissNotice(); tabs.select(target) })''',
         '''                                NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload, onOpenShared = tab::submit,
                                    onSwitch = { target -> tab.dismissNotice(); tabs.select(target) },
                                    onOpenHttp = tab::openOverHttp, onAllowLocalNetwork = tab::allowLocalNetwork)'''),
        ('''    onSwitch: (BrowserTab) -> Unit,
) {
    val message = when (notice) {''', '''    onSwitch: (BrowserTab) -> Unit,
    onOpenHttp: () -> Unit = {},
    onAllowLocalNetwork: () -> Unit = {},
) {
    val appName = stringResource(R.string.app_name)
    val message = when (notice) {'''),
        ('''        is TabNotice.LoadFailed -> when (notice.kind) {''',
         '''        is TabNotice.LoadFailed -> if (notice.httpFallback != null) stringResource(R.string.notice_local_http) else when (notice.kind) {'''),
        ('''            LoadFailure.REDIRECT_LOOP -> stringResource(R.string.notice_load_redirect_loop)
            LoadFailure.OTHER -> stringResource(R.string.notice_load_other, notice.code)''',
         '''            LoadFailure.REDIRECT_LOOP -> stringResource(R.string.notice_load_redirect_loop)
            LoadFailure.LOCAL_NETWORK -> when (notice.localNetwork) {
                LocalNetworkAccess.MISSING -> stringResource(R.string.notice_local_network_missing, appName)
                LocalNetworkAccess.REFUSED -> stringResource(R.string.notice_local_network_refused, appName)
                else -> stringResource(R.string.notice_local_network_blocked, notice.code)
            }
            LoadFailure.OTHER -> stringResource(R.string.notice_load_other, notice.code)'''),
        ('''            Text(message, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurface)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {''',
         '''            Text(message, style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurface)
            // BUG-110: up to three actions; they wrap instead of clipping at large font sizes.
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {'''),
        ('''                if (notice is TabNotice.LoadFailed) {
                    TextButton(onClick = onReload, modifier = Modifier.testTag("notice_retry")) {''',
         '''                if (notice is TabNotice.LoadFailed && notice.httpFallback != null) {
                    TextButton(onClick = onOpenHttp, modifier = Modifier.testTag("notice_open_http")) {
                        Text(stringResource(R.string.notice_open_http))
                    }
                }
                if (notice is TabNotice.LoadFailed && notice.localNetwork == LocalNetworkAccess.MISSING) {
                    TextButton(onClick = onAllowLocalNetwork, modifier = Modifier.testTag("notice_allow_local_network")) {
                        Text(stringResource(R.string.notice_allow_local_network))
                    }
                }
                if (notice is TabNotice.LoadFailed) {
                    TextButton(onClick = onReload, modifier = Modifier.testTag("notice_retry")) {'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="notice_load_other">This page couldn\\'t load (engine error %1$d).</string>
''', '''    <string name="notice_load_other">This page couldn\\'t load (engine error %1$d).</string>
    <string name="notice_local_http">This device on your local network didn\\'t answer over HTTPS. Many routers only use HTTP, which is not encrypted: someone on your network could read what you send. Horizon Shield stays on.</string>
    <string name="notice_open_http">Open over HTTP</string>
    <string name="notice_local_network_missing">Android blocks %1$s from reaching devices on your local network, such as your router. Tap Allow, then allow Nearby devices in Android\\'s prompt.</string>
    <string name="notice_local_network_refused">Android didn\\'t allow access to devices on your local network. You can allow it in Android Settings › Apps › %1$s › Permissions › Nearby devices.</string>
    <string name="notice_local_network_blocked">The browser engine blocked this local network address (engine error %1$d).</string>
    <string name="notice_allow_local_network">Allow</string>
'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/LoadFailureTest.kt", [
        ('''        assertEquals(LoadFailure.OTHER, kind(WebRequestError.ERROR_PORT_BLOCKED, WebRequestError.ERROR_CATEGORY_NETWORK))
    }
''', '''        assertEquals(LoadFailure.OTHER, kind(WebRequestError.ERROR_PORT_BLOCKED, WebRequestError.ERROR_CATEGORY_NETWORK))
    }

    @Test
    fun bug110LocalNetworkDenialIsItsOwnKind() {
        assertEquals(195, WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED)
        assertEquals(LoadFailure.LOCAL_NETWORK,
            kind(WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED, WebRequestError.ERROR_CATEGORY_NETWORK))
    }
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FoundationLaunchTest.kt", [
        ('''            "android.permission.INTERNET",
            "android.permission.CAMERA",''', '''            "android.permission.INTERNET",
            // BUG-110: Android 17 runtime permission (Nearby devices), asked only after a tap on Allow.
            "android.permission.ACCESS_LOCAL_NETWORK",
            "android.permission.CAMERA",'''),
    ]),
    ("tools/release/audit_release.py", [
        ('''    "INTERNET", "CAMERA", "RECORD_AUDIO",''', '''    "INTERNET", "ACCESS_LOCAL_NETWORK", "CAMERA", "RECORD_AUDIO",'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/LoadErrorTest.kt", [
        ('''        assertEquals("http://localhost:8719/bug015", app.tab().url)
        compose.runOnIdle { app.tab().dismissNotice() }
    }
''', '''        assertEquals("http://localhost:8719/bug015", app.tab().url)
        compose.runOnIdle { app.tab().dismissNotice() }
    }

    /**
     * BUG-110 (desktop BUG-136): a local address that refuses HTTPS offers Open over HTTP, which loads
     * the same address over HTTP; that refusal ends with the plain error and no second offer.
     */
    @Test
    fun bug110RefusedLocalHttpsOffersHttpOnceAndHttpFailureEndsPlain() {
        compose.waitUntil(timeoutMillis = 30_000) { app.engine().shield is ShieldStatus.Active }
        compose.runOnIdle { app.tab().submit("https://localhost:8719/bug110?x=1") }
        val offered = awaitFailure()
        assertEquals("http://localhost:8719/bug110?x=1", offered.httpFallback)
        compose.onNodeWithTag("notice_open_http").assertIsDisplayed().performClick()
        compose.waitUntil(timeoutMillis = 20_000) {
            (app.tab().notice as? TabNotice.LoadFailed)?.let { it !== offered } == true
        }
        val plain = app.tab().notice as TabNotice.LoadFailed
        assertEquals(LoadFailure.CONNECTION, plain.kind)
        assertNull(plain.httpFallback)
        assertEquals("http://localhost:8719/bug110?x=1", app.tab().url)
        compose.onNodeWithTag("notice_open_http").assertDoesNotExist()
        compose.runOnIdle { app.tab().dismissNotice() }
    }
'''),
        ('''import org.junit.Assert.assertEquals
''', '''import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
'''),
    ]),
])
