"""Keep the HTTP assertion strict while recording its synthetic actual value."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/HttpExceptionTest.kt", [
        ('        assertTrue(first.url.startsWith("https://two.vh-http.invalid"))\n',
         '        assertTrue("Synthetic redirect target=${first.url} notice=${first.notice} loading=${first.loading}",\n'
         '            first.url.startsWith("https://two.vh-http.invalid"))\n'),
    ]),
])
