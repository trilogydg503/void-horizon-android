package com.voidhorizon.browser

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File

/** No owner preferences: tests own only this synthetic file and preferences namespace. */
@RunWith(AndroidJUnit4::class)
class FilterChoiceGuardTest {
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val prefs get() = context.getSharedPreferences("vh-test-filter-choice", Context.MODE_PRIVATE)
    private val backup get() = File(context.cacheDir, "vh-test-filter-choice.json")
    private fun guard() = FilterChoiceGuard(prefs, backup)
    @Before fun prepare() { check(prefs.edit().clear().commit()); backup.delete() }
    @After fun clean() { prefs.edit().clear().commit(); backup.delete() }

    @Test fun absentKeysAreRestoredAsAbsent() {
        val guard = guard()
        guard.snapshot()
        assertFalse(prefs.getBoolean("strict", true))
        prefs.edit().putString("listSelection", "test").commit()
        guard.restore()
        assertFalse(prefs.contains("strict"))
        assertFalse(prefs.contains("listSelection"))
        assertFalse(backup.exists())
    }

    @Test fun strictAndPartialChoiceAreRestoredExactly() {
        prefs.edit().putBoolean("strict", true).putString("listSelection", "synthetic exact original").commit()
        val guard = guard()
        guard.snapshot()
        assertFalse(prefs.getBoolean("strict", true))
        assertFalse(prefs.contains("listSelection"))
        guard.restore()
        assertTrue(prefs.getBoolean("strict", false))
        assertEquals("synthetic exact original", prefs.getString("listSelection", null))
    }

    @Test fun interruptedRunRecoversItsOriginalChoice() {
        prefs.edit().putBoolean("strict", true).putString("listSelection", "original").commit()
        guard().snapshot() // interrupted: no restore; the next run must use this copy
        val next = guard()
        next.snapshot()
        next.restore()
        assertTrue(prefs.getBoolean("strict", false))
        assertEquals("original", prefs.getString("listSelection", null))
        assertFalse(backup.exists())
    }

    @Test fun corruptRecoveryIsRetainedAndPreferencesStayUntouched() {
        prefs.edit().putBoolean("strict", true).commit()
        backup.writeText("{\"data\":\"{}\",\"sha256\":\"wrong\"}")
        assertThrows(IllegalStateException::class.java) { guard().snapshot() }
        assertTrue(prefs.getBoolean("strict", false))
        assertTrue(backup.exists())
    }
}
