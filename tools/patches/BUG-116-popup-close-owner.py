"""BUG-116: Shield's close request for a refused pop-up went to whichever TabManager was created last.

TabManager.init assigned the app-wide engine.protection.closePopupTab, so a second TabManager on the same
engine (PrivateTabsTest and SessionRestoreTest build their own) took over the callback, and refused pop-ups
in the app's real tabs stayed open as empty tabs. The app's own tab manager (VoidHorizonApp.tabs()) is now
the only one that registers."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('''    private fun closeRefusedPopup(session: GeckoSession): Boolean {''',
         '''    fun closeRefusedPopup(session: GeckoSession): Boolean {'''),
        ('''    init {
        engine.protection.closePopupTab = ::closeRefusedPopup
''', '''    init {
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt", [
        ('''    fun tabs(): TabManager = tabs ?: TabManager(engine(), SearchSettings(this), media(), downloads(), SessionStore(File(filesDir, "profile")), history()).also { tabs = it }''',
         '''    fun tabs(): TabManager = tabs ?: TabManager(engine(), SearchSettings(this), media(), downloads(), SessionStore(File(filesDir, "profile")), history()).also {
        tabs = it
        // BUG-116: only the app's own tab manager closes Shield-refused pop-ups (not a test's second manager).
        engine().protection.closePopupTab = it::closeRefusedPopup
    }'''),
    ]),
])
