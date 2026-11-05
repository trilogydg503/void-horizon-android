package com.voidhorizon.browser.download

import android.content.ContentValues
import android.content.Context
import android.net.Uri
import android.os.Build
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.provider.DocumentsContract
import android.provider.MediaStore
import android.provider.OpenableColumns
import android.util.Log
import android.webkit.MimeTypeMap
import androidx.annotation.RequiresApi
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.BuildConfig
import org.mozilla.geckoview.WebResponse
import java.io.File
import java.io.IOException
import java.io.InputStream
import java.io.OutputStream
import java.net.URI
import java.util.concurrent.Executors
import java.util.UUID

/** A file a page offered; nothing is written until the user accepts. */
class PendingDownload internal constructor(
    val name: String,
    val mime: String?,
    val size: Long?,
    val host: String,
    val risky: Boolean,
    internal val body: InputStream,
    val isPrivate: Boolean,
)

/** Slice 10b: an accepted offer waiting for Android's save-as picker. */
class SaveChoice internal constructor(internal val offer: PendingDownload) {
    val name: String get() = offer.name
    val mime: String get() = SaveAsRules.pickerMime(offer.mime)
    val isPrivate: Boolean get() = offer.isPrivate
}

class DownloadItem internal constructor(
    val name: String,
    val size: Long?,
    val risky: Boolean,
    val isPrivate: Boolean = false,
    /** Slice 10b: saved to a document the user picked, not the Download folder. */
    val chosenPlace: Boolean = false,
) {
    val id: String = UUID.randomUUID().toString()
    val time: Long = System.currentTimeMillis()
    enum class State { RUNNING, DONE, FAILED, CANCELLED }

    var state: State by mutableStateOf(State.RUNNING)
        internal set
    var received: Long by mutableLongStateOf(0L)
        internal set

    /** The saved file (MediaStore Downloads on Android 10+), once finished. */
    var uri: Uri? = null
        internal set

    @Volatile
    internal var cancelRequested = false
    internal var body: InputStream? = null

    /** BUG-047: the private session ended while this private transfer ran (main thread). */
    internal var forgetWhenDone = false
}

/**
 * Basic downloads. Gecko hands over the response it already received for the
 * page's own request (cookies, authentication and Shield filtering included),
 * so nothing is fetched twice. The user confirms every file; it is saved to the
 * public Download folder (MediaStore, hidden until complete; no permission on
 * Android 10+) or, before Android 10, the app's own Download folder. A cancelled
 * or failed download deletes its partial file. Nothing is ever opened by the
 * browser, and app/executable files carry a warning.
 */
class DownloadController(private val context: Context) {

    var pending: PendingDownload? by mutableStateOf(null)
        private set

    /** Most recent first; bounded. */
    val items = mutableStateListOf<DownloadItem>()

    val ledger = DownloadLedger(File(context.filesDir, "profile"))
    val files = DownloadFiles(context)
    /** Slice 10a: the picture Copy image last put on the clipboard. */
    val copiedImages = CopiedImages(context)
    var actionProblem: Boolean by mutableStateOf(false)
        private set
    private val actions = Executors.newSingleThreadExecutor()

    private val main = Handler(Looper.getMainLooper())
    private val worker = Executors.newSingleThreadExecutor()

    /** Slice 10b: "Ask where to save each file". */
    val settings = DownloadSettings(context)

    /** Debug-only seam for phone tests: takes the save-as request; the test answers with [chosen]. */
    var pickerForTesting: ((SaveChoice) -> Unit)? = null

    /** Debug-only: a shorter picker time limit for phone tests. */
    var pickerLimitMsForTesting: Long? = null

    private val saveAs = SaveAsGate<SaveChoice> {
        pickerLimitMsForTesting.takeIf { BuildConfig.DEBUG } ?: SaveAsRules.PICKER_LIMIT_MS
    }

