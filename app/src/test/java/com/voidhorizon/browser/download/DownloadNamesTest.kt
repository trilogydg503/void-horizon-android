package com.voidhorizon.browser.download

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DownloadNamesTest {

    @Test
    fun contentDispositionWinsAndFilenameStarIsPreferred() {
        assertEquals("report.txt", DownloadNames.fileName("attachment; filename=\"report.txt\"", "https://e.com/x", "text/plain"))
        assertEquals("résumé 2026.pdf", DownloadNames.fileName(
            "attachment; filename=\"fallback.pdf\"; filename*=UTF-8''r%C3%A9sum%C3%A9%202026.pdf", "https://e.com/x", null))
        assertEquals("plain.zip", DownloadNames.fileName("attachment; filename=plain.zip", "https://e.com/x", null))
    }

    @Test
    fun urlPathIsTheFallbackAndMimeSuppliesAMissingExtension() {
        assertEquals("song 1.mp3", DownloadNames.fileName(null, "https://e.com/a/song%201.mp3?x=1", null))
        assertEquals("data.json", DownloadNames.fileName(null, "https://e.com/data", "application/json") { if (it == "application/json") "json" else null })
        assertEquals("download", DownloadNames.fileName(null, "https://e.com/", null))
    }

    @Test
    fun hostileNamesLosePathsControlsAndReservedCharacters() {
        assertEquals("passwd.txt", DownloadNames.sanitize("../../etc/pass\u0000wd.txt"))
        assertEquals("evil.exe", DownloadNames.sanitize("C:\\Windows\\evil.exe"))
        assertEquals("a b c.txt", DownloadNames.sanitize("a<>:\"|?*\tb\n c.txt"))
        assertEquals("gnp.apk", DownloadNames.sanitize(Char(0x202E) + "gnp.apk")) // right-to-left override removed
        assertEquals("ab.txt", DownloadNames.sanitize("a" + Char(0x200B) + "b.txt")) // zero-width space removed
        assertEquals("hidden", DownloadNames.sanitize("...hidden..."))
        assertEquals("download", DownloadNames.sanitize("   ...   "))
        val long = DownloadNames.sanitize("x".repeat(500) + ".tar.gz")
        assertEquals(DownloadNames.MAX_NAME, long.length)
        assertTrue(long.endsWith(".gz"))
    }

    @Test
    fun appPackagesAndExecutablesAreRisky() {
        assertTrue(DownloadNames.risky("tool.apk", null))
        assertTrue(DownloadNames.risky("setup.EXE", null))
        assertTrue(DownloadNames.risky("file", "application/vnd.android.package-archive"))
        assertFalse(DownloadNames.risky("photo.jpg", "image/jpeg"))
        assertFalse(DownloadNames.risky("notes.txt", "text/plain"))
    }

    @Test
    fun mimeDropsParameters() {
        assertEquals("text/plain", DownloadNames.mime("Text/Plain; charset=utf-8"))
        assertNull(DownloadNames.mime(" "))
        assertNull(DownloadNames.mime("garbage"))
    }
}
