"""Keep every active transfer cancellable and bound accepted work at twenty."""
from patch_support import apply

apply([("app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt", [
    ('response.statusCode !in 200..299) {',
     'response.statusCode !in 200..299 ||\n            items.count { it.state == DownloadItem.State.RUNNING } >= MAX_ITEMS) {'),
    ('        while (items.size > MAX_ITEMS) items.removeAt(items.lastIndex)',
     '''        // BUG-038: an active transfer must never lose its Cancel control.
        while (items.size > MAX_ITEMS) {
            val index = items.indexOfLast { it.state != DownloadItem.State.RUNNING }
            check(index >= 0)
            items.removeAt(index)
        }'''),
])])
