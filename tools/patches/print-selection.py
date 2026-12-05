"""Print for selected text (owner request 2026-12-05: "Highlighted text, and option to print the text").

The GeckoView host installs PrintSelectionDelegate (app/src/main/java/.../print/) on the session it
shows and removes it again on tab switch and release; strings for the toolbar item, job name and
messages. Private tabs keep no Print, like other apps' text actions (owner decision 2026-10-29).
"""
from patch_support import apply

apply([
    ("app/src/main/res/values/strings.xml", [
        ('''    <string name="theme_system">System default</string>
''', '''    <string name="theme_system">System default</string>
    <string name="selection_print">Print</string>
    <string name="print_job_name">VOID HORIZON selected text</string>
    <string name="print_shortened">[Selection shortened: only its first %1$s characters are printed.]</string>
    <string name="print_unavailable">Printing is not available on this phone.</string>
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''private fun GeckoHost(tab: BrowserTab) {
    val viewRef = remember { arrayOfNulls<GeckoView>(1) }
''', '''private fun GeckoHost(tab: BrowserTab) {
    val viewRef = remember { arrayOfNulls<GeckoView>(1) }
    // The selection toolbar with Print added; one per view, never left on a session the view let go of.
    val activity = LocalActivity.current
    val selectionDelegate = remember(activity) { activity?.let(::PrintSelectionDelegate) }
'''),
        ('''        update = { view ->
            if (view.session !== tab.session) view.setSession(tab.session)
            // Owner decision 2026-10-29: other apps' text actions (Ask Gemini …) only in normal tabs;
            // private tabs keep Copy, Cut, Paste and Select all.
''', '''        update = { view ->
            if (view.session !== tab.session) {
                view.session?.let { old -> selectionDelegate?.detachFrom(old) }
                view.setSession(tab.session)
            }
            selectionDelegate?.attachTo(tab.session)
            // Owner decision 2026-10-29: other apps' text actions (Ask Gemini …) only in normal tabs;
            // private tabs keep Copy, Cut, Paste and Select all. Print follows the same switch.
'''),
        ('''        onRelease = { view -> view.releaseSession() },''', '''        onRelease = { view ->
            view.session?.let { old -> selectionDelegate?.detachFrom(old) }
            view.releaseSession()
        },'''),
        ('''import com.voidhorizon.browser.profile.HistoryStore
''', '''import com.voidhorizon.browser.print.PrintSelectionDelegate
import com.voidhorizon.browser.profile.HistoryStore
'''),
    ]),
])
