"""An error document is not a new visit; late page-start callbacks cannot dismiss its state."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('                if (httpWarning || url.startsWith("data:")) return',
     '                if (httpWarning) {\n                    if (!url.startsWith("http://") || HttpErrorPage.origin(url) != HttpErrorPage.origin(failedUrl)) return\n                    httpWarning = false // The explicit engine action committed the HTTP document.\n                }\n                if (url.startsWith("data:")) return'),
    ('                NavigationPolicy.Decision.Allow -> {\n                    if (PrivateTransport.blocked(request.uri, isPrivate)) {',
     '                NavigationPolicy.Decision.Allow -> {\n                    if (request.uri.startsWith("http://") || request.uri.startsWith("https://")) httpWarning = false\n                    if (PrivateTransport.blocked(request.uri, isPrivate)) {'),
    ('                if (!url.startsWith("data:")) httpWarning = false\n                permissions.navigate("") // No consent for an uncommitted target',
     '                permissions.navigate("") // No consent for an uncommitted target'),
])])
