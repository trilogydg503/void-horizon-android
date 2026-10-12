"""BUG-015: failed top-level loads show a trusted notice with Retry instead of a blank page.

GeckoView's default onLoadError returns null, which halts the load and shows
nothing. The tab now records the failure (mapped by the new LoadFailure.kt)
and the notice card explains it. Certificate and HTTPS-only failures get no
bypass; Retry re-requests the failed web address through the normal Shield gate.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
STRINGS = "app/src/main/res/values/strings.xml"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("import org.mozilla.geckoview.GeckoSessionSettings\n",
             "import org.mozilla.geckoview.GeckoSessionSettings\nimport org.mozilla.geckoview.WebRequestError\n"),
            ("    data object Crashed : TabNotice\n}",
             "    data object Crashed : TabNotice\n    data class LoadFailed(val kind: LoadFailure, val code: Int) : TabNotice\n}"),
            ("    private var lastRequestedUrl: String? = null\n",
             "    private var lastRequestedUrl: String? = null\n\n"
             "    /** The top-level address whose load failed (BUG-015); Retry requests it again through [load]. */\n"
             "    private var failedUrl: String? = null\n"),
            ("""    fun reload() {
        if (notice == TabNotice.Crashed) {
            recoverFromCrash()
        } else {
            session.reload()
        }
    }
""",
             """    fun reload() {
        when {
            notice == TabNotice.Crashed -> recoverFromCrash()
            notice is TabNotice.LoadFailed -> retryFailedLoad()
            else -> session.reload()
        }
    }

    /** BUG-015: Retry after a failed load requests the failed address again; never a bypass. */
    private fun retryFailedLoad() {
        val target = failedUrl
        notice = null
        if (target != null && LoadFailure.retryable(target)) load(target) else session.reload()
    }
"""),
            ("""            return null
        }
    }

    private inner class Progress""",
             """            return null
        }

        override fun onLoadError(session: GeckoSession, uri: String?, error: WebRequestError): GeckoResult<String>? {
            if (session === this@BrowserTab.session) {
                loading = false
                failedUrl = uri
                notice = TabNotice.LoadFailed(LoadFailure.from(error.code, error.category), error.code)
            }
            // BUG-015: halt and explain in trusted UI; no engine error page, no certificate/HTTPS-only bypass.
            return null
        }
    }

    private inner class Progress"""),
            ("""                loading = false
                progress = 100
            }""",
             """                loading = false
                progress = 100
                if (success && notice is TabNotice.LoadFailed) notice = null
            }"""),
        ]),
        (SCREEN, [
            ("import com.voidhorizon.browser.browser.BrowserTab\n",
             "import com.voidhorizon.browser.browser.BrowserTab\nimport com.voidhorizon.browser.browser.LoadFailure\n"),
            ("        TabNotice.Crashed -> stringResource(R.string.notice_crashed)\n    }",
             """        TabNotice.Crashed -> stringResource(R.string.notice_crashed)
        is TabNotice.LoadFailed -> when (notice.kind) {
            LoadFailure.OFFLINE -> stringResource(R.string.notice_load_offline)
            LoadFailure.UNKNOWN_HOST -> stringResource(R.string.notice_load_unknown_host)
            LoadFailure.CONNECTION -> stringResource(R.string.notice_load_connection)
            LoadFailure.INSECURE_CONNECTION -> stringResource(R.string.notice_load_insecure)
            LoadFailure.NO_SECURE_VERSION -> stringResource(R.string.notice_load_no_https)
            LoadFailure.REDIRECT_LOOP -> stringResource(R.string.notice_load_redirect_loop)
            LoadFailure.OTHER -> stringResource(R.string.notice_load_other, notice.code)
        }
    }"""),
            ("""                if (notice == TabNotice.Crashed) {
                    TextButton(onClick = onReload) { Text(stringResource(R.string.cd_reload)) }
                }
""",
             """                if (notice == TabNotice.Crashed) {
                    TextButton(onClick = onReload) { Text(stringResource(R.string.cd_reload)) }
                }
                if (notice is TabNotice.LoadFailed) {
                    TextButton(onClick = onReload, modifier = Modifier.testTag("notice_retry")) {
                        Text(stringResource(R.string.notice_retry))
                    }
                }
"""),
        ]),
        (STRINGS, [
            ("    <string name=\"notice_dismiss\">Dismiss</string>\n",
             "    <string name=\"notice_dismiss\">Dismiss</string>\n"
             "    <string name=\"notice_retry\">Retry</string>\n"
             "    <string name=\"notice_load_offline\">No internet connection, so this page didn\\'t load. Tap Retry when you\\'re back online.</string>\n"
             "    <string name=\"notice_load_unknown_host\">This site\\'s address couldn\\'t be found. Check the spelling, then tap Retry.</string>\n"
             "    <string name=\"notice_load_connection\">The site didn\\'t respond or refused the connection. Tap Retry to try again.</string>\n"
             "    <string name=\"notice_load_insecure\">This site\\'s secure connection can\\'t be trusted (certificate or encryption problem), so VOID HORIZON didn\\'t load it. There is no option to continue anyway.</string>\n"
             "    <string name=\"notice_load_no_https\">This site doesn\\'t offer a secure (HTTPS) connection, so VOID HORIZON didn\\'t load it. Opening insecure HTTP sites isn\\'t available.</string>\n"
             "    <string name=\"notice_load_redirect_loop\">This site keeps redirecting and never finishes loading.</string>\n"
             "    <string name=\"notice_load_other\">This page couldn\\'t load (engine error %1$d).</string>\n"),
        ]),
    ])
