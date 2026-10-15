"""Preserve even a full owner's journal around fixture runs; late callbacks cannot overwrite it."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/download/DownloadLedger.kt", [
        ('    private val writer = Executors.newSingleThreadExecutor()',
         '    private var saving = true\n    private val writer = Executors.newSingleThreadExecutor()'),
        ('if (readOnly || !DownloadLedgerRules.valid(record)) return', 'if (!saving || readOnly || !DownloadLedgerRules.valid(record)) return'),
        ('if (!readOnly && records.removeAll { it.id == id }) save()', 'if (saving && !readOnly && records.removeAll { it.id == id }) save()'),
        ('    /** Test/support barrier, called off the main thread. */',
         '    /** Run guard: stop late callbacks from changing the restored owner journal. */\n    fun stopSaving() { saving = false }\n\n    /** Test/support barrier, called off the main thread. */'),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
        ('        OwnerSessionGuard.snapshot()', '        OwnerSessionGuard.snapshot()\n        OwnerDownloadGuard.snapshot()'),
        ('        OwnerSessionGuard.restore()', '        OwnerDownloadGuard.restore()\n        OwnerSessionGuard.restore()'),
    ]),
])
