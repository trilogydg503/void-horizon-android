"""Release the Activity-owned system-dialog launcher on destruction."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [(
    '    override fun onCreate(savedInstanceState: Bundle?) {',
    '    override fun onDestroy() {\n'
    '        val app = application as VoidHorizonApp\n'
    '        app.engine().captureRuntime.launch = null\n'
    '        app.engine().captureRuntime.finish(false)\n'
    '        app.tabs().tabs.forEach { it.permissions.invalidate() }\n'
    '        super.onDestroy()\n'
    '    }\n\n'
    '    override fun onCreate(savedInstanceState: Bundle?) {',
)])])
