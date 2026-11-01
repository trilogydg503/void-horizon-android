"""Tolerate the engine's transient blank title without weakening final evidence."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/PageDisplayTest.kt", [
    ('    private fun height(tab: BrowserTab) = value(tab, "h")!!.toFloat()\n',
     '    private fun height(tab: BrowserTab) = value(tab, "h")?.toFloatOrNull()\n'),
    ('        val original = height(page)\n', '        val original = height(page)!!\n'),
    ('        compose.waitUntil(20_000) { !page.loading && height(page) > original * 1.4f }\n'
     '        assertEquals(original * 1.5f, height(page), 2f)\n',
     '        compose.waitUntil(20_000) { !page.loading && height(page)?.let { it > original * 1.4f } == true }\n'
     '        assertEquals(original * 1.5f, height(page)!!, 2f)\n'),
    ('        assertEquals(40f, height(normal), 2f)\n        assertEquals(height(normal), height(privatePage), 1f)\n',
     '        assertEquals(40f, height(normal)!!, 2f)\n        assertEquals(height(normal)!!, height(privatePage)!!, 1f)\n'),
    ('        compose.waitUntil(20_000) { !page.loading && value(page, "scale")!!.toFloat() == 1f }\n',
     '        compose.waitUntil(20_000) { !page.loading && value(page, "scale")?.toFloatOrNull() == 1f }\n'),
])])
