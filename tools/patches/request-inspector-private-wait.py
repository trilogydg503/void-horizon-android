"""RequestInspectorTest private case: wait for the reload's allowed sub-resources before closing the tab.

The test closed the private tab as soon as the first blocked script was recorded; the reload's allowed image,
frame and XHR could then be cancelled before reaching the fixture server, and the request_inspector audit
(arrivals=1 expected=2 for /ok/photo.gif, /ok/frame.html, /ok/data.json; logs\\refresh-full-3, local) failed.
Test timing only; the app is unchanged. The private case now waits for the same allowed entries the audit
counts."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/RequestInspectorTest.kt", [
        ('''        node("inspector_reload").performClick()
        compose.waitUntil(30_000) { has("blocked", "script", "http · IP address", "third") }
        compose.runOnIdle { owned.removeAt(owned.lastIndex).let { app.tabs().close(it) } }''',
         '''        node("inspector_reload").performClick()
        // Every allowed sub-resource the server audit counts must have been requested before the tab closes.
        compose.waitUntil(30_000) {
            has("blocked", "script", "http · IP address", "third") &&
                has("allowed", "script", "http · IP address", "third") &&
                has("allowed", "image", "http · IP address", "third") &&
                has("allowed", "sub_frame", "http · IP address", "third") &&
                has("allowed", "xmlhttprequest", "http · IP address", "third")
        }
        compose.runOnIdle { owned.removeAt(owned.lastIndex).let { app.tabs().close(it) } }'''),
    ]),
])
