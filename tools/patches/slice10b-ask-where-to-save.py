"""Slice 10b: "Ask where to save each file" (Downloads switch, off by default; desktop parity).

When the switch is on, Download in the prompt no longer starts a transfer to the Download
folder. The offer becomes the one open save-as choice (SaveAsGate) and the UI opens Android's
CreateDocument picker once, with the cleaned name and type. The page's response waits unread
(Gecko bounds what it buffers) for at most SaveAsRules.PICKER_LIMIT_MS:
- a picked document receives the response, exactly like the Download folder path (progress,
  Cancel, a cancelled or failed transfer deletes the partial document);
- Cancel in the picker saves nothing and closes the response; nothing is listed;
- after the limit the response is closed and the download is listed as cancelled;
- an answer that arrives for a choice that is gone (expired, private session ended) deletes
  the empty document the picker created.
Private tabs follow the switch; nothing about the choice is remembered. Picked documents are
listed by name without Open/Delete (no persistent document permission is kept).
Debug-only seams for phone tests: pickerForTesting (takes the request instead of the system
picker; the test answers through chosen()) and pickerLimitMsForTesting.
The fixture server gains /download/held.bin, which logs how each transfer ended.
Every phone-test run starts with the switch off and restores the owner's choice at the end
(OwnerDownloadSettingGuard, recovery copy in no_backup like the other owner guards).
"""
from patch_support import apply

CONTROLLER = "app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt"
UI = "app/src/main/java/com/voidhorizon/browser/ui/DownloadsUi.kt"
PANEL = "app/src/main/java/com/voidhorizon/browser/ui/DownloadsPanel.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
SERVER = "tools/fixtures/shield_fixture_server.py"
SUITE = "tools/release/run_phone_suite.py"
COPIES = "app/src/androidTest/java/com/voidhorizon/browser/OwnerCopies.kt"
RUN_HOOK = "app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt"