    private val expiryCheck = object : Runnable {
        override fun run() {
            val now = SystemClock.elapsedRealtime()
            checkExpiry(now)
            // BUG-107: the delay and the limit use different clocks, so this can land 1 ms early.
            saveAs.remainingMs(now)?.let { main.postDelayed(this, it) }
        }
    }

    /** The accepted offer whose save-as picker is open (or about to open). */
    var choosing: SaveChoice? by mutableStateOf(null)
        private set

    /**
     * From a tab's ContentDelegate.onExternalResponse, or a long-press Download image (Slice 10a).
     * One offer at a time: a page cannot stack prompts. False (body closed) when refused.
     */
    fun offer(response: WebResponse, isPrivate: Boolean = false): Boolean {
        val body = response.body
        if (body == null || pending != null || choosing != null || response.statusCode !in 200..299 ||
            items.count { it.state == DownloadItem.State.RUNNING } >= MAX_ITEMS) {
            closeQuietly(body)
            return false
        }
        val headers = response.headers.mapKeys { it.key.lowercase() }
        val mime = DownloadNames.mime(headers["content-type"])
        val name = DownloadNames.fileName(headers["content-disposition"], response.uri, mime) { m ->
            MimeTypeMap.getSingleton().getExtensionFromMimeType(m)
        }
        val size = headers["content-length"]?.toLongOrNull()?.takeIf { it >= 0 }
        val host = runCatching { URI(response.uri).host }.getOrNull().orEmpty()
        pending = PendingDownload(name, mime, size, host, DownloadNames.risky(name, mime), body, isPrivate)
        return true
    }

    fun decline() {
        val offer = pending ?: return
        pending = null
        closeQuietly(offer.body)
    }

    fun accept() {
        val offer = pending ?: return
        pending = null
        if (settings.askWhere) {
            ask(offer)
            return
        }
        start(offer, null)
    }

    private fun start(offer: PendingDownload, document: Uri?) {
        val item = DownloadItem(offer.name, offer.size, offer.risky, offer.isPrivate, document != null)
            .also { it.body = offer.body }
        add(item)
        worker.execute { save(item, offer, document) }
    }

    private fun add(item: DownloadItem) {
        items.add(0, item)
        // BUG-038: an active transfer must never lose its Cancel control.
        while (items.size > MAX_ITEMS) {
            val index = items.indexOfLast { it.state != DownloadItem.State.RUNNING }
            check(index >= 0)
            items.removeAt(index)
        }
    }

    // --- Slice 10b: Ask where to save each file -------------------------------------------

    private fun ask(offer: PendingDownload) {
        val choice = SaveChoice(offer)
        check(saveAs.start(choice, SystemClock.elapsedRealtime()))
        choosing = choice
        val limit = pickerLimitMsForTesting.takeIf { BuildConfig.DEBUG } ?: SaveAsRules.PICKER_LIMIT_MS
        main.removeCallbacks(expiryCheck)
        main.postDelayed(expiryCheck, limit)
    }

    /** The UI is about to open the picker for [choosing]; true if it should (once per choice). */
    fun startChoosing(): Boolean {
        val choice = choosing ?: return false
        if (!saveAs.launch()) return false
        val seam = pickerForTesting.takeIf { BuildConfig.DEBUG }
        if (seam != null) {
            seam(choice)
            return false
        }
        return true
    }

    /** The picker's answer: a document to save into, or null (Cancel). */
    fun chosen(document: Uri?) {
        val now = SystemClock.elapsedRealtime()
        checkExpiry(now) // first: an overdue choice is closed and listed, never dropped silently
        val choice = saveAs.answer(now)
        choosing = saveAs.current
        if (choice == null) {
            // The choice is gone; the picker may still have created an empty document.
            if (document != null) actions.execute { runCatching { deleteDocument(document) } }
            return
        }
        if (document == null) closeQuietly(choice.offer.body) else start(choice.offer, document)
    }

