package com.voidhorizon.browser.prompts

import android.content.Context
import android.net.Uri
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.os.storage.StorageManager
import android.provider.OpenableColumns
import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.BuildConfig
import com.voidhorizon.browser.browser.PageShare
import com.voidhorizon.browser.download.DownloadNames
import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSession.PromptDelegate
import org.mozilla.geckoview.GeckoSession.PromptDelegate.AlertPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.AuthPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.BasePrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.BeforeUnloadPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.ButtonPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.ChoicePrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.ColorPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.DateTimePrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.FilePrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.PromptResponse
import org.mozilla.geckoview.GeckoSession.PromptDelegate.RepostConfirmPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.SharePrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.TextPrompt
import java.io.File
import java.io.IOException
import java.util.UUID
import java.util.concurrent.Executors

/**
 * Page dialogs and form pickers for one tab (BUG-078). GeckoView answers every prompt as
 * dismissed when no delegate is set; this controller shows one prompt at a time in trusted
 * app UI and answers each exactly once.
 *
 * - Only the tab's current, open session can show a prompt; anything else is dismissed.
 * - A prompt waits while its tab is in the background and shows when the tab is selected.
 *   It never switches tabs, takes focus from another tab or touches media.
 * - From the second alert/confirm/prompt of a document the dialog offers to block further
 *   ones for that document (reset when a new page starts).
 * - Page text is bounded plain text; the dialog names the tab's committed site itself.
 * - A page's share button (navigator.share, BUG-123) opens Android's share sheet at once.
 * - Not handled here (GeckoView defaults stay): popups, saved logins/cards/addresses,
 *   client certificates, folder upload, WebAuthn/identity prompts.
 */
class PagePrompts(private val context: Context) : PromptDelegate {

    /** Set by BrowserTab: true only for the tab's current session while the tab is open. */
    var sessionIsCurrent: (GeckoSession) -> Boolean = { false }

    /** Set by BrowserTab: the committed top-level address, for the trusted site label. */
    var committedUrl: () -> String = { "" }

    sealed interface Request {
        val site: String?

        data class Alert(override val site: String?, val message: String, val offerBlock: Boolean) : Request
        data class Confirm(override val site: String?, val message: String, val offerBlock: Boolean) : Request
        data class Text(override val site: String?, val message: String, val default: String, val offerBlock: Boolean) : Request
        data class Choice(override val site: String?, val multiple: Boolean, val items: List<ChoiceItem>) : Request
        data class DateTime(
            override val site: String?,
            val kind: PromptValues.DateKind,
            val initial: String,
            val min: String,
            val max: String,
        ) : Request
        data class Color(override val site: String?, val initial: String, val predefined: List<String>) : Request
        data class Files(override val site: String?, val multiple: Boolean, val mimeTypes: Array<String>, val stage: FileStage) : Request
        data class BeforeUnload(override val site: String?) : Request
        data class Repost(override val site: String?) : Request

        /** [text] is null when the page asked to share something that must not leave the browser. */
        data class Share(override val site: String?, val title: String, val text: String?, val askedAt: Long) : Request {
            /** Gecko requires a tap within the last 5 s; a tab you return to later must not pop up a share sheet. */
            fun stale() = SystemClock.elapsedRealtime() - askedAt > SHARE_FRESH_MS
        }
        data class Auth(
            override val site: String?,
            val target: String?,
            val insecure: Boolean,
            val onlyPassword: Boolean,
            val previousFailed: Boolean,
            val username: String,
        ) : Request
    }

    /** One `<option>` or `<optgroup>` row. Groups and separators are not choosable. */
    data class ChoiceItem(
        val id: String,
        val label: String,
        val enabled: Boolean,
        val selected: Boolean,
        val depth: Int,
        val group: Boolean,
        val separator: Boolean,
    )

    enum class FileStage { PICK, PICKING, COPYING, FAILED }

    /** The prompt on screen for this tab, or null. */
    var request: Request? by mutableStateOf(null)
        private set