apply([
    (CONTROLLER, [
        ("""import android.os.Looper
import android.provider.MediaStore
""", """import android.os.Looper
import android.os.SystemClock
import android.provider.DocumentsContract
import android.provider.MediaStore
import android.provider.OpenableColumns
"""),
        ("""import androidx.compose.runtime.setValue
import org.mozilla.geckoview.WebResponse
""", """import androidx.compose.runtime.setValue
import com.voidhorizon.browser.BuildConfig
import org.mozilla.geckoview.WebResponse
"""),
        ("""class DownloadItem internal constructor(val name: String, val size: Long?, val risky: Boolean, val isPrivate: Boolean = false) {
""", """/** Slice 10b: an accepted offer waiting for Android's save-as picker. */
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
"""),
        ("""    private val main = Handler(Looper.getMainLooper())
    private val worker = Executors.newSingleThreadExecutor()
""", """    private val main = Handler(Looper.getMainLooper())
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

    /** The accepted offer whose save-as picker is open (or about to open). */
    var choosing: SaveChoice? by mutableStateOf(null)
        private set
"""),
        ("""        if (body == null || pending != null || response.statusCode !in 200..299 ||
""", """        if (body == null || pending != null || choosing != null || response.statusCode !in 200..299 ||
"""),
        ("""    fun accept() {
        val offer = pending ?: return
        pending = null
        val item = DownloadItem(offer.name, offer.size, offer.risky, offer.isPrivate).also { it.body = offer.body }
        items.add(0, item)
        // BUG-038: an active transfer must never lose its Cancel control.
        while (items.size > MAX_ITEMS) {
            val index = items.indexOfLast { it.state != DownloadItem.State.RUNNING }
            check(index >= 0)
            items.removeAt(index)
        }
        worker.execute { save(item, offer) }
    }
""", """    fun accept() {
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
        main.postDelayed({ checkExpiry() }, limit)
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
        val choice = saveAs.answer(SystemClock.elapsedRealtime())
        choosing = saveAs.current
        if (choice == null) {
            checkExpiry()
            // The choice is gone; the picker may still have created an empty document.
            if (document != null) actions.execute { runCatching { deleteDocument(document) } }
            return
        }
        if (document == null) closeQuietly(choice.offer.body) else start(choice.offer, document)
    }

    private fun checkExpiry() {
        val choice = saveAs.expire(SystemClock.elapsedRealtime()) ?: return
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
"""),
        ("""    private fun save(item: DownloadItem, offer: PendingDownload) {
        var target: Target? = null
        try {
            target = open(offer)
            target.output.use { out -> copy(offer.body, out, item) }
            if (item.cancelRequested) throw CancelledException()
            target.publish()
            item.uri = target.uri
            val reference = if (!item.isPrivate) runCatching { files.reference(target.uri) }.getOrNull() else null
            post {
                item.state = DownloadItem.State.DONE
                remember(item, reference)
""", """    private fun save(item: DownloadItem, offer: PendingDownload, document: Uri?) {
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
"""),
        ("""    private fun openAppFolder(offer: PendingDownload): Target {
""", """    /** Slice 10b: the document the picker created (or the existing one the user chose to replace). */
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
"""),
        ("""    private fun remember(item: DownloadItem, reference: DownloadFiles.Reference?) {
        if (item.isPrivate) return
        ledger.add(SavedDownload(item.id, reference?.name ?: item.name, item.received, item.time,
""", """    private fun remember(item: DownloadItem, reference: DownloadFiles.Reference?, picked: String? = null) {
        if (item.isPrivate) return
        ledger.add(SavedDownload(item.id, reference?.name ?: picked ?: item.name, item.received, item.time,
"""),
        ("""    fun endPrivateSession() {
        if (pending?.isPrivate == true) decline()
""", """    fun endPrivateSession() {
        if (pending?.isPrivate == true) decline()
        // Slice 10b: a private save-as choice ends too; a late picker answer deletes its document.
        saveAs.drop { it.isPrivate }?.let { closeQuietly(it.offer.body) }
        choosing = saveAs.current
"""),
    ]),
    (UI, [
        ("""import android.text.format.Formatter
""", """import android.content.ActivityNotFoundException
import android.text.format.Formatter
import androidx.activity.compose.rememberLauncherForActivityResult
"""),
        ("""import androidx.compose.runtime.Composable
""", """import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
"""),
        ("""import com.voidhorizon.browser.download.DownloadItem
""", """import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.SaveAsDocument
"""),
        ("""                Text(stringResource(R.string.download_where), style = MaterialTheme.typography.bodySmall)
""", """                Text(stringResource(if (downloads.settings.askWhere) R.string.download_where_ask else R.string.download_where),
                    style = MaterialTheme.typography.bodySmall, modifier = Modifier.testTag("download_where"))
"""),
        ("""/**
 * The most recent download of the selected tab's mode: progress with Cancel, or its outcome
""", """/**
 * Slice 10b: opens Android's save-as picker once for an accepted download while "Ask where to
 * save each file" is on. The choice lives in [DownloadController], so a configuration change
 * neither loses nor repeats it; the registered launcher delivers the answer after recreation.
 */
@Composable
fun DownloadSaveAsPicker(downloads: DownloadController) {
    val launcher = rememberLauncherForActivityResult(SaveAsDocument()) { uri -> downloads.chosen(uri) }
    val choice = downloads.choosing
    LaunchedEffect(choice) {
        if (choice != null && downloads.startChoosing()) {
            try {
                launcher.launch(SaveAsDocument.Request(choice.name, choice.mime))
            } catch (_: ActivityNotFoundException) {
                downloads.chosen(null)
            }
        }
    }
}

/**
 * The most recent download of the selected tab's mode: progress with Cancel, or its outcome
"""),
        ("""        DownloadItem.State.DONE -> stringResource(R.string.download_done, item.name)
""", """        DownloadItem.State.DONE -> stringResource(if (item.chosenPlace) R.string.download_done_chosen else R.string.download_done, item.name)
"""),
    ]),
    (PANEL, [
        ("""import androidx.compose.foundation.layout.padding
""", """import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.selection.toggleable
"""),
        ("""import androidx.compose.material3.rememberModalBottomSheetState
""", """import androidx.compose.material3.Switch
import androidx.compose.material3.rememberModalBottomSheetState
"""),
        ("""import androidx.compose.ui.Modifier
""", """import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
"""),
        ("""import androidx.compose.ui.semantics.heading
""", """import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.heading
"""),
        ("""            Text(stringResource(R.string.downloads_disclosure), style = MaterialTheme.typography.bodySmall)
""", """            Text(stringResource(R.string.downloads_disclosure), style = MaterialTheme.typography.bodySmall)
            // Slice 10b: Ask where to save each file (off by default).
            val askWhere = downloads.settings.askWhere
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()
                .toggleable(askWhere, role = Role.Switch, onValueChange = downloads.settings::enableAskWhere)
                .testTag("downloads_ask_where")) {
                Column(Modifier.weight(1f)) {
                    Text(stringResource(R.string.downloads_ask_where))
                    Text(stringResource(if (askWhere) R.string.downloads_ask_where_on else R.string.downloads_ask_where_off),
                        style = MaterialTheme.typography.bodySmall)
                }
                Switch(askWhere, onCheckedChange = null)
            }
"""),
        ("""                        if (risky) Text(stringResource(R.string.downloads_risky_no_open), style = MaterialTheme.typography.bodySmall)
""", """                        if (risky) Text(stringResource(R.string.downloads_risky_no_open), style = MaterialTheme.typography.bodySmall)
                        if (record.fileId == null && record.outcome == "DONE" && Build.VERSION.SDK_INT >= 29) {
                            Text(stringResource(R.string.downloads_saved_elsewhere), style = MaterialTheme.typography.bodySmall)
                        }
"""),
    ]),
    (SCREEN, [
        ("""    DownloadPrompt(downloads)
""", """    DownloadPrompt(downloads)
    DownloadSaveAsPicker(downloads)
"""),
    ]),
    (SERVER, [
        ("""            if p == "/download/slow.bin":
                return self.send_slow(6 * 1024 * 1024, 'attachment; filename="slow.bin"')
""", """            if p == "/download/slow.bin":
                return self.send_slow(6 * 1024 * 1024, 'attachment; filename="slow.bin"')
            if p == "/download/held.bin":
                return self.send_held(run)
"""),
        ("""    def do_HEAD(self):
        self.do_GET()
""", """    def send_held(self, run):
        \"\"\"Slice 10b: 8 MiB of a known pattern, paced (~19 s), then logs how the transfer ended.

        The end row (path /_transfer_end) says "complete" when every byte was written and
        "aborted" when the browser closed the response early (Cancel, picker limit).
        \"\"\"
        size = 8 * 1024 * 1024
        self.record(200)
        self.send_response(200)
        self.send_header("Content-Type", "application/octet-stream")
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Disposition", 'attachment; filename="held.bin"')
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        chunk = bytes(range(256)) * 256
        sent = 0
        ended = "complete"
        try:
            while sent < size and self.command != "HEAD":
                self.wfile.write(chunk[: min(len(chunk), size - sent)])
                self.wfile.flush()
                sent += min(len(chunk), size - sent)
                time.sleep(0.15)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            ended = "aborted"
        entry = {"t": round(time.time(), 3), "port": self.server.server_port, "path": f"/_transfer_end?run={run}",
                 "transfer": ended, "sent": sent}
        with LOG_LOCK:
            with self.log_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(entry, sort_keys=True) + "\\n")

    def do_HEAD(self):
        self.do_GET()
"""),
    ]),
    (SUITE, [
        ("""'image_actions','youtube_video_ads')""", """'image_actions','youtube_video_ads','save_as')"""),
    ]),
    (COPIES, [
        ("""    const val FILTER_CHOICE = "vh-owner-filter-choice.json"
""", """    const val FILTER_CHOICE = "vh-owner-filter-choice.json"
    /** Slice 10b; never written to cache, so not part of the legacy move. */
    const val DOWNLOAD_SETTING = "vh-owner-download-setting.txt"
"""),
    ]),
    (RUN_HOOK, [
        ("""        OwnerFilterChoiceGuard.snapshot()
    }
""", """        OwnerFilterChoiceGuard.snapshot()
        OwnerDownloadSettingGuard.snapshot()
    }
"""),
        ("""        OwnerFilterChoiceGuard.restore()
        OwnerBookmarkGuard.restore()
""", """        OwnerFilterChoiceGuard.restore()
        OwnerDownloadSettingGuard.restore()
        OwnerBookmarkGuard.restore()
"""),
    ]),
])
