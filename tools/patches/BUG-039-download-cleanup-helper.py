"""Use the regression-tested exact cleanup; cancel only this test's new transfers."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/DownloadsTest.kt", [
    ('''        compose.runOnIdle {
            app.downloads().decline()
            app.downloads().items.toList().forEach { app.downloads().cancel(it) }
        }
        SystemClock.sleep(500)
        val mine = compose.runOnIdle { app.downloads().items.filter { it.id !in beforeIds } }
        mine.forEach { item -> item.uri?.let { resolver.delete(it, null, null) } }
        compose.runOnIdle {
            mine.forEach { item ->
                app.downloads().ledger.records.find { it.id == item.id }?.let { app.downloads().removeRecord(it) }
                app.downloads().dismiss(item)
            }
        }
        app.downloads().ledger.awaitWrites()''',
     '        DownloadTestCleanup.after(app.downloads(), beforeIds)'),
])])
