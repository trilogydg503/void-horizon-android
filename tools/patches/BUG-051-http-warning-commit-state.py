"""Do not let repeated load-request callbacks clear the error document either.

Keep the warning until a different committed URI, or a trusted app navigation.
The engine's explicit action changes the failed HTTPS URI to HTTP on this release.
"""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('                if (httpWarning) {\n                    if (!url.startsWith("http://") || HttpErrorPage.origin(url) != HttpErrorPage.origin(failedUrl)) return\n                    httpWarning = false // The explicit engine action committed the HTTP document.\n                }',
     '                if (httpWarning) {\n                    if (url == failedUrl || url.startsWith("data:") || url.startsWith("about:")) return\n                    httpWarning = false // A real document replaced the warning (HTTP after the explicit action).\n                }'),
    ('                    if (request.uri.startsWith("http://") || request.uri.startsWith("https://")) httpWarning = false\n                    if (PrivateTransport.blocked(request.uri, isPrivate)) {',
     '                    if (PrivateTransport.blocked(request.uri, isPrivate)) {'),
    ('    fun goBack() { permissions.navigate(""); session.goBack() }\n    fun goForward() { permissions.navigate(""); session.goForward() }',
     '    fun goBack() { httpWarning = false; permissions.navigate(""); session.goBack() }\n    fun goForward() { httpWarning = false; permissions.navigate(""); session.goForward() }'),
])])
