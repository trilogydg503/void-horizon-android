"""Private HTTP exceptions are unsupported: enforce a native + extension transport boundary.

Supersedes the context-only attempt: Gecko force-strips BOTH origin attributes for
this permission (PermissionManager.cpp kStripOAPermissions). No broad profile wipes.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt", [
        ('    private val history: HistoryStore? = null,\n    /** Native private mode plus an isolated permission/storage context (BUG-050). */\n    private val sessionContextId: String? = if (isPrivate) "vh-private-${java.util.UUID.randomUUID()}" else null,\n) {',
         '    private val history: HistoryStore? = null,\n) {'),
        ('        val s = GeckoSession(GeckoSessionSettings.Builder().usePrivateMode(isPrivate).contextId(sessionContextId).build())',
         '        val s = GeckoSession(\n            GeckoSessionSettings.Builder().usePrivateMode(isPrivate).build(),\n        )'),
        ('    data object TabLimit : TabNotice',
         '    data object TabLimit : TabNotice\n    data object PrivateHttpBlocked : TabNotice'),
        ('    private var failedUrl: String? = null',
         '    private var failedUrl: String? = null\n\n    val httpConnection: Boolean get() = committedUrl.startsWith("http://") &&\n        !httpWarning && notice !is TabNotice.LoadFailed && notice != TabNotice.PrivateHttpBlocked'),
        ('                NavigationPolicy.Decision.Allow -> null',
         '                NavigationPolicy.Decision.Allow -> {\n                    if (PrivateTransport.blocked(request.uri, isPrivate)) {\n                        notice = TabNotice.PrivateHttpBlocked\n                        GeckoResult.deny()\n                    } else null\n                }'),
        ('        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {',
         '        override fun onSubframeLoadRequest(session: GeckoSession, request: LoadRequest): GeckoResult<AllowOrDeny>? =\n            if (PrivateTransport.blocked(request.uri, isPrivate)) GeckoResult.deny() else null\n\n        override fun onNewSession(session: GeckoSession, uri: String): GeckoResult<GeckoSession>? {'),
        ('            val page = HttpErrorPage.forFailure(uri, error.code, isPrivate)',
         '            val page = if (engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)\n                HttpErrorPage.forFailure(uri, error.code, isPrivate) else null'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/browser/TabManager.kt", [
        ('    val tabs = mutableStateListOf<BrowserTab>()\n\n    /** One random context shared by this temporary private session; never persisted. */\n    private var privateContextId: String? = null',
         '    val tabs = mutableStateListOf<BrowserTab>()'),
        ('        if (tab.isPrivate && tabs.none { it.isPrivate }) {\n            downloads?.endPrivateSession()\n            privateContextId?.let { engine.runtime.storageController.clearDataForSessionContext(it) }\n            privateContextId = null\n        }',
         '        if (tab.isPrivate && tabs.none { it.isPrivate }) downloads?.endPrivateSession()'),
        ('            history = history,\n            sessionContextId = if (!privateMode) null else privateContextId\n                ?: "vh-private-${java.util.UUID.randomUUID()}".also { privateContextId = it },\n        ).also',
         '            history = history,\n        ).also'),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt", [
        ('if (!tab.httpWarning && tab.url.startsWith("http://"))', 'if (tab.httpConnection)'),
        ('        TabNotice.TabLimit -> stringResource(R.string.notice_tab_limit, TabManager.MAX_TABS)',
         '        TabNotice.TabLimit -> stringResource(R.string.notice_tab_limit, TabManager.MAX_TABS)\n        TabNotice.PrivateHttpBlocked -> stringResource(R.string.notice_private_http)'),
    ]),
    ("app/src/main/res/values/strings.xml", [
        ('    <string name="connection_http">Not secure · HTTP connection is not encrypted</string>',
         '    <string name="connection_http">Not secure · HTTP connection is not encrypted</string>\n    <string name="notice_private_http">HTTP exceptions are unavailable in private tabs. Use an HTTPS address. Unencrypted HTTP and WebSocket requests are blocked in private browsing.</string>'),
    ]),
    ("tools/shield/src/background.js", [
        ('import { parse } from "tldts-experimental";',
         'import { parse } from "tldts-experimental";\nimport { blocksPrivateTransport } from "./private-transport.js";'),
        ('  async (details) => {\n    const page = policy.observe(details);',
         '  async (details) => {\n    // Transport policy is independent of filters, initialization and site exceptions.\n    if (blocksPrivateTransport(details)) return { cancel: true };\n    const page = policy.observe(details);'),
    ]),
])
