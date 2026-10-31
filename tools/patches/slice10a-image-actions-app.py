"""Slice 10a: long-press Download image / Copy image. The app asks Shield (CHECK) before an
anonymous Gecko fetch; a downloaded image becomes an ordinary download offer, a copied one a
content URI on the clipboard (FileProvider, private copies deleted with the session).
New files (written separately): shield/FetchCheck.kt, download/ImageRules.kt,
download/CopiedImages.kt, download/ImageFetch.kt, res/xml/copied_images.xml."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/shield/ShieldController.kt", [
        ('''    private var pendingRequest: Int? = null
''', '''    private var pendingRequest: Int? = null
    /** Slice 10a: open CHECKs for app image fetches (asked address, callback), at most [MAX_CHECKS]. */
    private val checks = mutableMapOf<Int, Pair<String, (FetchCheck) -> Unit>>()
'''),
        ('''        connected = true
        inspector.reset()
''', '''        connected = true
        inspector.reset()
        failChecks()
'''),
        ('''                    "REQUEST" -> inspector.onEvent(json)
''', '''                    "REQUEST" -> inspector.onEvent(json)
                    "CHECK_RESULT" -> checks.remove(json.optInt("request", -1))?.let { (asked, done) ->
                        done(FetchCheck.parse(json.optString("decision"), json.optString("url").takeIf { json.has("url") }, asked))
                    }
'''),
        ('''                connected = false
                inspector.reset()
''', '''                connected = false
                inspector.reset()
                failChecks()
'''),
        ('''    /** Balanced or Strict for every tab, private ones included; sent in INIT before the first page. */
''', '''    /**
     * Slice 10a: may the app fetch [url] for [page]? Shield decides it as the page's own image
     * request. [done] runs once on the main thread; no answer within 5 s means Unavailable.
     */
    fun check(page: PageProtection, url: String, done: (FetchCheck) -> Unit) {
        val channel = port
        if (channel == null || checks.size >= MAX_CHECKS) return done(FetchCheck.Unavailable)
        val request = ++nextRequest
        checks[request] = url to done
        channel.postMessage(JSONObject().put("command", "CHECK").put("request", request).put("tabId", page.tabId)
            .put("generation", page.generation).put("private", page.private).put("url", url))
        main.postDelayed({ checks.remove(request)?.second?.invoke(FetchCheck.Unavailable) }, 5_000)
    }

    /** A port change answers every open CHECK with Unavailable: nothing is fetched on a stale answer. */
    private fun failChecks() {
        val open = checks.values.toList()
        checks.clear()
        open.forEach { (_, done) -> main.post { done(FetchCheck.Unavailable) } }
    }

    /** Balanced or Strict for every tab, private ones included; sent in INIT before the first page. */
'''),
        ('''        private const val KEY_STRICT = "strict"
''', '''        private const val KEY_STRICT = "strict"
        private const val MAX_CHECKS = 4
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/download/DownloadController.kt", [
        ('''    val files = DownloadFiles(context)
''', '''    val files = DownloadFiles(context)
    /** Slice 10a: the picture Copy image last put on the clipboard. */
    val copiedImages = CopiedImages(context)
'''),
        ('''    /** From a tab's ContentDelegate.onExternalResponse. One offer at a time: a page cannot stack prompts. */
    fun offer(response: WebResponse, isPrivate: Boolean = false) {
''', '''    /**
     * From a tab's ContentDelegate.onExternalResponse, or a long-press Download image (Slice 10a).
     * One offer at a time: a page cannot stack prompts. False (body closed) when refused.
     */
    fun offer(response: WebResponse, isPrivate: Boolean = false): Boolean {
'''),
        ('''            closeQuietly(body)
            return
        }
        val headers = response.headers.mapKeys { it.key.lowercase() }
''', '''            closeQuietly(body)
            return false
        }
        val headers = response.headers.mapKeys { it.key.lowercase() }
'''),
        ('''        pending = PendingDownload(name, mime, size, host, DownloadNames.risky(name, mime), body, isPrivate)
    }
''', '''        pending = PendingDownload(name, mime, size, host, DownloadNames.risky(name, mime), body, isPrivate)
        return true
    }
'''),
        ('''        items.forEach { if (it.isPrivate) it.forgetWhenDone = true }
    }
''', '''        items.forEach { if (it.isPrivate) it.forgetWhenDone = true }
        copiedImages.endPrivateSession() // Slice 10a: a private Copy image no longer pastes.
    }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''    data object OpenTabLimit : TabNotice
}
''', '''    data object OpenTabLimit : TabNotice

    /** Slice 10a: progress or outcome of a long-press Download image / Copy image. */
    data class Image(val kind: ImageNotice, val code: Int = 0) : TabNotice
}

/** What a long-press image fetch reports (Slice 10a); [HTTP_ERROR] carries the status code. */
enum class ImageNotice {
    FETCHING, COPIED, BLOCKED, SHIELD_UNAVAILABLE, PAGE_CHANGED, INSECURE, HTTP_ERROR, FAILED,
    NOT_COPYABLE, TOO_LARGE, BUSY, DOWNLOAD_WAITING,
}
'''),
        ('''        notice = if (tab == null) TabNotice.OpenTabLimit else TabNotice.OpenedInTab(tab)
    }
''', '''        notice = if (tab == null) TabNotice.OpenTabLimit else TabNotice.OpenedInTab(tab)
    }

    /** Slice 10a: an image fetch's progress or outcome; nothing once the tab closed. */
    fun notifyImage(kind: ImageNotice, code: Int = 0) {
        if (open) notice = TabNotice.Image(kind, code)
    }

    /** Clears only an image fetch's notice, never another one shown since. */
    fun clearImageNotice() {
        if (notice is TabNotice.Image) notice = null
    }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/LinkMenu.kt", [
        ('''    enum class Action { OPEN_TAB, OPEN_PRIVATE_TAB, COPY_LINK, COPY_LINK_TEXT, OPEN_IMAGE, COPY_IMAGE }
''', '''    /** COPY_IMAGE copies the picture (Slice 10a); COPY_IMAGE_ADDRESS its address (Slice 2). */
    enum class Action {
        OPEN_TAB, OPEN_PRIVATE_TAB, COPY_LINK, COPY_LINK_TEXT, OPEN_IMAGE, DOWNLOAD_IMAGE, COPY_IMAGE, COPY_IMAGE_ADDRESS,
    }
'''),
        ('''            add(Action.OPEN_IMAGE)
            add(Action.COPY_IMAGE)
''', '''            add(Action.OPEN_IMAGE)
            add(Action.DOWNLOAD_IMAGE)
            add(Action.COPY_IMAGE)
            add(Action.COPY_IMAGE_ADDRESS)
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/LinkMenuDialog.kt", [
        ('''import com.voidhorizon.browser.browser.TabManager
''', '''import com.voidhorizon.browser.browser.TabManager
import com.voidhorizon.browser.download.ImageFetch
'''),
        ('''fun LinkMenuDialog(tab: BrowserTab, tabs: TabManager) {
    val menu = tab.linkMenu ?: return
    val context = LocalContext.current
    val actions = menu.actions(tab.isPrivate)
''', '''fun LinkMenuDialog(tab: BrowserTab, tabs: TabManager, images: ImageFetch?) {
    val menu = tab.linkMenu ?: return
    val context = LocalContext.current
    val actions = menu.actions(tab.isPrivate).filter { images != null || it !in FETCHES }
'''),
        ('''                        perform(action, menu, tab, tabs, context)
''', '''                        perform(action, menu, tab, tabs, images, context)
'''),
        ('''private val COPIES = setOf(Action.COPY_LINK, Action.COPY_LINK_TEXT, Action.COPY_IMAGE)
''', '''private val COPIES = setOf(Action.COPY_LINK, Action.COPY_LINK_TEXT, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS)

/** Slice 10a: actions that fetch the picture again (ImageFetch). */
private val FETCHES = setOf(Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE)
'''),
        ('''    Action.COPY_IMAGE -> "Copy image address"
}
''', '''    Action.DOWNLOAD_IMAGE -> "Download image"
    Action.COPY_IMAGE -> "Copy image"
    Action.COPY_IMAGE_ADDRESS -> "Copy image address"
}
'''),
        ('''    Action.COPY_IMAGE -> "ctx_copy_image"
}
''', '''    Action.DOWNLOAD_IMAGE -> "ctx_download_image"
    Action.COPY_IMAGE -> "ctx_copy_picture"
    Action.COPY_IMAGE_ADDRESS -> "ctx_copy_image"
}
'''),
        ('''private fun perform(action: Action, menu: LinkMenu, tab: BrowserTab, tabs: TabManager, context: Context) {
''', '''private fun perform(action: Action, menu: LinkMenu, tab: BrowserTab, tabs: TabManager, images: ImageFetch?, context: Context) {
'''),
        ('''        Action.COPY_IMAGE -> menu.image?.let { copy(context, "Image address", it, tab.isPrivate) }
''', '''        Action.DOWNLOAD_IMAGE -> menu.image?.let { images?.start(tab, it, ImageFetch.Purpose.DOWNLOAD) }
        Action.COPY_IMAGE -> menu.image?.let { images?.start(tab, it, ImageFetch.Purpose.COPY) }
        Action.COPY_IMAGE_ADDRESS -> menu.image?.let { copy(context, "Image address", it, tab.isPrivate) }
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''import com.voidhorizon.browser.download.DownloadController
''', '''import com.voidhorizon.browser.download.DownloadController
import com.voidhorizon.browser.download.ImageFetch
import com.voidhorizon.browser.browser.ImageNotice
'''),
        ('''    LinkMenuDialog(tab, tabs)
''', '''    // Slice 10a: Download image / Copy image, one fetch at a time.
    val images = remember(engine, downloads) { ImageFetch(engine, downloads) }
    LinkMenuDialog(tab, tabs, images)
'''),
        ('''        TabNotice.OpenTabLimit -> stringResource(R.string.notice_open_tab_limit, TabManager.MAX_TABS)
''', '''        TabNotice.OpenTabLimit -> stringResource(R.string.notice_open_tab_limit, TabManager.MAX_TABS)
        is TabNotice.Image -> imageMessage(notice)
'''),
        ('''        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }
    }
''', '''        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }
    }
    if (notice is TabNotice.Image && notice.kind != ImageNotice.FETCHING) {
        LaunchedEffect(notice) { kotlinx.coroutines.delay(8_000); onDismiss() }
    }
'''),
        ('''/**
 * BUG-017: in page fullscreen the system bars hide''', '''@Composable
private fun imageMessage(notice: TabNotice.Image): String = when (notice.kind) {
    ImageNotice.FETCHING -> stringResource(R.string.notice_image_fetching)
    ImageNotice.COPIED -> stringResource(R.string.notice_image_copied)
    ImageNotice.BLOCKED -> stringResource(R.string.notice_image_blocked)
    ImageNotice.SHIELD_UNAVAILABLE -> stringResource(R.string.notice_image_shield)
    ImageNotice.PAGE_CHANGED -> stringResource(R.string.notice_image_page_changed)
    ImageNotice.INSECURE -> stringResource(R.string.notice_image_insecure)
    ImageNotice.HTTP_ERROR -> stringResource(R.string.notice_image_http, notice.code)
    ImageNotice.FAILED -> stringResource(R.string.notice_image_failed)
    ImageNotice.NOT_COPYABLE -> stringResource(R.string.notice_image_not_copyable)
    ImageNotice.TOO_LARGE -> stringResource(R.string.notice_image_too_large)
    ImageNotice.BUSY -> stringResource(R.string.notice_image_busy)
    ImageNotice.DOWNLOAD_WAITING -> stringResource(R.string.notice_image_download_waiting)
}

/**
 * BUG-017: in page fullscreen the system bars hide'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="notice_open_tab_limit">No more tabs can be opened (limit: %1$d). Close a tab and try again.</string>
''', '''    <string name="notice_open_tab_limit">No more tabs can be opened (limit: %1$d). Close a tab and try again.</string>
    <!-- Slice 10a: long-press Download image / Copy image. -->
    <string name="notice_image_fetching">Getting the image…</string>
    <string name="notice_image_copied">Image copied.</string>
    <string name="notice_image_blocked">Horizon Shield blocks this image, so it was not fetched.</string>
    <string name="notice_image_shield">Horizon Shield could not check this image, so it was not fetched.</string>
    <string name="notice_image_page_changed">The page changed. Long-press the image again.</string>
    <string name="notice_image_insecure">This image can only be fetched over a secure (HTTPS) connection.</string>
    <string name="notice_image_http">The site did not send the image (HTTP %1$d). Images are fetched without your cookies or sign-in.</string>
    <string name="notice_image_failed">Could not get the image. Check the connection and try again.</string>
    <string name="notice_image_not_copyable">Only PNG, JPEG, GIF and WebP images can be copied. Use Download image instead.</string>
    <string name="notice_image_too_large">This image is larger than 10 MB, so it cannot be copied. Use Download image instead.</string>
    <string name="notice_image_busy">Another image is still being fetched. Try again in a moment.</string>
    <string name="notice_image_download_waiting">Answer the download that is waiting first, then try again.</string>
'''),
    ]),
    ("app/src/main/AndroidManifest.xml", [
        ('''            android:foregroundServiceType="mediaPlayback" />
    </application>
''', '''            android:foregroundServiceType="mediaPlayback" />

        <!--
            Slice 10a: Copy image shares only the picture it just copied (cache/copied-images),
            through a temporary read grant to the app that pastes it. Not exported.
        -->
        <provider
            android:name="androidx.core.content.FileProvider"
            android:authorities="${applicationId}.images"
            android:exported="false"
            android:grantUriPermissions="true">
            <meta-data
                android:name="android.support.FILE_PROVIDER_PATHS"
                android:resource="@xml/copied_images" />
        </provider>
    </application>
'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/LinkMenuTest.kt", [
        ('''assertEquals(listOf(Action.OPEN_IMAGE, Action.COPY_IMAGE), image.actions(false))''',
         '''assertEquals(listOf(Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), image.actions(false))
        // Private tabs keep every image action (owner decision 2026-10-31: Copy image is marked sensitive).
        assertEquals(image.actions(false), image.actions(true))'''),
        ('''Action.OPEN_IMAGE, Action.COPY_IMAGE), both.actions(false))''',
         '''Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), both.actions(false))'''),
        ('''assertEquals(listOf(Action.OPEN_IMAGE, Action.COPY_IMAGE), longImage.actions(false))''',
         '''assertEquals(listOf(Action.OPEN_IMAGE, Action.DOWNLOAD_IMAGE, Action.COPY_IMAGE, Action.COPY_IMAGE_ADDRESS), longImage.actions(false))'''),
    ]),
])
