"""Wait for the complete redirect-error state on the UI thread, retaining strict checks."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/HttpExceptionTest.kt", [
        ('''        compose.waitUntil(25_000) { first.httpWarning && first.notice is TabNotice.LoadFailed }
        assertTrue("Synthetic redirect target=${first.url} notice=${first.notice} loading=${first.loading}",
            first.url.startsWith("https://two.vh-http.invalid"))
''', '''        val redirected = "https://two.vh-http.invalid:8716/page?run=httpredirect"
        // onLoadError publishes notice, warning and finally the failed URL. Read after
        // that UI callback completes, and await the target as well as its failure flags.
        compose.waitUntil(25_000) {
            compose.runOnIdle {
                first.httpWarning && first.notice is TabNotice.LoadFailed && first.url == redirected
            }
        }
        compose.runOnIdle {
            assertEquals("Synthetic redirect target", redirected, first.url)
            assertEquals(LoadFailure.NO_SECURE_VERSION, (first.notice as TabNotice.LoadFailed).kind)
        }
'''),
    ]),
])