    private var pending: Pending? = null

    private class Pending(var prompt: BasePrompt, val result: GeckoResult<PromptResponse>) {
        var choices: Map<String, ChoicePrompt.Choice> = emptyMap()
    }

    private var closed = false
    private var dialogsThisPage = 0

    /** True once the user blocked further alert/confirm/prompt dialogs on this document. */
    var blockedThisPage: Boolean by mutableStateOf(false)
        private set

    /** Dialogs shown since this tab was created; phone tests read it. */
    var shownCount: Int = 0
        private set

    private val main = Handler(Looper.getMainLooper())

    init {
        clearStale(context)
    }

    private var pageSerial = 0
    private val uploads = mutableListOf<Pair<Int, File>>()

    // --- GeckoView PromptDelegate -------------------------------------------------------

    override fun onAlertPrompt(session: GeckoSession, prompt: AlertPrompt): GeckoResult<PromptResponse>? =
        dialog(session, prompt) { block -> Request.Alert(site(), PromptValues.text(prompt.message), block) }

    override fun onButtonPrompt(session: GeckoSession, prompt: ButtonPrompt): GeckoResult<PromptResponse>? =
        dialog(session, prompt) { block -> Request.Confirm(site(), PromptValues.text(prompt.message), block) }

    override fun onTextPrompt(session: GeckoSession, prompt: TextPrompt): GeckoResult<PromptResponse>? =
        dialog(session, prompt) { block ->
            Request.Text(site(), PromptValues.text(prompt.message), PromptValues.text(prompt.defaultValue, PromptValues.MAX_ANSWER), block)
        }

    override fun onChoicePrompt(session: GeckoSession, prompt: ChoicePrompt): GeckoResult<PromptResponse>? {
        val (items, map) = flatten(prompt.choices)
        return show(session, prompt, Request.Choice(site(), prompt.type == ChoicePrompt.Type.MULTIPLE, items), map)
    }

    override fun onDateTimePrompt(session: GeckoSession, prompt: DateTimePrompt): GeckoResult<PromptResponse>? {
        val kind = PromptValues.dateKind(prompt.type) ?: return GeckoResult.fromValue(prompt.dismiss())
        return show(session, prompt, Request.DateTime(site(), kind, prompt.defaultValue.orEmpty(),
            prompt.minValue.orEmpty(), prompt.maxValue.orEmpty()))
    }

    override fun onColorPrompt(session: GeckoSession, prompt: ColorPrompt): GeckoResult<PromptResponse>? =
        show(session, prompt, Request.Color(site(), PromptValues.color(prompt.defaultValue) ?: "#000000",
            prompt.predefinedValues.orEmpty().mapNotNull(PromptValues::color).distinct().take(32)))

    override fun onFilePrompt(session: GeckoSession, prompt: FilePrompt): GeckoResult<PromptResponse>? {
        // Folder upload needs a document-tree grant; unsupported, so the page sees a cancel.
        if (prompt.type == FilePrompt.Type.FOLDER) return GeckoResult.fromValue(prompt.dismiss())
        return show(session, prompt, Request.Files(site(), prompt.type == FilePrompt.Type.MULTIPLE,
            PromptValues.mimeTypes(prompt.mimeTypes), FileStage.PICK))
    }

    override fun onBeforeUnloadPrompt(session: GeckoSession, prompt: BeforeUnloadPrompt): GeckoResult<PromptResponse>? =
        show(session, prompt, Request.BeforeUnload(site()))

    override fun onRepostConfirmPrompt(session: GeckoSession, prompt: RepostConfirmPrompt): GeckoResult<PromptResponse>? =
        show(session, prompt, Request.Repost(site()))

    override fun onSharePrompt(session: GeckoSession, prompt: SharePrompt): GeckoResult<PromptResponse>? =
        show(session, prompt, Request.Share(site(), PageShare.title(prompt.title.orEmpty()),
            PageShare.fromPage(prompt.title, prompt.text, prompt.uri), SystemClock.elapsedRealtime()))

