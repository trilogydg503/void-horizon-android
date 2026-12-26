package com.voidhorizon.browser

import android.app.Activity
import android.app.Instrumentation
import android.content.Intent
import android.content.pm.ActivityInfo
import android.content.res.Configuration
import android.net.Uri
import android.os.SystemClock
import android.view.MotionEvent
import android.view.View
import android.view.ViewGroup
import androidx.compose.ui.semantics.SemanticsProperties
import androidx.compose.ui.semantics.getOrNull
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.assertTextEquals
import androidx.compose.ui.test.hasClickAction
import androidx.compose.ui.test.hasTestTag
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onAllNodesWithTag
import androidx.compose.ui.test.onFirst
import androidx.compose.ui.test.onNodeWithTag
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextClearance
import androidx.compose.ui.test.performTextInput
import androidx.compose.ui.test.performTouchInput
import androidx.compose.ui.test.swipeUp
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.voidhorizon.browser.browser.BrowserTab
import com.voidhorizon.browser.engine.ShieldStatus
import com.voidhorizon.browser.prompts.PagePrompts
import com.voidhorizon.browser.prompts.PromptValues
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.mozilla.geckoview.GeckoView
import java.io.File

/**
 * BUG-078 page dialogs and form pickers against tools/fixtures/prompt_server.py (port 8723,
 * origins localhost:8723 and 127.0.0.1:8723). Pages report what they observed in their title
 * ("done <case> <value>") and to the server log (verify_page_prompts.py audits it).
 * The system file picker is another app, so file tests answer it through the debug-only seam;
 * the real picker is an owner check.
 */
