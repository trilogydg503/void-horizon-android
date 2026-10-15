"""BUG-047: private download names show only in private tabs and end with the private session."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt", [
        ('    internal var body: InputStream? = null\n}',
         '    internal var body: InputStream? = null\n\n'
         '    /** BUG-047: the private session ended while this private transfer ran (main thread). */\n'
         '    internal var forgetWhenDone = false\n}'),
        ('                item.state = DownloadItem.State.DONE\n                remember(item, reference)\n            }',
         '                item.state = DownloadItem.State.DONE\n                remember(item, reference)\n'
         '                if (item.forgetWhenDone) items.remove(item)\n            }'),
        ('                remember(item, null)\n            }',
         '                remember(item, null)\n                if (item.forgetWhenDone) items.remove(item)\n            }'),
        ('    fun dismissActionProblem() { actionProblem = false }',
         '''    fun dismissActionProblem() { actionProblem = false }

    /**
     * BUG-047: the last private tab closed. Its pending offer is declined and finished private
     * items are forgotten. A running private transfer keeps its Cancel control in private tabs
     * and is forgotten when it ends; the saved file stays in Download, as disclosed.
     */
    fun endPrivateSession() {
        if (pending?.isPrivate == true) decline()
        items.removeAll { it.isPrivate && it.state != DownloadItem.State.RUNNING }
        items.forEach { if (it.isPrivate) it.forgetWhenDone = true }
    }'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/DownloadsUi.kt", [
        ('/** The most recent download: progress with Cancel, or its outcome with Dismiss. */\n@Composable\n'
         'fun DownloadStatus(downloads: DownloadController) {\n    val item = downloads.items.firstOrNull() ?: return',
         '/**\n * The most recent download of the selected tab\'s mode: progress with Cancel, or its outcome\n'
         ' * with Dismiss. BUG-047: private download names never show in normal tabs.\n */\n@Composable\n'
         'fun DownloadStatus(downloads: DownloadController, privateMode: Boolean) {\n'
         '    val item = downloads.items.firstOrNull { it.isPrivate == privateMode } ?: return'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('DownloadStatus(downloads)', 'DownloadStatus(downloads, tab.isPrivate)'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('        tab.close()\n        if (tabs.isEmpty())',
         '        tab.close()\n'
         '        if (tab.isPrivate && tabs.none { it.isPrivate }) downloads?.endPrivateSession()\n'
         '        if (tabs.isEmpty())'),
    ]),
])