    override fun onAuthPrompt(session: GeckoSession, prompt: AuthPrompt): GeckoResult<PromptResponse>? {
        val options = prompt.authOptions
        val flags = options.flags
        // A proxy or an embedded resource from another site never gets a sign-in dialog.
        if (flags and (AuthPrompt.AuthOptions.Flags.PROXY or AuthPrompt.AuthOptions.Flags.CROSS_ORIGIN_SUB_RESOURCE) != 0)
            return GeckoResult.fromValue(prompt.dismiss())
        // The realm and message are server-chosen text; the dialog shows only the engine's target host.
        return show(session, prompt, Request.Auth(
            site = site(),
            target = PromptValues.site(options.uri),
            insecure = PromptValues.insecure(options.uri),
            onlyPassword = flags and AuthPrompt.AuthOptions.Flags.ONLY_PASSWORD != 0,
            previousFailed = flags and AuthPrompt.AuthOptions.Flags.PREVIOUS_FAILED != 0,
            username = PromptValues.label(options.username),
        ))
    }

    // --- Answers from the dialog --------------------------------------------------------

    fun dismiss() = answer { it.dismiss() }

    fun acknowledge(blockMore: Boolean = false) = answer(blockMore) { (it as AlertPrompt).dismiss() }

    fun confirm(ok: Boolean, blockMore: Boolean = false) = answer(blockMore) {
        (it as ButtonPrompt).confirm(if (ok) ButtonPrompt.Type.POSITIVE else ButtonPrompt.Type.NEGATIVE)
    }

    fun submitText(value: String?, blockMore: Boolean = false) = answer(blockMore) {
        if (value == null) it.dismiss() else (it as TextPrompt).confirm(value.take(PromptValues.MAX_ANSWER))
    }

    fun choose(ids: List<String>) {
        val p = pending ?: return
        val picked = ids.mapNotNull { p.choices[it] }.filter { !it.disabled && !it.separator && it.items == null }
        val multiple = (request as? Request.Choice)?.multiple == true
        if (!multiple && picked.size != 1) return
        answer { prompt ->
            val choice = prompt as ChoicePrompt
            if (multiple) choice.confirm(picked.toTypedArray()) else choice.confirm(picked.single())
        }
    }

    /** An exact input value from [PromptValues.format]/[PromptValues.color]; "" clears the field. */
    fun pickValue(value: String) = answer { prompt ->
        when (prompt) {
            is DateTimePrompt -> prompt.confirm(value)
            is ColorPrompt -> PromptValues.color(value)?.let { prompt.confirm(it) } ?: prompt.dismiss()
            else -> prompt.dismiss()
        }
    }

    fun leavePage(leave: Boolean) = answer {
        (it as BeforeUnloadPrompt).confirm(if (leave) AllowOrDeny.ALLOW else AllowOrDeny.DENY)
    }

    fun resend(send: Boolean) = answer {
        (it as RepostConfirmPrompt).confirm(if (send) AllowOrDeny.ALLOW else AllowOrDeny.DENY)
    }

    /**
     * The share sheet opened, or could not. Android does not reliably say whether an app was chosen,
     * so the page learns only that its request was handed over, never which app took it.
     */
    fun shared(opened: Boolean) = answer {
        (it as SharePrompt).confirm(if (opened) SharePrompt.Result.SUCCESS else SharePrompt.Result.FAILURE)
    }

    fun signIn(username: String, password: String) = answer {
        val auth = it as AuthPrompt
        val onlyPassword = auth.authOptions.flags and AuthPrompt.AuthOptions.Flags.ONLY_PASSWORD != 0
        if (onlyPassword) auth.confirm(password) else auth.confirm(username, password)
    }

    /**
     * Debug-only seam for phone tests: answers the system picker without opening another app.
     * Release builds never consult it.
     */
    var pickerForTesting: ((Request.Files) -> List<Uri>?)? = null

