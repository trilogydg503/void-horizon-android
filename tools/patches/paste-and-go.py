"""Paste and go in the address bar (desktop 76d2d83; owner-agreed 2026-11-30).

Long-press in the address bar: the Android text toolbar offers Paste and go when the clipboard holds
text. Only that tap reads the clipboard; the cleaned text is submitted like typing it and pressing Go.
Text over 4,096 characters is refused with a notice. New files (PasteAndGo.kt, PasteAndGoTest.kt,
PasteAndGoPhoneTest.kt) are written separately."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('''    data object PrivateHttpBlocked : TabNotice
''', '''    data object PrivateHttpBlocked : TabNotice

    /** Paste and go refused clipboard text over [PasteAndGo.LIMIT] characters. */
    data object PasteTooLong : TabNotice
'''),
        ('''    fun load(target: String) {
        if (!open) return''', '''    /**
     * Paste and go: [raw] is the clipboard text the user just chose to paste. Returns true when it was
     * submitted like typed input (the address bar then closes), false when nothing happened or it was too long.
     */
    fun pasteAndGo(raw: CharSequence?): Boolean = when (val outcome = PasteAndGo.prepare(raw)) {
        is PasteAndGo.Outcome.Go -> { submit(outcome.text); true }
        PasteAndGo.Outcome.TooLong -> { notice = TabNotice.PasteTooLong; false }
        PasteAndGo.Outcome.Nothing -> false
    }

    fun load(target: String) {
        if (!open) return'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''import android.content.pm.ActivityInfo
''', '''import android.content.ClipboardManager
import android.content.Context
import android.content.pm.ActivityInfo
'''),
        ('''import androidx.compose.foundation.text.KeyboardOptions
''', '''import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.contextmenu.builder.item
import androidx.compose.foundation.text.contextmenu.modifier.appendTextContextMenuComponents
'''),
        ('''import androidx.compose.ui.platform.LocalFocusManager
''', '''import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalFocusManager
'''),
        ('''    val addressLabel = stringResource(R.string.cd_address_bar)
''', '''    val addressLabel = stringResource(R.string.cd_address_bar)
    val pasteAndGoLabel = stringResource(R.string.paste_and_go)
    val context = LocalContext.current
'''),
        ('''                .testTag("address_bar")
                .semantics { contentDescription = addressLabel }''', '''                .testTag("address_bar")
                .semantics { contentDescription = addressLabel }
                // Paste and go (desktop 76d2d83): offered only while the clipboard holds text; its
                // description is checked, the text itself is read only after the tap.
                .appendTextContextMenuComponents {
                    if (clipboardHasText(context)) {
                        item(key = PasteAndGoKey, label = pasteAndGoLabel) {
                            close()
                            if (tab.pasteAndGo(clipboardText(context))) {
                                inline = null
                                editing = false
                                keyboard?.hide()
                                focus.clearFocus(force = true)
                            }
                        }
                    }
                }'''),
        ('''private fun TextFieldValue.toField() =''', '''/** Menu key for Paste and go in the address bar's text toolbar. */
private object PasteAndGoKey

/** Reads only the clip's description (no clipboard-access notice): is there text to paste? */
private fun clipboardHasText(context: Context): Boolean =
    context.getSystemService(ClipboardManager::class.java)?.primaryClipDescription?.hasMimeType("text/*") == true

/** The first clip item as text, or its URI; never coerces content (no stream is opened). */
private fun clipboardText(context: Context): CharSequence? =
    context.getSystemService(ClipboardManager::class.java)?.primaryClip
        ?.takeIf { it.itemCount > 0 }?.getItemAt(0)?.let { it.text ?: it.uri?.toString() }

private fun TextFieldValue.toField() ='''),
        ('''        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)
''', '''        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)
        TabNotice.PasteTooLong -> stringResource(R.string.notice_paste_too_long)
'''),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="notice_open_http">Open over HTTP</string>
''', '''    <string name="notice_open_http">Open over HTTP</string>
    <string name="paste_and_go">Paste and go</string>
    <string name="notice_paste_too_long">The copied text is too long for the address bar.</string>
'''),
    ]),
])
