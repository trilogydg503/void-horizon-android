"""Capture both list sections in one composition snapshot; use distinct lifecycle keys."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/ui/DownloadsPanel.kt", [
    ('            val running = downloads.items.filter { !it.isPrivate && it.state == DownloadItem.State.RUNNING }',
     '''            // BUG-040: LazyColumn measures later. Do not mix a captured running list with live records.
            val completed = downloads.ledger.records.toList()
            val running = downloads.items.filter { !it.isPrivate && it.state == DownloadItem.State.RUNNING }'''),
    ('if (running.isEmpty() && downloads.ledger.records.isEmpty())', 'if (running.isEmpty() && completed.isEmpty())'),
    ('items(running, key = { it.id })', 'items(running, key = { "active/${it.id}" })'),
    ('items(downloads.ledger.records, key = { it.id })', 'items(completed, key = { "saved/${it.id}" })'),
])])