@RunWith(AndroidJUnit4::class)
class PagePromptsTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val app get() = compose.activity.application as VoidHorizonApp
    private val owned = mutableListOf<BrowserTab>()

    @After fun cleanup() { compose.runOnIdle { owned.toList().forEach { if (it.open) app.tabs().close(it) } } }

    private fun open(path: String, privateMode: Boolean = false): BrowserTab {
        compose.waitUntil(30_000) { app.engine().shield is ShieldStatus.Active && app.engine().navigationAllowed }
        val tab = compose.runOnIdle { app.tabs().newTab(privateMode)!!.also { owned += it; it.submit("localhost:8723/$path") } }
        val ready = path.substringBefore('.').substringAfterLast('/') + " ready"
        // A sign-in dialog holds the load open, so a pending prompt also counts as ready.
        compose.waitUntil(20_000) { tab.prompts.request != null || ((tab.title == ready || tab.title.startsWith("done ")) && !tab.loading) }
        return tab
    }

    private fun awaitTitle(tab: BrowserTab, title: String, millis: Long = 15_000) {
        compose.waitUntil(millis) { tab.title == title }
    }

    private fun awaitDialog(tag: String = "prompt_ok") {
        compose.waitUntil(15_000) { compose.onAllNodesWithTag(tag).fetchSemanticsNodes().isNotEmpty() }
    }

    private fun noDialog() = compose.onAllNodesWithTag("prompt_site").fetchSemanticsNodes().isEmpty() &&
        compose.onAllNodesWithTag("prompt_ok").fetchSemanticsNodes().isEmpty()

    private fun geckoView(view: View): GeckoView? = when (view) {
        is GeckoView -> view.takeIf { it.isShown }
        is ViewGroup -> (0 until view.childCount).firstNotNullOfOrNull { geckoView(view.getChildAt(it)) }
        else -> null
    }

    /** A real touch on the fixture's rgb(11, 61, 46) block at the top of the page: a user gesture. */
    private fun tapStage() {
        val view = compose.runOnIdle { geckoView(compose.activity.window.decorView)!! }
        compose.waitUntil(10_000) {
            val bitmap = compose.runOnIdle { view.capturePixels() }.poll(2_000)
            if (bitmap == null) false else {
                val y = (60f * view.resources.displayMetrics.density).toInt()
                val ready = y < bitmap.height && bitmap.getPixel(bitmap.width / 8, y) == android.graphics.Color.rgb(11, 61, 46)
                bitmap.recycle(); ready
            }
        }
        check(noDialog()) { "A dialog is open; no input sent to the page" }
        val xy = IntArray(2)
        val point = compose.runOnIdle {
            view.getLocationOnScreen(xy)
            (xy[0] + view.width / 2f) to (xy[1] + 60f * view.resources.displayMetrics.density)
        }
        val down = SystemClock.uptimeMillis()
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down, MotionEvent.ACTION_DOWN, point.first, point.second, 0))
        instrumentation.sendPointerSync(MotionEvent.obtain(down, down + 50, MotionEvent.ACTION_UP, point.first, point.second, 0))
    }

    @Test fun alertConfirmAndPromptShowTrustedDialogsAndReturnTheAnswer() {
        val alert = open("alert.html?run=pr-alert")
        awaitDialog()
        compose.onNodeWithTag("prompt_site").assertTextEquals("From localhost:8723")
        compose.onNodeWithTag("prompt_message").assertTextEquals("Fixture alert from the page")
        assertTrue("First dialog of a page offers no blocking", compose.onAllNodesWithTag("prompt_block").fetchSemanticsNodes().isEmpty())
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(alert, "done alert returned")

        val ok = open("confirm.html?run=pr-confirm-ok")
        awaitDialog("prompt_cancel")
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(ok, "done confirm true")
        val cancel = open("confirm.html?run=pr-confirm-cancel")
        awaitDialog("prompt_cancel")
        compose.onNodeWithTag("prompt_cancel").performClick()
        awaitTitle(cancel, "done confirm false")

        val typed = open("prompt.html?run=pr-prompt")
        awaitDialog("prompt_text")
        compose.onNodeWithTag("prompt_text").assertTextEquals("default text")
        compose.onNodeWithTag("prompt_text").performTextClearance()
        compose.onNodeWithTag("prompt_text").performTextInput("typed answer")
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(typed, "done prompt typed answer")
        val refused = open("prompt.html?run=pr-prompt-cancel")
        awaitDialog("prompt_text")
        compose.onNodeWithTag("prompt_cancel").performClick()
        awaitTitle(refused, "done prompt null")
    }

    @Test fun backDismissesSafelyAndPrivateTabsGetDialogs() {
        val tab = open("confirm.html?run=pr-back", privateMode = true)
        awaitDialog("prompt_cancel")
        compose.onNodeWithTag("prompt_site").assertTextEquals("From localhost:8723")
        InstrumentationRegistry.getInstrumentation().sendKeyDownUpSync(android.view.KeyEvent.KEYCODE_BACK)
        awaitTitle(tab, "done confirm false")
        assertTrue("Back answered the dialog; the page stays", compose.runOnIdle { tab.url.contains("run=pr-back") && tab.prompts.request == null })
    }

    @Test fun repeatedDialogsCanBeBlockedForThatPageOnly() {
        val tab = open("flood.html?run=pr-flood")
        awaitDialog()
        compose.onNodeWithTag("prompt_ok").performClick()
        compose.waitUntil(10_000) { compose.onAllNodesWithTag("prompt_block").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithTag("prompt_block").performClick()
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(tab, "done flood returned 3")
        assertEquals("The third alert was not shown", 2, compose.runOnIdle { tab.prompts.shownCount })
        assertTrue(compose.runOnIdle { tab.prompts.blockedThisPage })
        // A new document gets dialogs again.
        compose.runOnIdle { tab.submit("localhost:8723/alert.html?run=pr-flood-next") }
        awaitDialog()
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(tab, "done alert returned")
    }

    @Test fun longHostileMessageIsBoundedPlainText() {
        val tab = open("long.html?run=pr-long")
        awaitDialog()
        val text = compose.onNodeWithTag("prompt_message").fetchSemanticsNode().config
            .getOrNull(SemanticsProperties.Text)!!.joinToString("") { it.text }
        assertTrue(text.length <= PromptValues.MAX_MESSAGE + 1)
        assertTrue(text.endsWith("…"))
        assertFalse(text.contains('‮') || text.contains('\u0007'))
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(tab, "done long returned")
    }

    @Test fun selectAndMultipleSelectUseTheChoiceDialog() {
        val single = open("select.html?run=pr-select")
        tapStage()
        awaitDialog("prompt_choices")
        compose.onNodeWithText("Group").assertExists()
        // Disabled options cannot be chosen.
        compose.onNode(hasTestTag("prompt_choice") and hasText("Four", substring = true)).performClick()
        SystemClock.sleep(500)
        assertNotNull(compose.runOnIdle { single.prompts.request })
        compose.onNode(hasTestTag("prompt_choice") and hasText("Three", substring = true)).performClick()
        awaitTitle(single, "done select three")

        val multi = open("multi.html?run=pr-multi")
        tapStage()
        awaitDialog("prompt_choices")
        compose.onNode(hasTestTag("prompt_choice") and hasText("Green", substring = true)).performClick()
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(multi, "done multi red+green")
    }

    private val sideways get() =
        compose.activity.resources.configuration.orientation == Configuration.ORIENTATION_LANDSCAPE

    @Test fun dateTimeAndColorPickersReturnExactInputValues() = pickers("pr")

    @Test fun bug124PickersWorkWithThePhoneSideways() {
        val before = compose.activity.requestedOrientation
        compose.runOnIdle { compose.activity.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_LANDSCAPE }
        try {
            compose.waitUntil(10_000) { sideways }
            pickers("prs")
            assertTrue("The app turned back during the test", sideways)
        } finally {
            compose.runOnIdle { compose.activity.requestedOrientation = before }
        }
    }

    private fun pickers(run: String) {
        val date = open("date.html?run=$run-date")
        tapStage()
        awaitDialog("prompt_date")
        if (sideways) compose.onNodeWithTag("prompt_date").performTouchInput { swipeUp() }
        // The month pager also composes the neighbouring months off screen; tap the visible 29.
        // Material 3 day cells carry a full description ("Thursday, October 29, 2026").
        val days = compose.onAllNodes(hasText("29", substring = true) and hasClickAction())
        val width = compose.runOnIdle { compose.activity.window.decorView.width }
        val nodes = days.fetchSemanticsNodes()
        fun label(n: androidx.compose.ui.semantics.SemanticsNode) =
            n.config.getOrNull(SemanticsProperties.Text)?.joinToString { it.text }.orEmpty()
        val visible = nodes.indexOfFirst {
            it.boundsInWindow.left >= 0f && it.boundsInWindow.right <= width && "October" in label(it)
        }
        assertTrue("A visible October 29 exists; width=$width found=${nodes.map { it.boundsInWindow to label(it) }}", visible >= 0)
        val day = days[visible].fetchSemanticsNode().boundsInWindow
        val ok = compose.onNodeWithTag("prompt_ok").fetchSemanticsNode().boundsInWindow
        assertTrue("October 29 is whole and above the buttons; day=$day ok=$ok",
            day.height >= 36 * compose.activity.resources.displayMetrics.density && day.bottom <= ok.top)
        days[visible].performClick()
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(date, "done date 2026-10-29")
        tapStage()
        awaitDialog("prompt_clear")
        compose.onNodeWithTag("prompt_clear").performClick()
        awaitTitle(date, "done date empty")

        val time = open("time.html?run=$run-time")
        tapStage()
        awaitDialog("prompt_time")
        compose.onNodeWithTag("prompt_ok").assertIsDisplayed()
        compose.onNodeWithTag("prompt_clear").performClick()
        awaitTitle(time, "done time empty")

        // Month, week and datetime-local open the matching dialog; values use the exact formats.
        listOf(
            "month.html?run=$run-month" to "2026-11",
            "week.html?run=$run-week" to "2026-W45",
            "datetime.html?run=$run-datetime" to "2026-10-30T21:45",
        ).forEach { (path, value) ->
            val tab = open(path)
            tapStage()
            compose.waitUntil(15_000) { tab.prompts.request is PagePrompts.Request.DateTime }
            compose.runOnIdle { tab.prompts.pickValue(value) }
            awaitTitle(tab, "done ${path.substringBefore('.')} $value")
        }

        val color = open("color.html?run=$run-color")
        tapStage()
        awaitDialog("prompt_color_hex")
        compose.onNodeWithTag("prompt_color_hex").performTextClearance()
        compose.onNodeWithTag("prompt_color_hex").performTextInput("#12AB34")
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(color, "done color #12ab34")
    }

    private fun fixtureFile(name: String, text: String): File {
        val dir = File(compose.activity.cacheDir, "vh-test-upload").also { it.mkdirs() }
        return File(dir, name).also { it.writeText(text) }
    }

    private fun uploadCopies(): List<File> =
        PagePrompts.uploadRoot(compose.activity).walkTopDown().filter { it.isFile }.toList()

    @Test fun fileUploadGivesThePageACopyThatIsRemovedAfterTheNextPage() {
        val source = fixtureFile("upload-fixture.txt", "VH upload fixture")
        val tab = open("file.html?run=pr-file&accept=image/*,application/pdf")
        var asked: PagePrompts.Request.Files? = null
        compose.runOnIdle { tab.prompts.pickerForTesting = { asked = it; listOf(Uri.fromFile(source)) } }
        tapStage()
        awaitTitle(tab, "done file upload-fixture.txt|17|VH upload fixture")
        assertArrayEquals(arrayOf("image/*", "application/pdf"), asked!!.mimeTypes)
        assertFalse(asked!!.multiple)
        val copies = uploadCopies()
        assertEquals(1, copies.size)
        assertNotEquals("The page reads an app copy, not the picked document", source.canonicalPath, copies.single().canonicalPath)

        compose.runOnIdle { tab.submit("localhost:8723/landing.html?run=pr-file-next") }
        awaitTitle(tab, "done landing loaded")
        compose.waitUntil(5_000) { uploadCopies().isEmpty() }
        assertTrue("The picked document itself is untouched", source.exists())

        val cancel = open("file.html?run=pr-file-cancel")
        compose.runOnIdle { cancel.prompts.pickerForTesting = { null } }
        tapStage()
        awaitTitle(cancel, "done file cancel")
    }

    @Test fun multipleFilesAndPrivateCopiesGoAwayWithTheTab() {
        val a = fixtureFile("a.txt", "first")
        val b = fixtureFile("b.txt", "second")
        val tab = open("file.html?run=pr-files&multiple=1", privateMode = true)
        compose.runOnIdle { tab.prompts.pickerForTesting = { listOf(Uri.fromFile(a), Uri.fromFile(b)) } }
        tapStage()
        awaitTitle(tab, "done file a.txt|5|first;b.txt|6|second")
        assertEquals(2, uploadCopies().size)
        compose.runOnIdle { app.tabs().close(tab) }
        compose.waitUntil(5_000) { uploadCopies().isEmpty() }
    }

    @Test fun leaveWarningOffersStayAndLeave() {
        val tab = open("unload.html?run=pr-unload")
        tapStage()
        awaitTitle(tab, "done unload armed")
        compose.runOnIdle { tab.submit("localhost:8723/landing.html?run=pr-unload-next") }
        awaitDialog("prompt_stay")
        compose.onNodeWithTag("prompt_site").assertTextEquals("From localhost:8723")
        compose.onNodeWithTag("prompt_stay").performClick()
        SystemClock.sleep(1_500)
        assertEquals("Stay keeps the page", "done unload armed", compose.runOnIdle { tab.title })
        compose.runOnIdle { tab.submit("localhost:8723/landing.html?run=pr-unload-next") }
        awaitDialog("prompt_leave")
        compose.onNodeWithTag("prompt_leave").performClick()
        awaitTitle(tab, "done landing loaded")
    }

    @Test fun reloadingAFormResultAsksBeforeResending() {
        // The fixture counts POSTs per run for its lifetime: a fresh run id starts at 1.
        val tab = open("post.html?run=pr-post-${System.currentTimeMillis()}")
        tapStage()
        awaitTitle(tab, "done post 1")
        compose.runOnIdle { tab.reload() }
        awaitDialog("prompt_resend")
        compose.onNodeWithTag("prompt_cancel").performClick()
        SystemClock.sleep(1_500)
        assertEquals("Cancel sends nothing", "done post 1", compose.runOnIdle { tab.title })
        compose.runOnIdle { tab.reload() }
        awaitDialog("prompt_resend")
        compose.onNodeWithTag("prompt_resend").performClick()
        awaitTitle(tab, "done post 2")
    }

    @Test fun httpSignInAsksAndIsSeparateForPrivateTabs() {
        val tab = open("auth.html?run=pr-auth")
        awaitDialog("prompt_signin")
        compose.onNodeWithText("Sign in to localhost:8723").assertExists()
        compose.onNodeWithTag("prompt_cancel").performClick()
        awaitTitle(tab, "done auth refused")

        compose.runOnIdle { tab.reload() }
        awaitDialog("prompt_signin")
        compose.onNodeWithTag("prompt_username").performTextInput("vh")
        compose.onNodeWithTag("prompt_password").performTextInput("wrong")
        compose.onNodeWithTag("prompt_signin").performClick()
        awaitDialog("prompt_auth_failed")
        compose.onNodeWithTag("prompt_username").performTextClearance()
        compose.onNodeWithTag("prompt_username").performTextInput("vh")
        compose.onNodeWithTag("prompt_password").performTextInput("fixture-pass")
        compose.onNodeWithTag("prompt_signin").performClick()
        awaitTitle(tab, "done auth ok")

        // The private context never inherits the normal tab's sign-in.
        val private = open("auth.html?run=pr-auth-private", privateMode = true)
        awaitDialog("prompt_signin")
        compose.onNodeWithTag("prompt_cancel").performClick()
        awaitTitle(private, "done auth refused")
    }

    @Test fun aBackgroundTabsDialogWaitsUntilThatTabIsSelected() {
        val background = open("background.html?run=pr-background")
        val front = compose.runOnIdle { app.tabs().newTab()!!.also { owned += it } }
        // The page asks 3 s after load. Android may hold a background tab's engine process, so
        // the request can arrive late; either way no dialog may appear over the selected tab.
        repeat(12) {
            SystemClock.sleep(500)
            assertTrue("No dialog over another tab", compose.runOnIdle { app.tabs().selected === front } && noDialog())
        }
        compose.runOnIdle { app.tabs().select(background) }
        awaitDialog("prompt_cancel")
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(background, "done background true")
    }

    @Test fun aCrossOriginFrameDialogNamesTheTabsSite() {
        val tab = open("frame.html?run=pr-frame")
        awaitDialog()
        compose.onNodeWithTag("prompt_site").assertTextEquals("From localhost:8723")
        compose.onNodeWithTag("prompt_message").assertTextEquals("Alert from a cross-origin frame")
        compose.onNodeWithTag("prompt_ok").performClick()
        awaitTitle(tab, "done frame returned")
    }

    /** Stops Android's share sheet before it opens and keeps what the app would have handed over. */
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
        assertEquals("Fixture words\nhttps://example.com/watch?v=abc&si=keep", send.getStringExtra(Intent.EXTRA_TEXT))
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

    @Test fun closingATabAnswersItsOpenDialog() {
        val tab = open("confirm.html?run=pr-close")
        awaitDialog("prompt_cancel")
        compose.runOnIdle { app.tabs().close(tab) }
        compose.waitUntil(5_000) { noDialog() }
        assertNull(compose.runOnIdle { tab.prompts.request })
    }

    @Test fun audioKeepsPlayingWhileADialogIsOpen() {
        val tab = open("media.html?run=pr-media")
        tapStage()
        awaitDialog()
        SystemClock.sleep(3_000)
        compose.onNodeWithTag("prompt_ok").performClick()
        compose.waitUntil(15_000) { tab.title.startsWith("done media ") }
        val (state, advanced) = compose.runOnIdle { tab.title }.removePrefix("done media ").split(' ')
        assertEquals("playing", state)
        assertTrue("Playback advanced ${advanced}s during a 3 s dialog", advanced.toDouble() >= 2.5)
    }
}
