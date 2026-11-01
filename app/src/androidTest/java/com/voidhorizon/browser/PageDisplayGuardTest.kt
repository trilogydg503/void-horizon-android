package com.voidhorizon.browser

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.PageDisplaySettings
import org.junit.After
import org.junit.Before
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

@RunWith(AndroidJUnit4::class)
class PageDisplayGuardTest {
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val prefs get() = context.getSharedPreferences("vh-test-page-display", Context.MODE_PRIVATE)
    private val backup get() = File(context.cacheDir, "vh-test-page-display.json")
    private fun guard() = PageDisplayChoiceGuard(prefs, backup)
    @Before fun before() { check(prefs.edit().clear().commit()); backup.delete() }
    @After fun after() { prefs.edit().clear().commit(); backup.delete() }

    @Test fun absentKeysAndUnrelatedValuesSurvive() {
        prefs.edit().putString("other", "keep").commit()
        val guard = guard(); guard.snapshot()
        prefs.edit().putString(PageDisplaySettings.TEXT_SIZE, "LARGE").putBoolean(PageDisplaySettings.FORCE_ZOOM, true).commit()
        guard.restore()
        assertEquals(mapOf("other" to "keep"), prefs.all)
        assertFalse(backup.exists())
    }
    @Test fun interruptedRunRecoversExactChoices() {
        prefs.edit().putString(PageDisplaySettings.TEXT_SIZE, "LARGEST").putBoolean(PageDisplaySettings.FORCE_ZOOM, false).commit()
        val before = prefs.all.toMap()
        guard().snapshot()
        val next = guard(); next.snapshot(); next.restore()
        assertEquals(before, prefs.all)
    }
    @Test fun corruptCopyIsRefusedBeforePreferencesChange() {
        prefs.edit().putString(PageDisplaySettings.TEXT_SIZE, "NORMAL").commit()
        backup.writeText("incomplete")
        assertThrows(Exception::class.java) { guard().snapshot() }
        assertEquals("NORMAL", prefs.getString(PageDisplaySettings.TEXT_SIZE, null))
        assertEquals("incomplete", backup.readText())
    }
}
