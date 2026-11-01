"""Verify text zoom changes glyph layout without magnifying the nontext rendering control."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/PageDisplayTest.kt", [
    ('    private fun pinch() {\n', '''    private fun markerHeight(): Int {
        var rows = 0
        compose.waitUntil(15_000) {
            val bitmap = compose.runOnIdle { gecko().capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                rows = (0 until bitmap.height).count { (bitmap.getPixel(bitmap.width / 2, it) and 0xffffff) == 0x0ff09e }
                bitmap.recycle()
                rows > 10
            }
        }
        return rows
    }
    private fun pinch() {
'''),
    ('        val original = height(page)!!\n', '        val original = height(page)!!\n        val marker = markerHeight()\n'),
    ('        assertEquals(original * 1.5f, height(page)!!, 2f)\n',
     '        assertEquals(original * 1.5f, height(page)!!, 2f)\n'
     '        assertEquals("Text zoom must leave the nontext control unchanged", marker.toFloat(), markerHeight().toFloat(), 2f)\n'),
])])
