package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import java.util.UUID
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test
import org.junit.runner.RunWith

/** BUG-108: synthetic marker files in a unique cache folder; never the real run marker. */
@RunWith(AndroidJUnit4::class)
class InterruptedRunMarkerTest {
    private val dir = File(InstrumentationRegistry.getInstrumentation().targetContext.cacheDir, "run-marker-${UUID.randomUUID()}")
    private val file = File(dir, InterruptedRunMarker.NAME)

    @After fun cleanup() { dir.deleteRecursively() }

    @Test fun freshRunRecordsItsStart() {
        assertEquals(5_000L, InterruptedRunMarker.begin(file, 5_000L))
        assertEquals("5000", file.readText())
        assertFalse(File(dir, "${InterruptedRunMarker.NAME}.tmp").exists())
    }

    @Test fun interruptedRunKeepsTheEarlierStart() {
        InterruptedRunMarker.begin(file, 1_000L)
        assertEquals(1_000L, InterruptedRunMarker.begin(file, 9_000L))
        assertEquals("1000", file.readText())
    }

    @Test fun unreadableOrFutureMarkerIsReplaced() {
        dir.mkdirs()
        file.writeText("not a time")
        assertEquals(7_000L, InterruptedRunMarker.begin(file, 7_000L))
        file.writeText("99999")
        assertEquals(8_000L, InterruptedRunMarker.begin(file, 8_000L))
        assertEquals("8000", file.readText())
    }
}
