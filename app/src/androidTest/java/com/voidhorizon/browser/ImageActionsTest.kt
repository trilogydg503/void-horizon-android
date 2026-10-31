package com.voidhorizon.browser

import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.net.Uri
import android.os.Build
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewConfiguration
import android.view.ViewGroup
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.ImageNotice
import com.voidhorizon.browser.browser.TabNotice
import com.voidhorizon.browser.download.DownloadItem
import com.voidhorizon.browser.download.ImageFetch
import com.voidhorizon.browser.download.ImageFetch.Purpose
import com.voidhorizon.browser.engine.ShieldStatus
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.io.File
import java.io.FileNotFoundException
import java.net.URLEncoder

/**
 * Slice 10a: long-press Download image / Copy image against tools/fixtures/context_server.py
 * (port 8724; origins localhost:8724 and 127.0.0.1:8724). The server log
 * (verify_image_actions.py) proves each app fetch arrived without cookies or Referer and that
 * what Shield blocks never arrived. Menu cases use real long-presses; the remaining rules are
 * driven through ImageFetch directly. The phone's clipboard is saved first and put back.
 */
@RunWith(AndroidJUnit4::class)
class ImageActionsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val context get() = InstrumentationRegistry.getInstrumentation().targetContext
    private val owned = mutableListOf<BrowserTab>()
    private var clipboardSaved = false
    private var savedClip: ClipData? = null
    private var beforeIds = emptySet<String>()

    @Before fun before() {
        compose.runOnIdle { beforeIds = app.downloads().items.map { it.id }.toSet(); savedClip = clipboard().primaryClip; clipboardSaved = true }
    }

    @After fun cleanup() {
        compose.runOnIdle {
            owned.toList().forEach { if (it.open) app.tabs().close(it) }
            if (clipboardSaved) clipboard().let { manager -> savedClip?.let(manager::setPrimaryClip) ?: manager.clearPrimaryClip() }
        }
        DownloadTestCleanup.after(app.downloads(), beforeIds)
    }

    private fun clipboard() = compose.activity.getSystemService(ClipboardManager::class.java)!!

    private fun clipUri(): Uri? = compose.runOnIdle { clipboard().primaryClip?.getItemAt(0)?.uri }

    private fun open(path: String, privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8724/$path") } }
        compose.waitUntil(20_000) { (tab.title.endsWith(" ready") || tab.title.startsWith("done ")) && !tab.loading }
        // CHECK needs the page bound to Shield (its tab id and document generation).
        compose.waitUntil(10_000) { compose.runOnIdle { tab.protection.state?.url == tab.url } }
        return tab
    }

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    private fun noMenu() = compose.onAllNodesWithTag("ctx_menu").fetchSemanticsNodes().isEmpty()

    private fun has(tag: String) = compose.onAllNodesWithTag(tag).fetchSemanticsNodes().isNotEmpty()

    /** A real long-press on the fixture image (the rgb(11, 61, 46) stage), then the menu. */
    private fun menuFor(path: String, privateMode: Boolean = false): BrowserTab {
        val tab = open(path, privateMode)
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60f * view.resources.displayMetrics.density).toInt()
                val ready = y < bitmap.height && bitmap.getPixel(4, y) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle(); ready
            }
        }
        check(noMenu())
        val xy = IntArray(2)
        val point = compose.runOnIdle {
            view.getLocationOnScreen(xy)
            (xy[0] + view.width / 3f) to (xy[1] + 60f * view.resources.displayMetrics.density)
        }
        val down = SystemClock.uptimeMillis()
        val hold = ViewConfiguration.getLongPressTimeout() + 500L
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, point.first, point.second, 0))
        SystemClock.sleep(hold)
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + hold, MotionEvent.ACTION_UP, point.first, point.second, 0))
        compose.waitUntil(10_000) { has("ctx_menu") }
        return tab
    }

    private fun readBytes(uri: Uri): ByteArray = context.contentResolver.openInputStream(uri)!!.use { it.readBytes() }

    private fun isPng(bytes: ByteArray) = bytes.size > 8 && bytes[0] == 0x89.toByte() && bytes[1] == 'P'.code.toByte()

    /** Runs one direct fetch to completion; the tab's notice afterwards (null: success, nothing to say). */
    private fun fetch(images: ImageFetch, tab: BrowserTab, url: String, purpose: Purpose, starts: Boolean = true): TabNotice? {
        compose.runOnIdle { images.start(tab, url, purpose); assertEquals("started", starts, images.active) }
        compose.waitUntil(50_000) { compose.runOnIdle { !images.active } }
        return compose.runOnIdle { tab.notice }
    }

    private fun image(kind: ImageNotice, code: Int = 0) = TabNotice.Image(kind, code)

    private fun enc(s: String) = URLEncoder.encode(s, "UTF-8")

    @Test fun downloadImageFromTheMenuIsAnOrdinaryDownload() {
        menuFor("link.html?run=ia-dl&kind=image")
        compose.onNodeWithTag("ctx_download_image").assertTextEquals("Download image").performClick()
        compose.waitUntil(30_000) { app.downloads().pending != null }
        val pending = compose.runOnIdle { app.downloads().pending!! }
        assertEquals("img.png", pending.name)
        assertEquals("image/png", pending.mime)
        assertEquals("localhost", pending.host)
        assertFalse(pending.isPrivate || pending.risky)
        compose.onNodeWithTag("download_accept").performClick()
        val item = compose.runOnIdle { app.downloads().items.first() }
        compose.waitUntil(20_000) { item.state == DownloadItem.State.DONE }
        assertTrue("Saved the picture's own bytes", isPng(readBytes(item.uri!!)))
    }

    @Test fun copyImagePutsThePictureOnTheClipboard() {
        val tab = menuFor("link.html?run=ia-copy&kind=image")
        for (tag in listOf("ctx_open_image", "ctx_download_image", "ctx_copy_picture", "ctx_copy_image")) assertTrue(tag, has(tag))
        compose.onNodeWithTag("ctx_copy_image").assertTextEquals("Copy image address")
        assertFalse("Normal tabs show no private note", has("ctx_private_note"))
        compose.onNodeWithTag("ctx_copy_picture").assertTextEquals("Copy image").performClick()
        compose.waitUntil(30_000) { clipUri()?.authority == "${context.packageName}.images" }
        val uri = clipUri()!!
        compose.runOnIdle {
            assertTrue(clipboard().primaryClip!!.description.hasMimeType("image/png"))
            assertNotEquals(true, clipboard().primaryClip!!.description.extras?.getBoolean(ClipDescription.EXTRA_IS_SENSITIVE))
            if (Build.VERSION.SDK_INT >= 33) assertNull("Android confirms the copy itself", tab.notice)
        }
        assertTrue(isPng(readBytes(uri)))
        // A second copy replaces the first file: the old clipboard entry no longer resolves.
        val images = compose.runOnIdle { ImageFetch(app.engine(), app.downloads()) }
        assertNull(fetch(images, tab, "http://127.0.0.1:8724/pic/photo?run=ia-copy&case=second", Purpose.COPY))
        val second = clipUri()!!
        assertNotEquals(uri, second)
        assertEquals("image/jpeg", context.contentResolver.getType(second))
        assertThrows(FileNotFoundException::class.java) { readBytes(uri) }
    }

    @Test fun shieldDecidesEveryHopAndOnlyImagesAreCopied() {
        val tab = open("link.html?run=ia-api&kind=image")
        val images = compose.runOnIdle { ImageFetch(app.engine(), app.downloads()) }
        val blocked = "http://127.0.0.1:8724/beacon.js?run=ia-blocked&case=direct"
        assertEquals(image(ImageNotice.BLOCKED), fetch(images, tab, blocked, Purpose.COPY))
        val hop2 = "http://127.0.0.1:8724/beacon.js?run=ia-redirect-blocked&case=hop2"
        assertEquals(image(ImageNotice.BLOCKED), fetch(images, tab,
            "http://localhost:8724/pic/redirect?run=ia-redirect-blocked&case=hop1&to=${enc(hop2)}", Purpose.DOWNLOAD))
        assertNull(compose.runOnIdle { app.downloads().pending })
        val ok = "http://127.0.0.1:8724/pic/ok.png?run=ia-redirect&case=hop2"
        assertNull(fetch(images, tab, "http://localhost:8724/pic/redirect?run=ia-redirect&case=hop1&to=${enc(ok)}", Purpose.COPY))
        assertTrue(isPng(readBytes(clipUri()!!)))
        assertEquals(image(ImageNotice.FAILED), fetch(images, tab, "http://localhost:8724/pic/loop?run=ia-loop&case=loop", Purpose.COPY))
        assertEquals(image(ImageNotice.HTTP_ERROR, 401),
            fetch(images, tab, "http://localhost:8724/pic/signin.png?run=ia-signin&case=direct", Purpose.DOWNLOAD))
        assertEquals(image(ImageNotice.NOT_COPYABLE),
            fetch(images, tab, "http://localhost:8724/pic/drawing.svg?run=ia-svg&case=direct", Purpose.COPY))
        assertEquals(image(ImageNotice.TOO_LARGE),
            fetch(images, tab, "http://localhost:8724/pic/big.png?run=ia-big&case=direct", Purpose.COPY))
        assertEquals(image(ImageNotice.INSECURE),
            fetch(images, tab, "http://cdn.vh-image.invalid/pic/ok.png?run=ia-insecure", Purpose.COPY, starts = false))
        // An extensionless JPEG downloads with the right extension; declining saves nothing.
        assertNull(fetch(images, tab, "http://127.0.0.1:8724/pic/photo?run=ia-photo&case=direct", Purpose.DOWNLOAD))
        compose.runOnIdle {
            assertEquals("photo.jpg", app.downloads().pending!!.name)
            assertEquals("127.0.0.1", app.downloads().pending!!.host)
        }
        // One offer at a time: a second image download waits for the first answer.
        assertEquals(image(ImageNotice.DOWNLOAD_WAITING),
            fetch(images, tab, "http://localhost:8724/pic/ok.png?run=ia-waiting&case=direct", Purpose.DOWNLOAD))
        compose.runOnIdle { app.downloads().decline() }
        // One fetch at a time.
        compose.runOnIdle {
            images.start(tab, "http://localhost:8724/pic/big.png?run=ia-busy&case=first", Purpose.COPY)
            images.start(tab, "http://localhost:8724/pic/ok.png?run=ia-busy&case=second", Purpose.COPY)
            assertEquals(image(ImageNotice.BUSY), tab.notice)
        }
        compose.waitUntil(50_000) { compose.runOnIdle { !images.active } }
    }

    @Test fun privateCopyIsSensitiveAndGoneWithTheSession() {
        val tab = menuFor("link.html?run=ia-private&kind=image", privateMode = true)
        assertFalse("No way out of the private session", has("ctx_open_tab"))
        for (tag in listOf("ctx_download_image", "ctx_copy_picture", "ctx_private_note")) assertTrue(tag, has(tag))
        compose.onNodeWithTag("ctx_copy_picture").performClick()
        compose.waitUntil(30_000) { clipUri()?.authority == "${context.packageName}.images" }
        val uri = clipUri()!!
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            assertTrue(compose.runOnIdle { clipboard().primaryClip!!.description.extras?.getBoolean(ClipDescription.EXTRA_IS_SENSITIVE) == true })
        }
        assertTrue(isPng(readBytes(uri)))
        val dir = File(context.cacheDir, "copied-images/private")
        assertEquals(1, dir.listFiles()?.size)
        compose.runOnIdle {
            assertTrue(app.tabs().tabs.count { it.isPrivate } == 1)
            app.tabs().close(tab)
        }
        compose.waitForIdle()
        assertTrue("Deleted with the private session", dir.listFiles().isNullOrEmpty())
        assertThrows(FileNotFoundException::class.java) { readBytes(uri) }
    }
}
