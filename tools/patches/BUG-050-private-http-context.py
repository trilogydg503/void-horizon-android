"""Separate HTTP consent by giving the temporary private session its own Gecko context."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('    private val history: HistoryStore? = null,\n) {',
         '    private val history: HistoryStore? = null,\n    /** Native private mode plus an isolated permission/storage context (BUG-050). */\n    private val sessionContextId: String? = if (isPrivate) "vh-private-${java.util.UUID.randomUUID()}" else null,\n) {'),
        ('val s = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(isPrivate).build())',
         'val s = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(isPrivate).contextId(sessionContextId).build())'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('    val tabs = mutableStateListOf<BrowserTab>()',
         '    val tabs = mutableStateListOf<BrowserTab>()\n\n    /** One random context shared by this temporary private session; never persisted. */\n    private var privateContextId: String? = null'),
        ('        if (tab.isPrivate && tabs.none { it.isPrivate }) downloads?.endPrivateSession()',
         '        if (tab.isPrivate && tabs.none { it.isPrivate }) {\n            downloads?.endPrivateSession()\n            privateContextId?.let { engine.runtime.storageController.clearDataForSessionContext(it) }\n            privateContextId = null\n        }'),
        ('            history = history,\n        ).also',
         '            history = history,\n            sessionContextId = if (!privateMode) null else privateContextId\n                ?: "vh-private-${java.util.UUID.randomUUID()}".also { privateContextId = it },\n        ).also'),
    ]),
])
