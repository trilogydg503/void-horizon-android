package com.voidhorizon.browser

import android.content.*
import android.database.Cursor
import android.net.Uri
import android.os.ParcelFileDescriptor
import android.os.SystemClock
import android.view.*
import androidx.activity.compose.setContent
import androidx.compose.material3.MaterialTheme
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.media.MediaPlaybackService
import com.voidhorizon.browser.profile.*
import com.voidhorizon.browser.ui.BookmarkImportPreview
import org.junit.*
import org.junit.Assert.*
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.io.File
import java.util.concurrent.atomic.AtomicReference

@RunWith(AndroidJUnit4::class)
class BookmarkImportPhoneTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val store get() = app.bookmarks()
    private lateinit var temp: File
    private var originalIds = setOf<String>()
    private var originalGroups = setOf<String>()
    @Before fun prepare() {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active }
        originalIds = store.bookmarks.map { it.id }.toSet()
        originalGroups = store.folders.map { it.id }.toSet()
        temp = File(compose.activity.cacheDir, "import-test-${System.nanoTime()}").apply { mkdirs() }
    }
    @After fun cleanup() {
        compose.runOnIdle {
            if (app.media().active) app.media().stop()
            store.bookmarks.filter { it.id !in originalIds }.map { it.id }.forEach(store::remove)
            store.folders.filter { it.id !in originalGroups }.map { it.id }.forEach(store::removeFolder)
        }
        temp.deleteRecursively()
    }
    private fun parse(text: String) = BookmarkImport.parse(("<!DOCTYPE NETSCAPE-Bookmark-file-1>\n" + text).toByteArray())
    private fun preview(data: BookmarkImport.Parsed, target: BookmarkStore = store): AtomicReference<Boolean?> {
        val result = AtomicReference<Boolean?>(null)
        compose.runOnUiThread { compose.activity.setContent { MaterialTheme { BookmarkImportPreview(data, target) { result.set(it) } } } }
        compose.onNodeWithTag("bookmark_import_preview").assertExists()
        return result
    }

    @Test fun cancelPreviewNeverWritesAndEntitiesStayPlainText() {
        val target = BookmarkStore(temp)
        target.add("https://existing.example/", "Existing")
        val bytes = File(temp, BookmarkStore.FILE).readBytes()
        val data = parse("<DL><A HREF='https://new.example/'>&lt;script&gt;plain&lt;/script&gt;</A><A HREF='javascript:x'>bad</A></DL>")
        preview(data, target)
        compose.onNodeWithTag("bookmark_import_cancel").performClick()
        assertArrayEquals(bytes, File(temp, BookmarkStore.FILE).readBytes())
        assertEquals(1, target.bookmarks.size)
    }

    @Test fun confirmSavesAllAtOnceWithoutOpeningAnyImportedAddress() {
        val control = "http://localhost:8711/history/page.html?run=bmimport-control"
        compose.runOnIdle { app.tab().submit(control) }
        compose.waitUntil(20_000) { app.tab().title == "history bmimport-control" && !app.tab().loading }
        compose.runOnIdle { store.add("https://existing.example/", "Owner title") }
        val data = parse("""<DL><A HREF="https://existing.example/">Do not overwrite</A>
            <H3>Imported</H3><DL><A HREF="http://localhost:8711/history/page.html?run=bmimport-never-open">New</A>
            <A HREF="https://abc.onion/">skip</A><A HREF="javascript:alert(1)">skip</A></DL></DL>""")
        val result = preview(data)
        FailureCapture.capture("bookmark-import-preview", compose, compose.activity)
        compose.onNodeWithTag("bookmark_import_confirm").performClick()
        assertEquals(true, result.get())
        assertEquals("Owner title", store.find("https://existing.example/")!!.title)
        assertNotNull(store.find("http://localhost:8711/history/page.html?run=bmimport-never-open"))
        assertEquals(control, app.tab().url)
        val reloaded = BookmarkStore(File(compose.activity.filesDir, "profile"))
        assertEquals(store.bookmarks.toList(), reloaded.bookmarks.toList())
        assertEquals(store.folders.toList(), reloaded.folders.toList())
    }

    @Test fun writeFailureAndStalePreviewNeverPublishPartialImports() {
        val prefix = "https://é.example/"
        val boundary = prefix + "a".repeat(BookmarkRules.MAX_URL - prefix.length)
        assertEquals(1, parse("<A HREF='$boundary'>Too long after IDN normalization</A>").unsafe)
        val target = BookmarkStore(temp)
        target.add("https://before.example/", "Before")
        val data = parse("<DL><H3>Group</H3><DL><A HREF='https://after.example/'>After</A></DL></DL>")
        val plan = BookmarkImport.plan(data, target.bookmarks, target.folders)
        val bytes = File(temp, BookmarkStore.FILE).readBytes()
        File(temp, BookmarkStore.FILE + ".tmp").mkdir()
        assertFalse(target.import(plan))
        assertArrayEquals(bytes, File(temp, BookmarkStore.FILE).readBytes())
        assertEquals(plan.before, target.bookmarks.toList())
        assertEquals(plan.beforeFolders, target.folders.toList())
        val recovery = File(temp, BookmarkStore.BACKUP_V1).apply { writeText("partial old recovery copy") }
        assertFalse(target.import(plan))
        assertArrayEquals(bytes, File(temp, BookmarkStore.FILE).readBytes())
        assertEquals("partial old recovery copy", recovery.readText())
        recovery.delete() // synthetic fixture only
        target.add("https://intervening.example/", "Other edit")
        assertFalse(target.import(plan))
        val future = File(temp, "future").apply { mkdirs() }
        File(future, BookmarkStore.FILE).writeText("""{"version":3,"bookmarks":[],"folders":[]}""")
        assertFalse(BookmarkStore(future).import(BookmarkImport.plan(data, emptyList(), emptyList())))
    }

    @Test fun selectedContentDocumentIsReadWithoutAProviderOrPermissionInTheReleaseApp() {
        val source = File(temp, "chosen.html").apply { writeText("<!DOCTYPE NETSCAPE-Bookmark-file-1><DL><A HREF='https://chosen.example/'>Chosen</A></DL>") }
        val provider = object : ContentProvider() {
            override fun onCreate() = true
            override fun openFile(uri: Uri, mode: String) = ParcelFileDescriptor.open(source, ParcelFileDescriptor.MODE_READ_ONLY)
            override fun getType(uri: Uri) = "text/html"
            override fun query(uri: Uri, projection: Array<out String>?, selection: String?, args: Array<out String>?, sort: String?): Cursor? = null
            override fun insert(uri: Uri, values: ContentValues?): Uri? = null
            override fun delete(uri: Uri, selection: String?, args: Array<out String>?) = 0
            override fun update(uri: Uri, values: ContentValues?, selection: String?, args: Array<out String>?) = 0
        }
        // Local provider object only: no manifest registration or other-app interaction.
        provider.attachInfo(compose.activity, android.content.pm.ProviderInfo().apply { authority = "vh-import.test"; exported = false })
        val resolver = ContentResolver.wrap(provider)
        val parsed = BookmarkImportFile.read(resolver, Uri.parse("content://vh-import.test/chosen"))
        assertEquals("https://chosen.example/", parsed.entries.single().url)
        assertThrows(IllegalArgumentException::class.java) { BookmarkImportFile.read(resolver, Uri.fromFile(source)) }
    }

    @Test fun importingDoesNotReloadOrStopUserStartedPlayback() {
        compose.runOnIdle { app.tab().submit("http://localhost:8711/media-bg.html?run=bmimport-media") }
        compose.waitUntil(20_000) { app.tab().title == "media bmimport-media" && !app.tab().loading }
        val location = IntArray(2)
        val view = compose.runOnIdle { gecko(compose.activity.window.decorView)!!.also { it.getLocationOnScreen(location) } }
        val x = location[0] + view.width / 2f
        val y = location[1] + 60f * view.resources.displayMetrics.density
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val down = SystemClock.uptimeMillis()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, x, y, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, x, y, 0))
        compose.waitUntil(20_000) { app.media().playing && MediaPlaybackService.running }
        val data = parse("<DL>" + (1..100).joinToString("") { "<A HREF='https://import.example/$it'>Imported $it</A>" } + "</DL>")
        compose.runOnIdle { assertTrue(store.import(BookmarkImport.plan(data, store.bookmarks, store.folders))) }
        SystemClock.sleep(6_000)
        assertTrue(app.media().playing && MediaPlaybackService.running)
        assertEquals("media bmimport-media", app.tab().title)
        compose.runOnIdle { app.media().stop() }
        compose.waitUntil(10_000) { !app.media().active && !MediaPlaybackService.running }
    }
    private fun gecko(view: View): GeckoView? = when (view) {
        is GeckoView -> view
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { gecko(view.getChildAt(it)) }
        else -> null
    }
}
