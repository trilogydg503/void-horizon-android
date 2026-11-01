"""Await the asynchronous viewer, rather than querying at its first location event."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/PdfViewerTest.kt", [
        ('''        assertTrue("Pinned engine must identify the native PDF.js document",
            compose.runOnIdle { tab.session.isPdfJs() }.poll(10_000) == true)
''', '''        try {
            compose.waitUntil(20_000) {
                compose.runOnIdle { tab.session.isPdfJs() }.poll(2_000) == true
            }
        } catch (error: Throwable) {
            throw AssertionError("PDF fixture state: url=${tab.url} title=${tab.title} notice=${tab.notice} " +
                "pending=${app.downloads().pending?.mime}", error)
        } finally {
            FailureCapture.capture("pdf-probe", compose, compose.activity)
        }
'''),
    ]),
])
