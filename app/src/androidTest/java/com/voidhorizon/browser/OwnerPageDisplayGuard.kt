package com.voidhorizon.browser

import android.content.Context
import android.content.SharedPreferences
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.PageDisplaySettings
import org.json.JSONObject
import java.io.File
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.security.MessageDigest

/** Recoverable preferences isolation before the engine starts; never captures any page URL. */
object OwnerPageDisplayGuard {
    private var guard: PageDisplayChoiceGuard? = null
    fun snapshot() {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        guard = PageDisplayChoiceGuard(context.getSharedPreferences(PageDisplaySettings.PREFERENCES, Context.MODE_PRIVATE),
            File(context.noBackupFilesDir, "vh-owner-page-display.json"))
        guard!!.snapshot()
    }
    fun restore() { guard?.restore(); guard = null }
}

class PageDisplayChoiceGuard(private val prefs: SharedPreferences, private val backup: File) {
    private var original: JSONObject? = null
    private val keys = listOf(PageDisplaySettings.TEXT_SIZE, PageDisplaySettings.FORCE_ZOOM)
    private fun digest(bytes: ByteArray) = MessageDigest.getInstance("SHA-256").digest(bytes)
        .joinToString("") { "%02x".format(it) }
    private fun validate(data: JSONObject): JSONObject {
        check(data.length() == 2 && keys.all(data::has)) { "Invalid page-display recovery keys" }
        check(data.isNull(keys[0]) || data.get(keys[0]) is String) { "Invalid text-size recovery value" }
        check(data.isNull(keys[1]) || data.get(keys[1]) is Boolean) { "Invalid zoom recovery value" }
        return data
    }
    private fun read(): JSONObject {
        check(backup.length() in 1..4096) { "Invalid page-display recovery size; preserved" }
        val envelope = JSONObject(backup.readText())
        val data = envelope.getString("data")
        check(envelope.length() == 2 && digest(data.toByteArray(Charsets.UTF_8)) == envelope.getString("sha256")) {
            "Invalid page-display recovery digest; preserved"
        }
        return validate(JSONObject(data))
    }
    fun snapshot() {
        original = if (backup.exists()) read() else {
            val data = validate(JSONObject().apply { keys.forEach { put(it, prefs.all[it] ?: JSONObject.NULL) } })
            val text = data.toString()
            val bytes = JSONObject().put("data", text).put("sha256", digest(text.toByteArray(Charsets.UTF_8)))
                .toString().toByteArray(Charsets.UTF_8)
            backup.parentFile!!.mkdirs()
            val stage = File.createTempFile("vh-page-display-", ".tmp", backup.parentFile)
            try {
                stage.outputStream().use { it.write(bytes); it.fd.sync() }
                check(stage.readBytes().contentEquals(bytes))
                Files.move(stage.toPath(), backup.toPath(), StandardCopyOption.ATOMIC_MOVE)
            } finally { stage.delete() }
            read()
        }
        val edit = prefs.edit()
        keys.forEach(edit::remove)
        check(edit.commit()) { "Could not isolate page-display preferences; recovery retained" }
    }
    fun restore() {
        val data = original ?: return
        val edit = prefs.edit().remove(keys[0]).remove(keys[1])
        if (!data.isNull(keys[0])) edit.putString(keys[0], data.getString(keys[0]))
        if (!data.isNull(keys[1])) edit.putBoolean(keys[1], data.getBoolean(keys[1]))
        check(edit.commit()) { "Page-display restoration failed; recovery retained" }
        keys.forEach { check(prefs.all[it] == if (data.isNull(it)) null else data.get(it)) }
        check(backup.delete()) { "Page-display choices restored; recovery retained" }
        original = null
    }
}