    /** The dialog is about to open the system picker; true if it should (once per prompt). */
    fun startPicking(): Boolean {
        val files = request as? Request.Files ?: return false
        if (files.stage != FileStage.PICK) return false
        val seam = pickerForTesting.takeIf { BuildConfig.DEBUG }
        request = files.copy(stage = FileStage.PICKING)
        if (seam != null) {
            filesPicked(seam(files))
            return false
        }
        return true
    }

    /**
     * The system picker's answer. Each picked document is copied into the app's own cache
     * (GeckoView otherwise resolves it to a storage path the app may not read) and the page
     * receives that copy. Copies are deleted after the next page in this tab finishes
     * loading, when the tab closes, and at the next app start.
     */
    fun filesPicked(uris: List<Uri>?) {
        val files = request as? Request.Files ?: return
        val owner = pending ?: return
        if (uris.isNullOrEmpty()) { dismiss(); return }
        val chosen = if (files.multiple) uris.take(MAX_FILES) else uris.take(1)
        request = files.copy(stage = FileStage.COPYING)
        val serial = pageSerial
        val dir = File(uploadRoot(context), UUID.randomUUID().toString())
        copier.execute {
            val copies = try {
                chosen.map { copyIn(it, dir) }
            } catch (e: Exception) {
                Log.w(TAG, "Upload copy failed: ${e.javaClass.simpleName}")
                dir.deleteRecursively()
                null
            }
            main.post {
                if (pending !== owner || closed) { dir.deleteRecursively(); return@post }
                if (copies == null) {
                    request = files.copy(stage = FileStage.FAILED)
                    return@post
                }
                uploads += serial to dir
                answer { (it as FilePrompt).confirm(context, copies.map(Uri::fromFile).toTypedArray()) }
            }
        }
    }

    // --- Lifecycle from BrowserTab ------------------------------------------------------

    /** A new top-level document starts: dialog blocking resets. */
    fun pageStarted() {
        pageSerial++
        dialogsThisPage = 0
        blockedThisPage = false
    }

    /** A page finished loading: copies picked for earlier documents are no longer needed. */
    fun pageStopped() {
        val old = uploads.filter { it.first < pageSerial }
        if (old.isEmpty()) return
        uploads.removeAll(old)
        copier.execute { old.forEach { it.second.deleteRecursively() } }
    }

    /** The session died or was replaced: its prompt can no longer be answered meaningfully. */
    fun reset() {
        val p = pending
        clear()
        if (p != null && !p.prompt.isComplete) p.result.complete(p.prompt.dismiss())
        pageStarted()
    }

    /** Tab closed: answer what is open, remove every upload copy, accept nothing more. */
    fun close() {
        reset()
        closed = true
        val dirs = uploads.map { it.second }
        uploads.clear()
        copier.execute { dirs.forEach { it.deleteRecursively() } }
    }

    // --- Internals ----------------------------------------------------------------------

    private fun site(): String? = PromptValues.site(committedUrl())

    /** alert/confirm/prompt: counted per document and blockable from the second one. */
    private fun dialog(session: GeckoSession, prompt: BasePrompt, build: (Boolean) -> Request): GeckoResult<PromptResponse>? {
        if (blockedThisPage) return GeckoResult.fromValue(prompt.dismiss())
        if (!accepting(session)) return GeckoResult.fromValue(prompt.dismiss())
        dialogsThisPage++
        return show(session, prompt, build(dialogsThisPage >= 2))
    }

    private fun accepting(session: GeckoSession) = !closed && pending == null && sessionIsCurrent(session)

