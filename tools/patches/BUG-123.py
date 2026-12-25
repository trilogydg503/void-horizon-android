"""BUG-123: a page's own Share button (navigator.share, as on YouTube) opens Android's share sheet.

GeckoView offers navigator.share to pages, but PagePrompts never overrode onSharePrompt, whose default
answers "dismissed". The page saw a cancelled share and, like YouTube, showed nothing.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/PageShare.kt", [
        ('''import java.net.URI
''', '''import com.voidhorizon.browser.prompts.PromptValues
import java.net.URI
'''),
        ('''    fun titleAndLink(title: String, url: String)''', '''    /**
     * BUG-123: the plain text a page's own share request hands over, its link kept as the page gave it.
     * Null when there is nothing to share or the link fails the same rules as [url].
     */
    fun fromPage(title: String?, text: String?, link: String?): String? {
        val words = PromptValues.text(text, PromptValues.MAX_ANSWER)
        if (link.isNullOrEmpty()) return words.ifEmpty { title(title.orEmpty()) }.ifEmpty { null }
        val safe = url(link) ?: return null
        return if (words.isEmpty()) safe else if (safe in words) words else "$words\\n$safe"
    }

    fun titleAndLink(title: String, url: String)'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/PageShareButton.kt", [
        ("fun pageShareIntent(url: String, title: String)", "fun pageShareIntent(text: String, title: String)"),
        ("putExtra(Intent.EXTRA_TEXT, url)", "putExtra(Intent.EXTRA_TEXT, text)"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/prompts/PagePrompts.kt", [
        ('''import android.os.Looper
''', '''import android.os.Looper
import android.os.SystemClock
'''),
        ('''import com.voidhorizon.browser.BuildConfig
''', '''import com.voidhorizon.browser.BuildConfig
import com.voidhorizon.browser.browser.PageShare
'''),
        ('''import org.mozilla.geckoview.GeckoSession.PromptDelegate.RepostConfirmPrompt
''', '''import org.mozilla.geckoview.GeckoSession.PromptDelegate.RepostConfirmPrompt
import org.mozilla.geckoview.GeckoSession.PromptDelegate.SharePrompt
'''),
        (''' * - Not handled here (GeckoView defaults stay): popups, Web Share, saved logins/cards/
 *   addresses,''', ''' * - A page's share button (navigator.share, BUG-123) opens Android's share sheet at once.
 * - Not handled here (GeckoView defaults stay): popups, saved logins/cards/addresses,
 *  '''),
        ('''        data class Repost(override val site: String?) : Request
''', '''        data class Repost(override val site: String?) : Request

        /** [text] is null when the page asked to share something that must not leave the browser. */
        data class Share(override val site: String?, val title: String, val text: String?, val askedAt: Long) : Request {
            /** Gecko requires a tap within the last 5 s; a tab you return to later must not pop up a share sheet. */
            fun stale() = SystemClock.elapsedRealtime() - askedAt > SHARE_FRESH_MS
        }
'''),
        ('''    override fun onAuthPrompt(session''', '''    override fun onSharePrompt(session: GeckoSession, prompt: SharePrompt): GeckoResult<PromptResponse>? =
        show(session, prompt, Request.Share(site(), PageShare.title(prompt.title.orEmpty()),
            PageShare.fromPage(prompt.title, prompt.text, prompt.uri), SystemClock.elapsedRealtime()))

    override fun onAuthPrompt(session'''),
        ('''    fun signIn(username: String, password: String)''', '''    /**
     * The share sheet opened, or could not. Android does not reliably say whether an app was chosen,
     * so the page learns only that its request was handed over, never which app took it.
     */
    fun shared(opened: Boolean) = answer {
        (it as SharePrompt).confirm(if (opened) SharePrompt.Result.SUCCESS else SharePrompt.Result.FAILURE)
    }

    fun signIn(username: String, password: String)'''),
        ('''        const val MAX_CHOICES = 5_000
''', '''        const val MAX_CHOICES = 5_000
        private const val SHARE_FRESH_MS = 5_000L
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/PagePromptDialog.kt", [
        ('''import android.text.format.DateFormat
''', '''import android.text.format.DateFormat
import android.widget.Toast
'''),
        ('''        is Request.Auth -> AuthDialog(request, prompts)
''', '''        is Request.Share -> ShareSheet(request, prompts)
        is Request.Auth -> AuthDialog(request, prompts)
'''),
        ('''@Composable
private fun AuthDialog(''', '''/** BUG-123: no dialog of our own; you tapped Share on the page, and Android's sheet lets you pick or cancel. */
@Composable
private fun ShareSheet(request: Request.Share, prompts: PagePrompts) {
    val context = LocalContext.current
    LaunchedEffect(request) {
        if (request.stale()) {
            prompts.dismiss()
            return@LaunchedEffect
        }
        val opened = request.text != null &&
            runCatching { context.startActivity(pageShareIntent(request.text, request.title)) }.isSuccess
        prompts.shared(opened)
        if (!opened) Toast.makeText(context, "This page's link can't be shared", Toast.LENGTH_SHORT).show()
    }
}

@Composable
private fun AuthDialog('''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/browser/PageShareTest.kt", [
        ('''    @Test fun desktopAmazonAndYoutubeCases() {''', '''    @Test fun aPagesOwnShareKeepsItsTextAndLinkOnce() {
        val link = "https://youtu.be/abc?si=x"
        assertEquals(link, PageShare.fromPage("Video", null, link))
        assertEquals("Look\\n$link", PageShare.fromPage("Video", " Look ", link))
        assertEquals("Look $link", PageShare.fromPage(null, "Look $link", link))
        assertEquals("Only words", PageShare.fromPage("Video", "Only words", ""))
        assertEquals("Video", PageShare.fromPage("Video", null, null))
        assertNull(PageShare.fromPage(null, "", null))
    }
    @Test fun aPagesOwnShareNeverHandsOverAnUnsafeLinkOrHiddenCharacters() {
        listOf("https://user:pw@example.com/", "file:///sdcard/x", "javascript:alert(1)", "https://hidden.onion/")
            .forEach { assertNull(it, PageShare.fromPage("t", "words", it)) }
        assertEquals("AB", PageShare.fromPage(null, "A\\u202e\\u0007B", null))
        assertTrue(PageShare.fromPage(null, "a".repeat(50_000), null)!!.length <= 10_001)
    }
    @Test fun desktopAmazonAndYoutubeCases() {'''),
    ]),
])
