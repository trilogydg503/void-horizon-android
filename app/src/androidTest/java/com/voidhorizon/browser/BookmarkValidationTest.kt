package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.profile.BookmarkStore
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class BookmarkValidationTest {
    @Test fun malformedStoredRecordsAreIgnoredWithoutOverwritingTheOriginal() {
        val dir = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir,
            "bookmark-validation-test-${System.nanoTime()}").apply { mkdirs() }
        try {
            val original = """{"version":1,"bookmarks":[{"id":"valid","url":"https://example.com/","title":"Valid","added":1},{"id":"invalid","url":"https://bad host/","title":"Invalid","added":2},{"id":"encoded","url":"https://abc%2eonion/","title":"Encoded","added":3}]}"""
            val file = File(dir, BookmarkStore.FILE).apply { writeText(original) }
            val store = BookmarkStore(dir)
            assertEquals(listOf("valid"), store.bookmarks.map { it.id })
            assertEquals(original, file.readText())
            assertNull(store.add("https://bad host/", "Invalid"))
            assertNull(store.add("https://abc%2ei2p/", "Separate network"))
            assertEquals(1, store.bookmarks.size)
        } finally { dir.deleteRecursively() }
    }
}
