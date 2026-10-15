"""Add the normal-only download journal and manager entry point; preserve response streaming."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt", [
        ('import java.util.concurrent.Executors', 'import java.util.concurrent.Executors\nimport java.util.UUID'),
        ('    internal val body: InputStream,\n)', '    internal val body: InputStream,\n    val isPrivate: Boolean,\n)'),
        ('class DownloadItem internal constructor(val name: String, val size: Long?, val risky: Boolean) {',
         'class DownloadItem internal constructor(val name: String, val size: Long?, val risky: Boolean, val isPrivate: Boolean = false) {\n    val id: String = UUID.randomUUID().toString()\n    val time: Long = System.currentTimeMillis()'),
        ('    private val main = Handler(Looper.getMainLooper())',
         '    val ledger = DownloadLedger(File(context.filesDir, "profile"))\n    val files = DownloadFiles(context)\n    var actionProblem: Boolean by mutableStateOf(false)\n        private set\n    private val actions = Executors.newSingleThreadExecutor()\n\n    private val main = Handler(Looper.getMainLooper())'),
        ('    fun offer(response: WebResponse) {', '    fun offer(response: WebResponse, isPrivate: Boolean = false) {'),
        ('pending = PendingDownload(name, mime, size, host, DownloadNames.risky(name, mime), body)',
         'pending = PendingDownload(name, mime, size, host, DownloadNames.risky(name, mime), body, isPrivate)'),
        ('val item = DownloadItem(offer.name, offer.size, offer.risky).also { it.body = offer.body }',
         'val item = DownloadItem(offer.name, offer.size, offer.risky, offer.isPrivate).also { it.body = offer.body }'),
        ('            post { item.state = DownloadItem.State.DONE }',
         '            val reference = if (!item.isPrivate) runCatching { files.reference(target.uri) }.getOrNull() else null\n            post {\n                item.state = DownloadItem.State.DONE\n                remember(item, reference)\n            }'),
        ('            post { item.state = if (cancelled) DownloadItem.State.CANCELLED else DownloadItem.State.FAILED }',
         '            post {\n                item.state = if (cancelled) DownloadItem.State.CANCELLED else DownloadItem.State.FAILED\n                remember(item, null)\n            }'),
        ('    private fun post(block: () -> Unit) {',
         '''    private fun remember(item: DownloadItem, reference: DownloadFiles.Reference?) {
        if (item.isPrivate) return
        ledger.add(SavedDownload(item.id, reference?.name ?: item.name, item.received, item.time,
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

    private fun post(block: () -> Unit) {'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('onDownload = downloads?.let { controller -> controller::offer },',
         'onDownload = downloads?.let { controller -> { response -> controller.offer(response, privateMode) } },'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('                    FindButton(tab)\n', '                    FindButton(tab)\n                    DownloadsButton(downloads)\n'),
    ]),
])
