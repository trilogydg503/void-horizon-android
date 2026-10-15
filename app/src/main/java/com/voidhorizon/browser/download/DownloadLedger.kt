package com.voidhorizon.browser.download

import android.os.Handler
import android.os.Looper
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import org.json.JSONArray
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.nio.file.Files
import java.nio.file.StandardCopyOption
import java.util.UUID
import java.util.concurrent.Executors

/** No source URL, origin, cookies or private download metadata belongs in this file. */
data class SavedDownload(
    val id: String,
    val name: String,
    val bytes: Long,
    val time: Long,
    val outcome: String,
    val risky: Boolean,
    val fileId: Long? = null,
    val fileAdded: Long? = null,
    val mediaVersion: String? = null,
)

object DownloadLedgerRules {
    const val MAX_RECORDS = 100
    const val MAX_BYTES = 256 * 1024L

    fun valid(record: SavedDownload): Boolean =
        runCatching { UUID.fromString(record.id).toString() == record.id }.getOrDefault(false) &&
            record.name == DownloadNames.sanitize(record.name) && record.bytes >= 0 && record.time > 0 &&
            record.outcome in setOf("DONE", "FAILED", "CANCELLED") &&
            (record.fileId == null || (record.outcome == "DONE" && record.fileId > 0 &&
                record.fileAdded != null && record.fileAdded > 0 &&
                !record.mediaVersion.isNullOrEmpty() && record.mediaVersion.length <= 128))
}

/** Bounded versioned journal, serialized/fsynced worker writes and atomic replacement. */
class DownloadLedger(private val directory: File) {
    val records = mutableStateListOf<SavedDownload>()
    var problem: Boolean by mutableStateOf(false)
        private set
    var readOnly: Boolean = false
        private set
    private var saving = true
    private val writer = Executors.newSingleThreadExecutor()
    private val main = Handler(Looper.getMainLooper())
    private val file = File(directory, FILE)

    init {
        if (file.exists()) {
            try {
                require(file.length() <= DownloadLedgerRules.MAX_BYTES)
                val root = JSONObject(file.readText(Charsets.UTF_8))
                val version = root.getInt("version")
                if (version > 1) {
                    readOnly = true
                    problem = true
                } else {
                    require(version == 1)
                    val rows = root.getJSONArray("downloads")
                    require(rows.length() <= DownloadLedgerRules.MAX_RECORDS)
                    for (i in 0 until rows.length()) {
                        val row = rows.getJSONObject(i)
                        val record = SavedDownload(
                            row.getString("id"), row.getString("name"), row.getLong("bytes"),
                            row.getLong("time"), row.getString("outcome"), row.getBoolean("risky"),
                            if (row.has("fileId")) row.getLong("fileId") else null,
                            if (row.has("fileAdded")) row.getLong("fileAdded") else null,
                            row.optString("mediaVersion").takeIf { it.isNotEmpty() },
                        )
                        require(DownloadLedgerRules.valid(record) && records.none { it.id == record.id })
                        records += record
                    }
                }
            } catch (_: Exception) {
                records.clear()
                directory.mkdirs()
                // Preserve damaged input. Refuse future writes if it could not be kept aside.
                readOnly = !file.renameTo(File(directory, "downloads-unreadable-${System.currentTimeMillis()}.json"))
                problem = true
            }
        }
    }

    fun add(record: SavedDownload) {
        if (!saving || readOnly || !DownloadLedgerRules.valid(record)) return
        records.removeAll { it.id == record.id }
        records.add(0, record)
        while (records.size > DownloadLedgerRules.MAX_RECORDS) records.removeAt(records.lastIndex)
        save()
    }

    /** Removes metadata only; never deletes the user's file. */
    fun remove(id: String) {
        if (saving && !readOnly && records.removeAll { it.id == id }) save()
    }

    private fun save() {
        val snapshot = records.toList()
        writer.execute {
            val temp = File(directory, "$FILE.tmp")
            try {
                directory.mkdirs()
                val rows = JSONArray()
                snapshot.forEach { row ->
                    rows.put(JSONObject().put("id", row.id).put("name", row.name).put("bytes", row.bytes)
                        .put("time", row.time).put("outcome", row.outcome).put("risky", row.risky)
                        .put("fileId", row.fileId).put("fileAdded", row.fileAdded).put("mediaVersion", row.mediaVersion))
                }
                val bytes = JSONObject().put("version", 1).put("downloads", rows).toString().toByteArray(Charsets.UTF_8)
                require(bytes.size <= DownloadLedgerRules.MAX_BYTES)
                FileOutputStream(temp).use { it.write(bytes); it.fd.sync() }
                Files.move(temp.toPath(), file.toPath(), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
            } catch (_: Exception) {
                temp.delete()
                main.post { problem = true }
            }
        }
    }

    /** Run guard: stop late callbacks from changing the restored owner journal. */
    fun stopSaving() { saving = false }

    /** Test/support barrier, called off the main thread. */
    fun awaitWrites() { writer.submit {}.get(10, java.util.concurrent.TimeUnit.SECONDS) }

    companion object { const val FILE = "downloads.json" }
}