    private fun checkExpiry(now: Long = SystemClock.elapsedRealtime()) {
        val choice = saveAs.expire(now) ?: return
        choosing = saveAs.current
        closeQuietly(choice.offer.body)
        val offer = choice.offer
        val item = DownloadItem(offer.name, offer.size, offer.risky, offer.isPrivate)
        item.state = DownloadItem.State.CANCELLED
        add(item)
        remember(item, null)
    }

    private fun deleteDocument(uri: Uri): Boolean {
        val resolver = context.contentResolver
        return if (DocumentsContract.isDocumentUri(context, uri)) DocumentsContract.deleteDocument(resolver, uri)
        else resolver.delete(uri, null, null) == 1
    }

    private fun displayName(uri: Uri): String? =
        context.contentResolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
            if (c.moveToFirst()) c.getString(0) else null
        }

    fun cancel(item: DownloadItem) {
        if (item.state != DownloadItem.State.RUNNING) return
        item.cancelRequested = true
        closeQuietly(item.body) // unblocks a read in progress
    }

    fun dismiss(item: DownloadItem) {
        if (item.state != DownloadItem.State.RUNNING) items.remove(item)
    }

    private fun save(item: DownloadItem, offer: PendingDownload, document: Uri?) {
        var target: Target? = null
        try {
            target = if (document != null) openDocument(document) else open(offer)
            target.output.use { out -> copy(offer.body, out, item) }
            if (item.cancelRequested) throw CancelledException()
            target.publish()
            item.uri = target.uri
            val reference = if (!item.isPrivate && document == null) runCatching { files.reference(target.uri) }.getOrNull() else null
            val picked = document?.let { SaveAsRules.savedName(runCatching { displayName(it) }.getOrNull(), item.name) }
            post {
                item.state = DownloadItem.State.DONE
                remember(item, reference, picked)
                if (item.forgetWhenDone) items.remove(item)
            }
        } catch (e: Exception) {
            target?.discard()
            val cancelled = item.cancelRequested || e is CancelledException
            if (!cancelled) Log.w(TAG, "download failed: ${e.javaClass.simpleName}")
            post {
                item.state = if (cancelled) DownloadItem.State.CANCELLED else DownloadItem.State.FAILED
                remember(item, null)
                if (item.forgetWhenDone) items.remove(item)
            }
        } finally {
            closeQuietly(offer.body)
            item.body = null
        }
    }

    private fun copy(input: InputStream, output: OutputStream, item: DownloadItem) {
        val buffer = ByteArray(64 * 1024)
        var total = 0L
        var lastPost = 0L
        while (true) {
            if (item.cancelRequested) throw CancelledException()
            val n = input.read(buffer)
            if (n < 0) break
            output.write(buffer, 0, n)
            total += n
            val now = System.currentTimeMillis()
            if (now - lastPost >= 200) {
                lastPost = now
                val snapshot = total
                post { item.received = snapshot }
            }
        }
        val final = total
        post { item.received = final }
    }

    private interface Target {
        val uri: Uri
        val output: OutputStream
        fun publish()
        fun discard()
    }

    private fun open(offer: PendingDownload): Target =
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) openMediaStore(offer) else openAppFolder(offer)

    @RequiresApi(Build.VERSION_CODES.Q)
    private fun openMediaStore(offer: PendingDownload): Target {
        val resolver = context.contentResolver
        val values = ContentValues().apply {
            put(MediaStore.Downloads.DISPLAY_NAME, offer.name)
            put(MediaStore.Downloads.MIME_TYPE, offer.mime ?: "application/octet-stream")
            put(MediaStore.Downloads.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS)
            put(MediaStore.Downloads.IS_PENDING, 1)
        }
        val uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values) ?: throw IOException("insert refused")
        val output = try {
            resolver.openOutputStream(uri) ?: throw IOException("no output")
        } catch (e: Exception) {
            resolver.delete(uri, null, null)
            throw e
        }
        return object : Target {
            override val uri = uri
            override val output = output
            override fun publish() {
                resolver.update(uri, ContentValues().apply { put(MediaStore.Downloads.IS_PENDING, 0) }, null, null)
            }
            override fun discard() {
                closeQuietly(output)
                resolver.delete(uri, null, null)
            }
        }
    }

    /** Slice 10b: the document the picker created (or the existing one the user chose to replace). */
    private fun openDocument(uri: Uri): Target {
        val resolver = context.contentResolver
        val output = runCatching { resolver.openOutputStream(uri, "wt") }.getOrNull()
            ?: resolver.openOutputStream(uri, "w") ?: throw IOException("no output")
        return object : Target {
            override val uri = uri
            override val output = output
            override fun publish() = Unit
            override fun discard() {
                closeQuietly(output)
                runCatching { deleteDocument(uri) }
            }
        }
    }

    private fun openAppFolder(offer: PendingDownload): Target {
        val dir = context.getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS) ?: throw IOException("no storage")
        dir.mkdirs()
        var file = File(dir, offer.name)
        var n = 1
        val stem = offer.name.substringBeforeLast('.')
        val ext = offer.name.substringAfterLast('.', "").let { if (it.isEmpty()) "" else ".$it" }
        while (file.exists()) file = File(dir, "$stem (${n++})$ext")
        val output = file.outputStream()
        return object : Target {
            override val uri: Uri = Uri.fromFile(file)
            override val output = output
            override fun publish() = Unit
            override fun discard() {
                closeQuietly(output)
                file.delete()
            }
        }
    }

    private fun remember(item: DownloadItem, reference: DownloadFiles.Reference?, picked: String? = null) {
        if (item.isPrivate) return
        ledger.add(SavedDownload(item.id, reference?.name ?: picked ?: item.name, item.received, item.time,
            item.state.name, item.risky, reference?.id, reference?.added, reference?.version))
    }

    fun removeRecord(record: SavedDownload) {
        ledger.remove(record.id)
        items.removeAll { it.id == record.id && it.state != DownloadItem.State.RUNNING }
    }

    fun open(record: SavedDownload, launch: (android.content.Intent) -> Unit) {
        if (ledger.records.none { it == record }) return
        actions.execute {
            val intent = runCatching { files.openIntent(record) }.getOrNull()
            post {
                if (intent == null) actionProblem = true
                else try { launch(intent) } catch (_: Exception) { actionProblem = true }
            }
        }
    }

    fun deleteFile(record: SavedDownload) {
        if (ledger.readOnly || ledger.records.none { it == record }) return
        actions.execute {
            val deleted = runCatching { files.delete(record) }.getOrDefault(false)
            post { if (deleted) removeRecord(record) else actionProblem = true }
        }
    }

    fun dismissActionProblem() { actionProblem = false }

    /**
     * BUG-047: the last private tab closed. Its pending offer is declined and finished private
     * items are forgotten. A running private transfer keeps its Cancel control in private tabs
     * and is forgotten when it ends; the saved file stays in Download, as disclosed.
     */
    fun endPrivateSession() {
        if (pending?.isPrivate == true) decline()
        // Slice 10b: a private save-as choice ends too; a late picker answer deletes its document.
        saveAs.drop { it.isPrivate }?.let { closeQuietly(it.offer.body) }
        choosing = saveAs.current
        items.removeAll { it.isPrivate && it.state != DownloadItem.State.RUNNING }
        items.forEach { if (it.isPrivate) it.forgetWhenDone = true }
        copiedImages.endPrivateSession() // Slice 10a: a private Copy image no longer pastes.
    }

    private fun post(block: () -> Unit) {
        main.post(block)
    }

    private class CancelledException : IOException("cancelled")

    companion object {
        private const val TAG = "VHDownloads"
        const val MAX_ITEMS = 20

        private fun closeQuietly(closeable: java.io.Closeable?) {
            try {
                closeable?.close()
            } catch (_: IOException) {
            }
        }
    }
}
