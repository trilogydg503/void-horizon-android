package com.voidhorizon.browser

import android.content.Context
import androidx.test.platform.app.InstrumentationRegistry

/**
 * Slice 10b: every run starts with "Ask where to save each file" off (the default), so the
 * download tests never meet a picker they did not ask for. The owner's choice comes back at the
 * end of the run, and after an interrupted run at the start of the next one.
 */
object OwnerDownloadSettingGuard {
    private const val KEY = "askWhere"
    private val VALUES = setOf("unset", "true", "false")
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val prefs get() = context.getSharedPreferences("download-settings", Context.MODE_PRIVATE)
    private val backup get() = OwnerCopies.file(context, OwnerCopies.DOWNLOAD_SETTING)
    private var original: String? = null

    fun snapshot() {
        original = if (backup.exists()) {
            backup.readText(Charsets.UTF_8).also { check(it in VALUES) { "Invalid download-setting recovery copy; preserved" } }
        } else {
            val now = if (prefs.contains(KEY)) prefs.getBoolean(KEY, false).toString() else "unset"
            backup.parentFile!!.mkdirs()
            backup.outputStream().use { it.write(now.toByteArray(Charsets.UTF_8)); it.fd.sync() }
            check(backup.readText(Charsets.UTF_8) == now) { "Download-setting recovery copy not verified" }
            now
        }
        check(prefs.edit().remove(KEY).commit()) { "Could not reset the download setting" }
    }

    fun restore() {
        val value = original ?: return
        val edit = prefs.edit()
        if (value == "unset") edit.remove(KEY) else edit.putBoolean(KEY, value.toBoolean())
        check(edit.commit()) { "Could not restore the download setting; recovery copy retained" }
        check(prefs.contains(KEY) == (value != "unset"))
        check(backup.delete()) { "Download setting restored; could not remove its recovery copy" }
        original = null
    }
}
