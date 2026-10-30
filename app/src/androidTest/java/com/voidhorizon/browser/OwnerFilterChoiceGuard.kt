package com.voidhorizon.browser

import android.content.Context
import android.content.SharedPreferences
import androidx.test.platform.app.InstrumentationRegistry
import org.json.JSONObject
import java.io.File
import java.security.MessageDigest

/** BUG-085: deterministic suite configuration; retain the owner's two choice keys across interrupted runs. */
object OwnerFilterChoiceGuard {
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val backup get() = File(context.cacheDir, "vh-owner-filter-choice.json")
    private var guard: FilterChoiceGuard? = null

    fun snapshot() {
        if (InstrumentationRegistry.getArguments().getString("vhStrictRestartStage") != null) {
            check(!backup.exists()) { "Recover the interrupted filter-choice guard before a staged Strict test" }
            return
        }
        guard = FilterChoiceGuard(context.getSharedPreferences("shield-sites-v1", Context.MODE_PRIVATE), backup)
        guard!!.snapshot()
    }

    fun restore() { guard?.restore(); guard = null }
}

/** Injectable only in androidTest: regressions use their own preferences and cache file. */
class FilterChoiceGuard(private val prefs: SharedPreferences, private val backup: File) {
    private var original: JSONObject? = null
    private fun digest(text: String) = MessageDigest.getInstance("SHA-256").digest(text.toByteArray(Charsets.UTF_8))
        .joinToString("") { "%02x".format(it) }

    private fun validate(data: JSONObject): JSONObject {
        check(data.length() == 4)
        check(data.opt("hasStrict") is Boolean && data.opt("hasSelection") is Boolean)
        check(data.opt("strict") is Boolean && data.opt("selection") is String)
        check(data.getString("selection").length <= 1024)
        return data
    }

    fun snapshot() {
        if (backup.exists()) {
            check(backup.length() in 1..4096) { "Invalid filter-choice recovery size; preserved" }
            val envelope = JSONObject(backup.readText(Charsets.UTF_8))
            val text = envelope.getString("data")
            check(envelope.length() == 2 && digest(text) == envelope.getString("sha256")) {
                "Invalid filter-choice recovery digest; preserved"
            }
            original = validate(JSONObject(text))
        } else {
            val data = validate(JSONObject().put("hasStrict", prefs.contains("strict"))
                .put("strict", prefs.getBoolean("strict", false))
                .put("hasSelection", prefs.contains("listSelection"))
                .put("selection", prefs.getString("listSelection", "")!!))
            val text = data.toString()
            val bytes = JSONObject().put("data", text).put("sha256", digest(text)).toString().toByteArray(Charsets.UTF_8)
            backup.outputStream().use { it.write(bytes); it.fd.sync() }
            check(backup.readBytes().contentEquals(bytes)) { "Filter-choice recovery copy not verified" }
            original = data
        }
        // Apply defaults before any engine/activity exists; never navigate the owner's tabs here.
        check(prefs.edit().putBoolean("strict", false).remove("listSelection").commit())
    }

    fun restore() {
        val data = original ?: return
        val edit = prefs.edit()
        if (data.getBoolean("hasStrict")) edit.putBoolean("strict", data.getBoolean("strict")) else edit.remove("strict")
        if (data.getBoolean("hasSelection")) edit.putString("listSelection", data.getString("selection")) else edit.remove("listSelection")
        check(edit.commit()) { "Could not restore filter choices; recovery copy retained" }
        check(prefs.contains("strict") == data.getBoolean("hasStrict") && prefs.contains("listSelection") == data.getBoolean("hasSelection"))
        check(!data.getBoolean("hasStrict") || prefs.getBoolean("strict", false) == data.getBoolean("strict"))
        check(!data.getBoolean("hasSelection") || prefs.getString("listSelection", null) == data.getString("selection"))
        check(backup.delete()) { "Choices restored; could not remove filter-choice recovery copy" }
        original = null
    }
}
