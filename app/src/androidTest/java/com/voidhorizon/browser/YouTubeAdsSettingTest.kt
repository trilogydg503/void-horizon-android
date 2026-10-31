package com.voidhorizon.browser

import android.content.Context
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.shield.FilterLists
import com.voidhorizon.browser.shield.FilterUpdateRules
import org.json.JSONArray
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.security.MessageDigest

/** YouTube Y2, pure (on the phone for the real org.json): report decoding and the run guard's YouTube key. */
@RunWith(AndroidJUnit4::class)
class YouTubeAdsSettingTest {
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val prefs get() = context.getSharedPreferences("vh-test-youtube-ads", Context.MODE_PRIVATE)
    private val backup get() = File(context.cacheDir, "vh-test-youtube-ads.json")
    @Before fun prepare() { check(prefs.edit().clear().commit()); backup.delete() }
    @After fun clean() { prefs.edit().clear().commit(); backup.delete() }

    private fun report() = JSONObject()
        .put("source", "bundled").put("channel", "bundled")
        .put("lists", JSONArray().put(JSONObject().put("title", "EasyList").put("version", "202610230305")))
        .put("appliedAt", 1L).put("listsTime", 1L).put("expiresMs", 4 * FilterUpdateRules.DAY).put("ruleCount", 10)
        .put("fallback", JSONObject.NULL)

    @Test fun reportsDecodeTheSettingAndOlderReportsMeanOn() {
        assertTrue(FilterLists.decode(report())!!.youtubeAds)
        assertTrue(FilterLists.decode(report().put("youtubeAds", true))!!.youtubeAds)
        assertFalse(FilterLists.decode(report().put("youtubeAds", false))!!.youtubeAds)
        for (bad in listOf<Any>("false", 0, JSONObject.NULL, JSONObject())) {
            assertNull(bad.toString(), FilterLists.decode(report().put("youtubeAds", bad)))
        }
    }

    @Test fun guardRestoresTheOwnersOffChoiceAndAppliesTheDefaultForTheRun() {
        prefs.edit().putBoolean("youtubeAds", false).commit()
        val guard = FilterChoiceGuard(prefs, backup)
        guard.snapshot()
        assertFalse(prefs.contains("youtubeAds"))
        prefs.edit().putBoolean("youtubeAds", true).commit()
        guard.restore()
        assertFalse(prefs.getBoolean("youtubeAds", true))
        assertFalse(backup.exists())
    }

    @Test fun guardRestoresAnAbsentKeyAsAbsent() {
        val guard = FilterChoiceGuard(prefs, backup)
        guard.snapshot()
        prefs.edit().putBoolean("youtubeAds", false).commit()
        guard.restore()
        assertFalse(prefs.contains("youtubeAds"))
    }

    @Test fun recoveryCopyFromBeforeTheSettingIsReadAsAbsent() {
        val data = JSONObject().put("hasStrict", true).put("strict", true).put("hasSelection", false).put("selection", "").toString()
        val sha = MessageDigest.getInstance("SHA-256").digest(data.toByteArray(Charsets.UTF_8)).joinToString("") { "%02x".format(it) }
        backup.writeText(JSONObject().put("data", data).put("sha256", sha).toString())
        prefs.edit().putBoolean("youtubeAds", false).commit()
        val guard = FilterChoiceGuard(prefs, backup)
        guard.snapshot()
        guard.restore()
        assertTrue(prefs.getBoolean("strict", false))
        assertFalse(prefs.contains("youtubeAds"))
        assertEquals(false, backup.exists())
    }
}
