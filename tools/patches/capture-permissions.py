"""Attach page-scoped camera/microphone consent before opening every engine session."""
from patch_support import apply

apply([
    ("app/src/main/AndroidManifest.xml", [(
        '    <uses-permission android:name="android.permission.INTERNET" />',
        '    <uses-permission android:name="android.permission.INTERNET" />\n'
        '    <!-- Only explicit, page-scoped camera/microphone consent can request these. -->\n'
        '    <uses-permission android:name="android.permission.CAMERA" />\n'
        '    <uses-permission android:name="android.permission.RECORD_AUDIO" />\n'
        '    <uses-feature android:name="android.hardware.camera" android:required="false" />\n'
        '    <uses-feature android:name="android.hardware.microphone" android:required="false" />',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [(
        '    val protection = ShieldController(context)',
        '    val captureRuntime = com.voidhorizon.browser.permissions.CaptureRuntime(context.applicationContext)\n\n'
        '    val protection = ShieldController(context)',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [(
        '    var session: GeckoSession by mutableStateOf(newSession())',
        '    val permissions = com.voidhorizon.browser.permissions.CapturePermissions(engine.captureRuntime).also { controller ->\n'
        '        controller.sessionIsCurrent = { requested -> open && requested === session }\n'
        '    }\n\n'
        '    var session: GeckoSession by mutableStateOf(newSession())',
    ), (
        '        open = false\n        fullScreen = false',
        '        open = false\n        permissions.invalidate()\n        fullScreen = false',
    ), (
        '        media.release(session)\n        engine.protection.unbind(session)\n        session.close() // BUG-030',
        '        permissions.navigate("")\n        media.release(session)\n        engine.protection.unbind(session)\n        session.close() // BUG-030',
    ), (
        '        s.mediaSessionDelegate = media.delegate',
        '        s.mediaSessionDelegate = media.delegate\n        s.permissionDelegate = permissions',
    ), (
        '                committedUrl = this@BrowserTab.url',
        '                committedUrl = this@BrowserTab.url\n                permissions.committed(committedUrl)',
    ), (
        '                loading = true\n                progress = 0',
        '                permissions.navigate("") // No consent for an uncommitted target or a previous document.\n'
        '                loading = true\n                progress = 0',
    ), (
        '                notice = TabNotice.Crashed',
        '                permissions.navigate("")\n                notice = TabNotice.Crashed',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [(
        '        tabs += tab\n        selected = tab',
        '        tabs += tab\n        selected.permissions.invalidate()\n        selected = tab',
    ), (
        '        if (tab in tabs) {\n            selected = tab',
        '        if (tab in tabs) {\n            if (selected !== tab) selected.permissions.invalidate()\n            selected = tab',
    ), (
        '            history = history,\n        )',
        '            history = history,\n        ).also { tab ->\n'
        '            tab.permissions.isCurrent = { tab.open && tab === selected }\n        }',
    ), (
        '        tabs.add(tabs.indexOf(opener) + 1, tab)\n        selected = tab',
        '        tabs.add(tabs.indexOf(opener) + 1, tab)\n        selected.permissions.invalidate()\n        selected = tab',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [(
        'class MainActivity : ComponentActivity() {',
        'class MainActivity : ComponentActivity() {\n'
        '    private val captureLauncher = registerForActivityResult(\n'
        '        androidx.activity.result.contract.ActivityResultContracts.RequestMultiplePermissions(),\n'
        '    ) { granted ->\n'
        '        (application as VoidHorizonApp).engine().captureRuntime.finish(granted.isNotEmpty() && granted.values.all { it })\n'
        '    }',
    ), (
        '        super.onStart()\n        // Filter lists',
        '        super.onStart()\n'
        '        (application as VoidHorizonApp).engine().captureRuntime.foreground = true\n'
        '        // Filter lists',
    ), (
        '        (application as VoidHorizonApp).tabs().saveSession()\n        super.onStop()',
        '        val app = application as VoidHorizonApp\n'
        '        app.engine().captureRuntime.foreground = false\n'
        '        app.tabs().tabs.forEach { it.permissions.invalidate() }\n'
        '        app.tabs().saveSession()\n        super.onStop()',
    ), (
        '        val engine = app.engine()\n        val tabs = app.tabs()',
        '        val engine = app.engine()\n'
        '        engine.captureRuntime.launch = { captureLauncher.launch(it) }\n'
        '        val tabs = app.tabs()',
    )]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [(
        '    DownloadPrompt(downloads)',
        '    DownloadPrompt(downloads)\n    CapturePermissionPrompt(tab)',
    ), (
        '                if (tab.loading) {',
        '                SitePermissionsButton(tab)\n                if (tab.loading) {',
    )]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FoundationLaunchTest.kt", [(
        '            "android.permission.INTERNET",',
        '            "android.permission.INTERNET",\n'
        '            "android.permission.CAMERA",\n'
        '            "android.permission.RECORD_AUDIO",',
    ), (
        '        // three are merged from GeckoView. All are normal install-time permissions (no prompt).',
        '        // three are merged from GeckoView. Camera/microphone are runtime permissions;\n'
        '        // only explicit per-page consent opens their Android prompts.',
    )]),
])
