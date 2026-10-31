package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** No Activity/engine: also usable with the bookmark-only listener by the host safety probe. */
@RunWith(AndroidJUnit4::class)
class BookmarkGuardLifecycleTest {
    @Test fun verifiedOwnerCopyExistsBeforeTestsExecute() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        assertTrue(OwnerCopies.file(context, OwnerCopies.BOOKMARKS).isFile)
        if (InstrumentationRegistry.getArguments().getString("vhBookmarkLifecycleProbe") == "true") {
            assertFalse(File(context.filesDir, "profile/bookmarks.json").exists())
            assertFalse(File(context.filesDir, "profile/bookmarks-v1-backup.json").exists())
        }
    }
}
