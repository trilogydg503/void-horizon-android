"""Bound control initialization so explicit unprotected browsing cannot wait forever.

Adds a guarded debug-only fault-injection factory option for the real phone
regression; normal/release callers always connect controls.
"""
from patch_support import apply

if __name__ == "__main__":
    apply([
        ("tools/shield/src/background.js", [
            ('const configuration = new Promise((resolve, reject) => { initialize = resolve; rejectConfiguration = reject; });',
             '''const configuration = new Promise((resolve, reject) => { initialize = resolve; rejectConfiguration = reject; });
setTimeout(() => {
  if (!initialized) rejectConfiguration(new Error('Shield site controls did not initialize in time'));
}, 15_000);'''),
        ]),
        ("app/src/main/assets/shield/manifest.json", [
            ('"version": "0.3.3"', '"version": "0.3.4"'),
        ]),
        ("app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt", [
            ('    context: Context,\n) {', '    context: Context,\n    private val connectControls: Boolean,\n) {'),
            ('        override fun onConnect(port: WebExtension.Port) {\n            protection.connect(port, ::receive)\n        }',
             '''        override fun onConnect(port: WebExtension.Port) {
            if (connectControls) protection.connect(port, ::receive) else port.disconnect()
        }'''),
            ('"FAILED" -> fail("Shield rules failed to load")',
             '"FAILED" -> fail("Shield could not initialize its rules and site settings")'),
            ('        fun create(context: Context): BrowserEngine {',
             '        fun create(context: Context, connectControlsForTesting: Boolean = true): BrowserEngine {'),
            ('            val debuggable = (app.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE) != 0\n            val settings',
             '            val debuggable = (app.applicationInfo.flags and ApplicationInfo.FLAG_DEBUGGABLE) != 0\n            require(connectControlsForTesting || debuggable) { "Control fault injection is debug-only" }\n            val settings'),
            ('return BrowserEngine(runtime, debuggable, app).also',
             'return BrowserEngine(runtime, debuggable, app, connectControlsForTesting).also'),
        ]),
    ])
