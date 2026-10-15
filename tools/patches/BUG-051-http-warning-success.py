"""A location notification is not proof an error document was replaced successfully."""
from patch_support import apply

OLD_COMMIT = '''                this@BrowserTab.url = if (url == "about:blank") "" else url
                restoringAddress = null
                committedUrl = this@BrowserTab.url
                permissions.committed(committedUrl)
                // BUG-024: the committed top-level address is the visit (Gecko's onVisited was missing for
                // some navigations). Failed loads, downloads, redirect hops and subframes never commit here.
                // No HistoryDelegate/getVisited, so pages cannot probe history through :visited.
                if (!session.settings.usePrivateMode && committedUrl.isNotEmpty() && committedUrl != lastHistoryUrl &&
                    history?.recordVisit(committedUrl) == true
                ) {
                    lastHistoryUrl = committedUrl
                }
                onChanged()'''
NEW_HELPER = '''    private var warningLocation: String? = null

    private fun commitLocation(location: String) {
        url = if (location == "about:blank") "" else location
        restoringAddress = null
        committedUrl = url
        permissions.committed(committedUrl)
        if (!isPrivate && committedUrl.isNotEmpty() && committedUrl != lastHistoryUrl &&
            history?.recordVisit(committedUrl) == true) lastHistoryUrl = committedUrl
        onChanged()
    }

    /** Synthetic fixture diagnostics only; never emits origins, paths or private data. */
    private fun traceHttp(event: String) {
        if (BrowserEngine.httpFixturesForTesting && failedUrl?.contains(".vh-http.invalid:") == true)
            android.util.Log.d("VHHttp", "$event warning=$httpWarning")
    }

    private inner class Navigation : GeckoSession.NavigationDelegate {'''

apply([("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
    ('    private inner class Navigation : GeckoSession.NavigationDelegate {', NEW_HELPER),
    ('''                if (httpWarning) {
                    if (url == failedUrl || url.startsWith("data:") || url.startsWith("about:")) return
                    httpWarning = false // A real document replaced the warning (HTTP after the explicit action).
                }''', '''                if (httpWarning) {
                    if (url.startsWith("http://") || url.startsWith("https://")) warningLocation = url
                    traceHttp("location http=${url.startsWith("http://")} sameFailed=${url == failedUrl}")
                    return
                }'''),
    (OLD_COMMIT, '                commitLocation(url)'),
    ('            httpWarning = page != null\n            if (page != null) {',
     '            httpWarning = page != null\n            warningLocation = null\n            traceHttp("error page=${page != null}")\n            if (page != null) {'),
    ('                if (success && notice is TabNotice.LoadFailed) notice = null',
     '                traceHttp("stop success=$success candidateHttp=${warningLocation?.startsWith("http://") == true}")\n                if (httpWarning && success && warningLocation?.startsWith("http://") == true) {\n                    httpWarning = false\n                    commitLocation(warningLocation!!)\n                    warningLocation = null\n                }\n                if (success && !httpWarning && notice is TabNotice.LoadFailed) notice = null'),
])])
