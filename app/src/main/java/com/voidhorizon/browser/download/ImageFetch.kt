package com.voidhorizon.browser.download

import android.annotation.SuppressLint
import android.content.ClipData
import android.content.ClipDescription
import android.content.ClipboardManager
import android.os.Build
import android.os.Handler
import android.os.Looper
import android.os.PersistableBundle
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.browser.ImageNotice
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.shield.FetchCheck
import com.voidhorizon.browser.shield.PageProtection
import org.mozilla.geckoview.GeckoWebExecutor
import org.mozilla.geckoview.WebRequest
import org.mozilla.geckoview.WebResponse
import java.util.concurrent.Executors

/**
 * Long-press Download image / Copy image (Slice 10a). GeckoView offers no "save image", so the
 * picture is fetched again through Gecko's own network stack, after Horizon Shield decided the
 * address as the page's own image request (CHECK). Owner decisions 2026-10-31: no cookies and
 * no Referer (anonymous), redirects followed by the app one hop at a time and each hop checked
 * again, and Copy image also in private tabs (marked sensitive, deleted with the session).
 * A downloaded image is an ordinary download: the same confirmation, folder and list.
 * One fetch at a time; everything runs on the main thread except reading the picture.
 */
class ImageFetch(private val engine: BrowserEngine, private val downloads: DownloadController) {
    enum class Purpose { DOWNLOAD, COPY }

    private val main = Handler(Looper.getMainLooper())
    private val reader = Executors.newSingleThreadExecutor()
    private var run = 0
    private var timeout: Runnable? = null

    /** A fetch is running; a second request is refused (BUSY) until it ends. */
    var active = false
        private set

    fun start(tab: BrowserTab, url: String, purpose: Purpose) {
        if (active) return tab.notifyImage(ImageNotice.BUSY)
        val page = tab.protection.state
        if (page == null || page.private != tab.isPrivate) return tab.notifyImage(ImageNotice.PAGE_CHANGED)
        if (!ImageRules.schemeAllowed(url, page.url)) return tab.notifyImage(ImageNotice.INSECURE)
        active = true
        val id = ++run
        tab.notifyImage(ImageNotice.FETCHING)
        timeout = Runnable { finish(id, tab, ImageNotice.FAILED) }.also { main.postDelayed(it, TIMEOUT_MS) }
        hop(id, tab, page, url, purpose, 0)
    }

    private fun hop(id: Int, tab: BrowserTab, page: PageProtection, url: String, purpose: Purpose, redirects: Int) {
        engine.protection.check(page, url) { result ->
            if (id != run) return@check
            val target = when (result) {
                is FetchCheck.Allowed -> result.url
                FetchCheck.Blocked -> return@check finish(id, tab, ImageNotice.BLOCKED)
                FetchCheck.PageChanged -> return@check finish(id, tab, ImageNotice.PAGE_CHANGED)
                FetchCheck.Invalid -> return@check finish(id, tab, ImageNotice.INSECURE)
                FetchCheck.Unavailable -> return@check finish(id, tab, ImageNotice.SHIELD_UNAVAILABLE)
            }
            fetch(target, tab.isPrivate).accept({ response ->
                if (response == null) return@accept finish(id, tab, ImageNotice.FAILED)
                if (id != run || !tab.open) return@accept close(response)
                val status = response.statusCode
                when {
                    ImageRules.isRedirect(status) -> {
                        val next = ImageRules.redirectTarget(target, status, header(response, "location"))
                        close(response)
                        when {
                            next == null || redirects >= ImageRules.MAX_REDIRECTS -> finish(id, tab, ImageNotice.FAILED)
                            !ImageRules.schemeAllowed(next, page.url) -> finish(id, tab, ImageNotice.INSECURE)
                            else -> hop(id, tab, page, next, purpose, redirects + 1)
                        }
                    }
                    status !in 200..299 || response.body == null -> {
                        close(response)
                        finish(id, tab, ImageNotice.HTTP_ERROR, status)
                    }
                    purpose == Purpose.DOWNLOAD -> {
                        val offered = downloads.offer(response, tab.isPrivate)
                        finish(id, tab, if (offered) null else ImageNotice.DOWNLOAD_WAITING)
                    }
                    else -> copy(id, tab, response)
                }
            }, { if (id == run) finish(id, tab, ImageNotice.FAILED) })
        }
    }