    private fun show(
        session: GeckoSession,
        prompt: BasePrompt,
        request: Request,
        choices: Map<String, ChoicePrompt.Choice> = emptyMap(),
    ): GeckoResult<PromptResponse>? {
        // One prompt at a time per tab: a page cannot stack dialogs behind each other.
        if (!accepting(session)) return GeckoResult.fromValue(prompt.dismiss())
        val result = GeckoResult<PromptResponse>()
        val entry = Pending(prompt, result).also { it.choices = choices }
        pending = entry
        this.request = request
        shownCount++
        prompt.delegate = object : PromptDelegate.PromptInstanceDelegate {
            // Gecko ended the prompt itself (navigation, the page closed it): drop the dialog.
            override fun onPromptDismiss(dismissed: BasePrompt) {
                main.post { if (pending === entry) clear() }
            }

            // A <select> changed its options while open: show the new list, answer the same request.
            override fun onPromptUpdate(updated: BasePrompt) {
                main.post {
                    if (pending !== entry || updated !is ChoicePrompt) return@post
                    val (items, map) = flatten(updated.choices)
                    entry.prompt = updated
                    entry.choices = map
                    this@PagePrompts.request = Request.Choice(site(), updated.type == ChoicePrompt.Type.MULTIPLE, items)
                }
            }
        }
        return result
    }

    private fun answer(blockMore: Boolean = false, response: (BasePrompt) -> PromptResponse) {
        val p = pending ?: return
        clear()
        if (blockMore) blockedThisPage = true
        if (!p.prompt.isComplete) p.result.complete(response(p.prompt))
    }

    private fun clear() {
        pending = null
        request = null
    }

    private fun flatten(choices: Array<ChoicePrompt.Choice>?): Pair<List<ChoiceItem>, Map<String, ChoicePrompt.Choice>> {
        val items = mutableListOf<ChoiceItem>()
        val map = mutableMapOf<String, ChoicePrompt.Choice>()
        fun walk(list: Array<ChoicePrompt.Choice>?, depth: Int) {
            list.orEmpty().forEach { c ->
                if (items.size >= MAX_CHOICES) return
                val group = c.items != null
                items += ChoiceItem(c.id, PromptValues.label(c.label), !c.disabled, c.selected, depth, group, c.separator)
                if (!group && !c.separator) map[c.id] = c
                if (group && depth < 4) walk(c.items, depth + 1)
            }
        }
        walk(choices, 0)
        return items to map
    }

    private fun copyIn(uri: Uri, dir: File): File {
        val resolver = context.contentResolver
        val name = DownloadNames.sanitize(
            resolver.query(uri, arrayOf(OpenableColumns.DISPLAY_NAME), null, null, null)?.use { c ->
                if (c.moveToFirst()) c.getString(0) else null
            } ?: uri.lastPathSegment ?: "upload",
        )
        val target = File(File(dir, UUID.randomUUID().toString()).also { it.mkdirs() }, name)
        val storage = context.getSystemService(StorageManager::class.java)
        val volume = storage.getUuidForPath(dir)
        val input = resolver.openInputStream(uri) ?: throw IOException("unreadable")
        input.use { source ->
            target.outputStream().use { sink ->
                val buffer = ByteArray(64 * 1024)
                var total = 0L
                while (true) {
                    val n = source.read(buffer)
                    if (n < 0) break
                    total += n
                    // Keep room on the phone; a huge pick fails visibly instead of filling storage.
                    if (total % (8L * 1024 * 1024) < n && storage.getAllocatableBytes(volume) < RESERVE_BYTES) throw IOException("storage low")
                    sink.write(buffer, 0, n)
                }
            }
        }
        return target
    }

    companion object {
        private const val TAG = "VHPrompts"
        const val MAX_FILES = 20
        const val MAX_CHOICES = 5_000
        private const val SHARE_FRESH_MS = 5_000L
        private const val RESERVE_BYTES = 256L * 1024 * 1024
        private val copier = Executors.newSingleThreadExecutor { r -> Thread(r, "vh-upload-copy").apply { isDaemon = true } }
        @Volatile private var staleCleared = false

        fun uploadRoot(context: Context) = File(context.cacheDir, "vh-upload")

        /** Copies left by an earlier process (crash, kill) are removed before any tab can pick. */
        fun clearStale(context: Context) {
            if (staleCleared) return
            staleCleared = true
            val root = uploadRoot(context)
            copier.execute { root.deleteRecursively() }
        }
    }
}
