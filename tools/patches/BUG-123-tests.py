"""BUG-123 regression tests: a page's own Share button (navigator.share), as YouTube uses it.

Adds the /share.html fixture, four phone tests and their server audit. Run before BUG-123.py to see them fail.
"""
from patch_support import apply

apply([
    ("tools/fixtures/prompt_server.py", [
        ('''    if path == "/frame.html":
        markup =''', '''    if path == "/share.html":
        # BUG-123: the page's own share button. "late" asks 2 s after the tap, still inside the
        # engine's 5 s user-gesture window, so a test can leave the tab first.
        kind = query.get("kind", ["full"])[0]
        data = {"full": {"title": "Fixture title", "text": "Fixture words",
                         "url": "https://example.com/watch?v=abc&si=keep"},
                "link": {"url": "/landing.html?shared=1"},
                "credentials": {"url": "https://user:pw@example.com/"},
                "late": {"url": "/landing.html?shared=late"}}[kind]
        js = ("document.getElementById('b').addEventListener('click',function(){setTimeout(function(){"
              "if(!navigator.share){report('share','unsupported');return;}"
              f"navigator.share({json.dumps(data)}).then(function(){{report('share','ok');}},"
              "function(e){report('share',e.name);});}," + ("2000" if kind == "late" else "0") + ");});")
        return page(run, "share ready", "<button id='b' class='stage'>Share</button>", js)
    if path == "/frame.html":
        markup ='''),
    ]),
    ("tools/fixtures/verify_page_prompts.py", [
        ('''    "pr-frame": ("frame", "returned"),
''', '''    "pr-frame": ("frame", "returned"),
    "pr-share": ("share", "ok"),
    "pr-share-private": ("share", "ok"),
    "pr-share-credentials": ("share", "DataError"),
    "pr-share-late": ("share", "AbortError"),
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/PagePromptsTest.kt", [
        ('''import android.net.Uri
import android.os.SystemClock
''', '''import android.app.Activity
import android.app.Instrumentation
import android.content.Intent
import android.net.Uri
import android.os.SystemClock
'''),
        ('''    @Test fun closingATabAnswersItsOpenDialog() {''', '''    /** Stops Android's share sheet before it opens and keeps what the app would have handed over. */
    private class ShareSheet : Instrumentation.ActivityMonitor() {
        val sent = java.util.concurrent.CopyOnWriteArrayList<Intent>()
        override fun onStartActivity(intent: Intent): Instrumentation.ActivityResult? {
            if (intent.action != Intent.ACTION_CHOOSER) return null
            @Suppress("DEPRECATION") sent += intent.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)!!
            return Instrumentation.ActivityResult(Activity.RESULT_CANCELED, null)
        }
    }

    private fun withShareSheet(block: (ShareSheet) -> Unit) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        val sheet = ShareSheet()
        instrumentation.addMonitor(sheet)
        try { block(sheet) } finally { instrumentation.removeMonitor(sheet) }
    }

    private fun awaitShareAnswer(tab: BrowserTab): String {
        compose.waitUntil(15_000) { tab.title.startsWith("done share ") }
        return compose.runOnIdle { tab.title }.removePrefix("done share ")
    }

    @Test fun aPagesShareButtonOpensTheShareSheetWithItsTextAndLink() = withShareSheet { sheet ->
        val tab = open("share.html?run=pr-share")
        val before = tab.url
        tapStage()
        assertEquals("ok", awaitShareAnswer(tab))
        val send = sheet.sent.single()
        assertEquals(Intent.ACTION_SEND, send.action)
        assertEquals("text/plain", send.type)
        assertEquals("Fixture words\\nhttps://example.com/watch?v=abc&si=keep", send.getStringExtra(Intent.EXTRA_TEXT))
        assertEquals("Fixture title", send.getStringExtra(Intent.EXTRA_SUBJECT))
        assertNull(send.component); assertNull(send.data); assertNull(send.clipData)
        assertEquals("Sharing keeps the page", before, tab.url)
        assertNull(compose.runOnIdle { tab.prompts.request })
    }

    @Test fun aPrivatePageCanShareALinkOnItsOwn() = withShareSheet { sheet ->
        val tab = open("share.html?run=pr-share-private&kind=link", privateMode = true)
        tapStage()
        assertEquals("ok", awaitShareAnswer(tab))
        assertEquals("http://localhost:8723/landing.html?shared=1", sheet.sent.single().getStringExtra(Intent.EXTRA_TEXT))
    }

    @Test fun aLinkWithCredentialsIsNeverHandedOver() = withShareSheet { sheet ->
        val tab = open("share.html?run=pr-share-credentials&kind=credentials")
        tapStage()
        assertEquals("DataError", awaitShareAnswer(tab))
        assertTrue(sheet.sent.isEmpty())
    }

    @Test fun aShareAskedForInATabYouLeftNeverPopsUpLater() = withShareSheet { sheet ->
        val tab = open("share.html?run=pr-share-late&kind=late")
        tapStage()
        compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        SystemClock.sleep(9_000)
        assertTrue("Nothing opens over another tab", sheet.sent.isEmpty())
        compose.runOnIdle { app.tabs().select(tab) }
        assertEquals("AbortError", awaitShareAnswer(tab))
        assertTrue("The old request is dropped, not shown late", sheet.sent.isEmpty())
    }

    @Test fun closingATabAnswersItsOpenDialog() {'''),
    ]),
])