    /** Anonymous (no cookies, no Referer), no automatic redirects; private tabs use private storage. */
    @SuppressLint("WrongConstant") // GeckoView's @FetchFlags IntDef is not declared with flag = true.
    private fun fetch(url: String, isPrivate: Boolean) = GeckoWebExecutor(engine.runtime).fetch(
        WebRequest.Builder(url).method("GET").header("Accept", ACCEPT)
            .cacheMode(if (isPrivate) WebRequest.CACHE_MODE_NO_STORE else WebRequest.CACHE_MODE_DEFAULT).build(),
        GeckoWebExecutor.FETCH_FLAGS_ANONYMOUS or GeckoWebExecutor.FETCH_FLAGS_NO_REDIRECTS or
            (if (isPrivate) GeckoWebExecutor.FETCH_FLAGS_PRIVATE else 0),
    )

    private fun copy(id: Int, tab: BrowserTab, response: WebResponse) {
        val length = header(response, "content-length")?.toLongOrNull()
        if (length != null && length > ImageRules.MAX_COPY_BYTES) {
            close(response)
            return finish(id, tab, ImageNotice.TOO_LARGE)
        }
        val body = response.body ?: return finish(id, tab, ImageNotice.FAILED)
        response.setReadTimeoutMillis(READ_TIMEOUT_MS)
        val images = downloads.copiedImages
        val epoch = images.privateEpoch
        reader.execute {
            val outcome = runCatching {
                val read = body.use { ImageRules.readBounded(it, ImageRules.MAX_COPY_BYTES) }
                val bytes = read.bytes ?: return@runCatching CopyResult(ImageNotice.TOO_LARGE)
                val kind = ImageRules.sniff(bytes) ?: return@runCatching CopyResult(ImageNotice.NOT_COPYABLE)
                images.write(bytes, kind, tab.isPrivate, epoch)?.let { CopyResult(null, it) }
                    ?: CopyResult(ImageNotice.FAILED)
            }.getOrElse { CopyResult(ImageNotice.FAILED) }
            main.post {
                val file = outcome.file
                if (id != run || !tab.open || (tab.isPrivate && epoch != images.privateEpoch)) {
                    file?.delete()
                    return@post finish(id, tab, null)
                }
                if (file == null) return@post finish(id, tab, outcome.problem ?: ImageNotice.FAILED)
                val ok = runCatching { setClip(images, file, tab.isPrivate) }.isSuccess
                if (!ok) file.delete()
                // Android 13+ confirms a copy itself.
                finish(id, tab, if (!ok) ImageNotice.FAILED else if (Build.VERSION.SDK_INT >= 33) null else ImageNotice.COPIED)
            }
        }
    }

    private class CopyResult(val problem: ImageNotice?, val file: java.io.File? = null)

    private fun setClip(images: CopiedImages, file: java.io.File, sensitive: Boolean) {
        val context = engine.appContext
        val clip = ClipData.newUri(context.contentResolver, "Image", images.uri(file))
        if (sensitive && Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            clip.description.extras = PersistableBundle().apply { putBoolean(ClipDescription.EXTRA_IS_SENSITIVE, true) }
        }
        context.getSystemService(ClipboardManager::class.java)!!.setPrimaryClip(clip)
    }

    /** Ends run [id] with [notice]; null clears this fetch's progress notice. */
    private fun finish(id: Int, tab: BrowserTab, notice: ImageNotice?, code: Int = 0) {
        if (id != run || !active) return
        run++
        active = false
        timeout?.let { main.removeCallbacks(it) }
        timeout = null
        if (notice == null) tab.clearImageNotice() else tab.notifyImage(notice, code)
    }

    private fun header(response: WebResponse, name: String): String? =
        response.headers.entries.firstOrNull { it.key.equals(name, ignoreCase = true) }?.value

    private fun close(response: WebResponse?) {
        runCatching { response?.body?.close() }
    }

    companion object {
        private const val ACCEPT = "image/avif,image/webp,image/png,image/*;q=0.8,*/*;q=0.5"
        private const val TIMEOUT_MS = 45_000L
        private const val READ_TIMEOUT_MS = 15_000L
    }
}
