"""Delete exact files created by each test, never filename-prefix matches from older downloads."""
from patch_support import apply

apply([("app/src/androidTest/java/com/voidhorizon/browser/DownloadsTest.kt", [
    ('import org.junit.After', 'import org.junit.After\nimport org.junit.Before'),
    ('    private val created = mutableListOf<String>()',
     '''    private val created = mutableListOf<String>() // Names used by read-only assertions only.
    private var beforeIds = emptySet<String>()

    @Before
    fun snapshotItems() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet() }
    }'''),
    ('''        created.forEach { name -> ownEntries(name).forEach { resolver.delete(it, null, null) } }
        compose.runOnIdle { app.downloads().items.toList().forEach { app.downloads().dismiss(it) } }''',
     '''        val mine = compose.runOnIdle { app.downloads().items.filter { it.id !in beforeIds } }
        mine.forEach { item -> item.uri?.let { resolver.delete(it, null, null) } }
        compose.runOnIdle {
            mine.forEach { item ->
                app.downloads().ledger.records.find { it.id == item.id }?.let { app.downloads().removeRecord(it) }
                app.downloads().dismiss(item)
            }
        }
        app.downloads().ledger.awaitWrites()'''),
    ('"${MediaStore.Downloads.DISPLAY_NAME} LIKE ?"',
     '"${MediaStore.Downloads.DISPLAY_NAME} LIKE ? AND ${MediaStore.Downloads.OWNER_PACKAGE_NAME} = ?"'),
    ('arrayOf("$stem%")', 'arrayOf("$stem%", InstrumentationRegistry.getInstrumentation().targetContext.packageName)'),
])])
