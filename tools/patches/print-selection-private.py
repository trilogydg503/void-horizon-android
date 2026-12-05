"""Print for selected text in private tabs too (owner decision 2026-12-05: "Yes, make it print in a private tab").

Print no longer follows the other-apps text-actions switch: private tabs get Print, and still keep no other
apps' text actions (owner decision 2026-10-29 unchanged). Unit and phone tests follow.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/print/SelectionPrint.kt", [
        ('''    /**
     * Offered only where Copy is offered (the page and Gecko allow the text out), never for
     * password fields or an empty caret, and only where other apps' text actions are allowed:
     * printing hands the text to Android's print spooler, so private tabs do not get it
     * (owner decision 2026-10-29 for text actions in private tabs).
     */
    fun offered(text: String?, flags: Int, copyAllowed: Boolean, otherAppsAllowed: Boolean): Boolean =
        otherAppsAllowed &&
            copyAllowed &&
''', '''    /**
     * Offered only where Copy is offered (the page and Gecko allow the text out), never for
     * password fields or an empty caret. Private tabs get it too (owner decision 2026-12-05),
     * while they still keep no other apps' text actions (owner decision 2026-10-29).
     */
    fun offered(text: String?, flags: Int, copyAllowed: Boolean): Boolean =
        copyAllowed &&
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/print/PrintSelectionDelegate.kt", [
        ('''            copyAllowed = selection.isActionAvailable(SelectionActionDelegate.ACTION_COPY),
            otherAppsAllowed = areExternalActionsEnabled(),
        )
''', '''            copyAllowed = selection.isActionAvailable(SelectionActionDelegate.ACTION_COPY),
        )
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('''            // private tabs keep Copy, Cut, Paste and Select all. Print follows the same switch.
''', '''            // private tabs keep Copy, Cut, Paste and Select all. Print is in both (owner 2026-12-05).
'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/print/SelectionPrintTest.kt", [
        ('''    @Test fun offeredOnlyForCopyableVisibleTextOutsidePrivateTabs() {
        assertTrue(SelectionPrint.offered("words", 0, copyAllowed = true, otherAppsAllowed = true))
        assertTrue("Selected text in a field", SelectionPrint.offered("words", Gecko.FLAG_IS_EDITABLE, true, true))
        assertFalse("Private tab", SelectionPrint.offered("words", 0, true, otherAppsAllowed = false))
        assertFalse("Copy not allowed", SelectionPrint.offered("words", 0, copyAllowed = false, otherAppsAllowed = true))
        assertFalse("Password field", SelectionPrint.offered("secret", Gecko.FLAG_IS_PASSWORD or Gecko.FLAG_IS_EDITABLE, true, true))
        assertFalse("Caret only", SelectionPrint.offered("", Gecko.FLAG_IS_COLLAPSED, true, true))
        assertFalse("Blank", SelectionPrint.offered(" \\n\\t", 0, true, true))
        assertFalse("No text", SelectionPrint.offered(null, 0, true, true))
    }
''', '''    @Test fun offeredOnlyForCopyableVisibleText() {
        assertTrue(SelectionPrint.offered("words", 0, copyAllowed = true))
        assertTrue("Selected text in a field", SelectionPrint.offered("words", Gecko.FLAG_IS_EDITABLE, true))
        assertFalse("Copy not allowed", SelectionPrint.offered("words", 0, copyAllowed = false))
        assertFalse("Password field", SelectionPrint.offered("secret", Gecko.FLAG_IS_PASSWORD or Gecko.FLAG_IS_EDITABLE, true))
        assertFalse("Caret only", SelectionPrint.offered("", Gecko.FLAG_IS_COLLAPSED, true))
        assertFalse("Blank", SelectionPrint.offered(" \\n\\t", 0, true))
        assertFalse("No text", SelectionPrint.offered(null, 0, true))
    }
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/PrintSelectionTest.kt", [
        ('''    @Test fun privateTabsGetNoPrintButKeepCopy() {
        val tab = open("text.html?run=print-private", privateMode = true)
        touch()
        val titles = toolbarTitles(tab)
        assertTrue("Copy stays: $titles", compose.activity.getString(android.R.string.copy) in titles)
        assertFalse("No Print in a private tab: $titles", print() in titles)
    }
''', '''    @Test fun privateTabsGetPrintButStillNoOtherAppsTextActions() {
        val tab = open("text.html?run=print-private", privateMode = true)
        touch()
        val titles = toolbarTitles(tab)
        assertTrue("Copy stays: $titles", compose.activity.getString(android.R.string.copy) in titles)
        assertTrue("Print in a private tab (owner 2026-12-05): $titles", print() in titles)
        val d = delegate(tab)
        compose.runOnIdle { assertFalse("Still no other apps' text actions", d.areExternalActionsEnabled()) }
        // The dialog opens from a private tab too; it is cancelled, nothing printed.
        tapPrint(tab)
        compose.waitUntil(15_000) { openJobs() == 1 }
        compose.waitUntil(10_000) { !compose.activity.hasWindowFocus() }
        SystemClock.sleep(2_000)
        instrumentation.uiAutomation.performGlobalAction(AccessibilityService.GLOBAL_ACTION_BACK)
        compose.waitUntil(10_000) { compose.activity.hasWindowFocus() }
        compose.waitUntil(10_000) { openJobs() == 0 }
        compose.runOnIdle { assertTrue("The private tab stayed on its page", tab.open && tab.url.endsWith("run=print-private")) }
    }
'''),
    ]),
])
