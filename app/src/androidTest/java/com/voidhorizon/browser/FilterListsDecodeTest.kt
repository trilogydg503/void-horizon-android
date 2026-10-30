package com.voidhorizon.browser

import androidx.test.ext.junit.runners.AndroidJUnit4
import com.voidhorizon.browser.shield.FilterLists
import com.voidhorizon.browser.shield.FilterUpdateRules
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Test
import org.junit.runner.RunWith

/** Slice 7a (pure; on the phone for the real org.json): the "previous" choice for "Use previous lists". */
@RunWith(AndroidJUnit4::class)
class FilterListsDecodeTest {
    private fun lists(vararg versions: Pair<String, String>) =
        JSONArray(versions.map { (title, version) -> JSONObject().put("title", title).put("version", version) })

    private fun report(previous: Any?) = JSONObject()
        .put("source", "updated").put("channel", "live")
        .put("lists", lists("EasyList" to "209901010002", "EasyPrivacy" to "209901010002"))
        .put("appliedAt", 1L).put("listsTime", 1L).put("expiresMs", 4 * FilterUpdateRules.DAY).put("ruleCount", 10)
        .put("fallback", JSONObject.NULL)
        .put("previous", previous ?: JSONObject.NULL)

    @Test fun decodesAnEarlierDownloadOrTheBundledLists() {
        val earlier = FilterLists.decode(report(JSONObject().put("source", "updated")
            .put("lists", lists("EasyList" to "209901010001", "EasyPrivacy" to "209901010001"))))!!
        assertEquals("updated", earlier.previous!!.source)
        assertEquals("209901010001", earlier.previous!!.lists.first().version)
        val bundled = FilterLists.decode(report(JSONObject().put("source", "bundled")
            .put("lists", lists("EasyList" to "202610230305"))))!!
        assertEquals("bundled", bundled.previous!!.source)
    }

    @Test fun nothingToGoBackToOrAMalformedChoiceHidesOnlyTheButton() {
        assertNull(FilterLists.decode(report(null))!!.previous)
        for (bad in listOf(
            JSONObject().put("source", "elsewhere").put("lists", lists("EasyList" to "1")),
            JSONObject().put("source", "updated").put("lists", JSONArray()),
            JSONObject().put("source", "updated").put("lists", lists("" to "1")),
            JSONObject().put("source", "bundled"),
        )) {
            val decoded = FilterLists.decode(report(bad))
            assertNotNull("lists in use still shown for $bad", decoded)
            assertNull("no previous for $bad", decoded!!.previous)
        }
    }
}
