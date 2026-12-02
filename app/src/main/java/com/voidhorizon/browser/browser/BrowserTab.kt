package com.voidhorizon.browser.browser

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.voidhorizon.browser.engine.BrowserEngine
import com.voidhorizon.browser.media.MediaPlayback
import com.voidhorizon.browser.profile.HistoryStore
import org.mozilla.geckoview.AllowOrDeny
import org.mozilla.geckoview.GeckoResult
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.GeckoSession.NavigationDelegate.LoadRequest
import org.mozilla.geckoview.GeckoSession.PermissionDelegate.ContentPermission
import org.mozilla.geckoview.GeckoSessionSettings
import org.mozilla.geckoview.WebRequestError
import org.mozilla.geckoview.WebResponse

/**
 * Something the tab must tell the user. Page-provided text is never shown here; shared text
 * comes from another app and is shown as plain text only.
 */
sealed interface TabNotice {
    data class SeparateNetwork(val network: AddressResult.Network) : TabNotice
    data class ExternalSchemeBlocked(val scheme: String) : TabNotice
    data class UnsupportedScheme(val scheme: String) : TabNotice
    data object NoSearchProvider : TabNotice
    data object InvalidAddress : TabNotice
    data object Crashed : TabNotice
    /**
     * [httpFallback]: BUG-110, the `http:` address offered after a local device refused HTTPS (normal
     * tabs only). [localNetwork]: Android's permission state behind a [LoadFailure.LOCAL_NETWORK] failure.
     */
    data class LoadFailed(
        val kind: LoadFailure,
        val code: Int,
        val httpFallback: String? = null,
        val localNetwork: LocalNetworkAccess? = null,
    ) : TabNotice

    /** Text another app shared; nothing is sent until the user taps Open/Search. */
    data class Shared(val text: String, val isLink: Boolean) : TabNotice

    /** Another app asked to open a link while every tab slot is in use. */
    data object TabLimit : TabNotice
    data object PrivateHttpBlocked : TabNotice

    /** Paste and go refused clipboard text over [PasteAndGo.LIMIT] characters. */
    data object PasteTooLong : TabNotice

    /** A long-press "Open in new tab" added [tab]; it loads when selected. */
    data class OpenedInTab(val tab: BrowserTab) : TabNotice

    /** A long-press open found every tab slot in use. */
    data object OpenTabLimit : TabNotice

    /** Slice 10a: progress or outcome of a long-press Download image / Copy image. */
    data class Image(val kind: ImageNotice, val code: Int = 0) : TabNotice
}

/** What a long-press image fetch reports (Slice 10a); [HTTP_ERROR] carries the status code. */
enum class ImageNotice {
    FETCHING, COPIED, BLOCKED, SHIELD_UNAVAILABLE, PAGE_CHANGED, INSECURE, HTTP_ERROR, FAILED,
    NOT_COPYABLE, TOO_LARGE, BUSY, DOWNLOAD_WAITING,
}

/**
 * One browsing tab. Owns its GeckoSession independently of any view, so the
 * page survives recomposition, configuration changes and the Activity being
 * recreated. The first navigation waits until Horizon Shield is attached
 * (or the user explicitly chose to continue without it).
 */
class BrowserTab(
    private val engine: BrowserEngine,
    val searchSettings: SearchSettings,
    private val media: MediaPlayback,
    /** Opens a page-requested window as a new tab; null keeps the single-tab behavior (same tab). */
    private val openFromPage: ((BrowserTab) -> GeckoSession?)? = null,
    /** The tab whose page opened this one; Back from its first page returns there. */
    val opener: BrowserTab? = null,
    /** Created for a page's new window: Gecko opens the session and loads the page itself. */
    fromPage: Boolean = false,
    /** Immutable session mode, including popups and crash recovery. */
    val isPrivate: Boolean = false,
    /** Receives files the engine cannot display (downloads); null closes them unread. */
    private val onDownload: ((WebResponse) -> Unit)? = null,
    private val onChanged: () -> Unit = {},
    /** Records this tab's committed top-level visits; null records nothing. Private sessions never record. */
    private val history: HistoryStore? = null,
) {

    val permissions = com.voidhorizon.browser.permissions.CapturePermissions(engine.captureRuntime, engine.storedPermissions).also { controller ->
        controller.sessionIsCurrent = { requested -> open && requested === session }
    }

    /** Page dialogs and form pickers (BUG-078); one at a time, shown only while this tab is selected. */
    val prompts = com.voidhorizon.browser.prompts.PagePrompts(engine.appContext).also { controller ->
        controller.sessionIsCurrent = { requested -> open && requested === session }
        controller.committedUrl = { committedUrl }
    }

    /** Find in page; closes (and clears highlights) on navigation, tab switch, close and crash. */
    val find = FindInPage { session.takeIf { open } }

    /** Slice 11: native PDF.js recognition, cleared at every document/session boundary. */
    val pdf = PdfDocumentState()

    /** Long-press menu for a link or image (Slice 2); closes on navigation, tab switch, close and crash. */
    var linkMenu: LinkMenu? by mutableStateOf(null)
        private set

    fun dismissLinkMenu() {
        linkMenu = null
    }

    var session: GeckoSession by mutableStateOf(newSession())
        private set

    /** The committed location reported by the engine (truthful visible address). */
    var url: String by mutableStateOf("")
        private set
    var title: String by mutableStateOf("")
        private set
    var progress: Int by mutableStateOf(0)
        private set
    var loading: Boolean by mutableStateOf(false)
        private set
    var canGoBack: Boolean by mutableStateOf(false)
        private set
    var canGoForward: Boolean by mutableStateOf(false)
        private set
    var notice: TabNotice? by mutableStateOf(null)
        private set

    /** True once the user asked for a page; before that the New Tab panel is shown and nothing loads. */
    var started: Boolean by mutableStateOf(fromPage)
        private set

    /** Incremented when keyboard focus should move to the page (BUG-004). */
    var contentFocusRequest: Int by mutableStateOf(0)
        private set

    /** The page asked for fullscreen (BUG-017); the browser chrome hides while true. */
    var fullScreen: Boolean by mutableStateOf(false)
        private set

    /** Orientation hint for a fullscreen video in this tab: true landscape, otherwise no preference. */
    val fullScreenLandscape: Boolean?
        get() = media.fullscreenLandscape(session)

    /** A URL the user submitted before Shield was attached. */
    var pendingUrl: String? by mutableStateOf(null)
        private set

    var protection by mutableStateOf(engine.protection.bind(session))
        private set

    private var lastRequestedUrl: String? = null

    /** The last location the engine committed (BUG-018): a download restores it. */
    private var committedUrl: String = ""

    /** Created for a page's new window (target=_blank, window.open). */
    val openedByPage: Boolean = fromPage

    /** BUG-113: no page shown yet (a fresh window may only have its initial about:blank). */
    val beforeFirstPage: Boolean get() = committedUrl.isEmpty() || committedUrl == "about:blank"

    /** Share the committed document only; never a pending target, error or dormant tab. */
    val shareAddress: String? get() = committedUrl.takeIf { open && started && !loading &&
        restoreUrl == null && pendingUrl == null && !httpWarning && notice !is TabNotice.LoadFailed &&
        notice != TabNotice.Crashed && notice != TabNotice.PrivateHttpBlocked }

    /** The last address this tab recorded in history: a page committing twice counts once (BUG-024). */
    private var lastHistoryUrl: String? = null

    /** The top-level address whose load failed (BUG-015); Retry requests it again through [load]. */
    private var failedUrl: String? = null

    val httpConnection: Boolean get() = committedUrl.startsWith("http://") &&
        !httpWarning && notice !is TabNotice.LoadFailed && notice != TabNotice.PrivateHttpBlocked

    /** Trusted HTTPS-only warning document; never a normal history visit. */
    var httpWarning: Boolean by mutableStateOf(false)
        private set

    private val onShieldReady: () -> Unit = { pendingUrl?.let { load(it) } }

    /** False once [close] ran; a closed tab never loads or plays again. */
    var open: Boolean = true
        private set

    init {
        // A page-requested window's session is opened by Gecko itself (GeckoView onNewSession contract).
        if (!fromPage) session.open(engine.runtime)
        engine.onNavigationAllowed(onShieldReady)
    }

    /** Releases media, Shield binding and the engine session (TabManager.close); nothing plays afterwards. */
    fun close() {
        if (!open) return
        open = false
        pdf.reset()
        permissions.invalidate()
        prompts.close()
        linkMenu = null
        find.close()
        fullScreen = false
        engine.removeNavigationListener(onShieldReady)
        media.release(session)
        engine.protection.unbind(session)
        session.close()
    }

    private var restoreUrl: String? = null
    private var restoringAddress: String? = null

    /** Address-only restore: no navigation until selected, no playback/session-state restore. */
    fun prepareRestore(address: String, savedTitle: String) {
        restoreUrl = address.takeIf { it.isNotEmpty() }
        restoringAddress = restoreUrl
        url = address
        title = savedTitle
        started = address.isNotEmpty()
        committedUrl = address
    }

    fun activateRestored() {
        val address = restoreUrl ?: return
        restoreUrl = null
        load(address)
    }

    fun savedAddress(): String = restoreUrl ?: pendingUrl ?: committedUrl.ifEmpty { lastRequestedUrl.orEmpty() }

    /** Address-bar submission. */
    fun submit(text: String) {
        notice = null
        when (val r = AddressInput.resolve(text, searchSettings.provider)) {
            is AddressResult.Navigate -> {
                // BUG-003: show the user's own typed target while it loads. Only for typed
                // input — page-initiated loads wait for the committed location (no spoofing).
                url = r.url
                load(r.url)
                contentFocusRequest++
            }
            is AddressResult.SeparateNetwork -> notice = TabNotice.SeparateNetwork(r.network)
            is AddressResult.UnsupportedScheme -> notice = TabNotice.UnsupportedScheme(r.scheme)
            AddressResult.NoSearchProvider -> notice = TabNotice.NoSearchProvider
            AddressResult.Empty -> Unit
            AddressResult.InvalidAddress -> notice = TabNotice.InvalidAddress
        }
    }

    /**
     * Paste and go: [raw] is the clipboard text the user just chose to paste. Returns true when it was
     * submitted like typed input (the address bar then closes), false when nothing happened or it was too long.
     */
    fun pasteAndGo(raw: CharSequence?): Boolean = when (val outcome = PasteAndGo.prepare(raw)) {
        is PasteAndGo.Outcome.Go -> { submit(outcome.text); true }
        PasteAndGo.Outcome.TooLong -> { notice = TabNotice.PasteTooLong; false }
        PasteAndGo.Outcome.Nothing -> false
    }

    fun load(target: String) {
        if (!open) return
        pdf.reset()
        httpWarning = false
        notice = null
        permissions.navigate("") // BUG-032: reject old-document consent synchronously.
        restoreUrl = null
        if (restoringAddress != target) restoringAddress = null
        started = true
        lastRequestedUrl = target
        onChanged()
        if (!engine.navigationAllowed) {
            pendingUrl = target
            return
        }
        pendingUrl = null
        session.loadUri(target)
    }

    fun goBack() { pdf.reset(); httpWarning = false; permissions.navigate(""); session.goBack() }
    fun goForward() { pdf.reset(); httpWarning = false; permissions.navigate(""); session.goForward() }
    fun reload() {
        permissions.navigate("") // BUG-032: a queued reload cannot retain a consent prompt.
        when {
            notice == TabNotice.Crashed -> recoverFromCrash()
            notice is TabNotice.LoadFailed -> retryFailedLoad()
            else -> session.reload()
        }
    }

    /** BUG-015: Retry after a failed load requests the failed address again; never a bypass. */
    private fun retryFailedLoad() {
        val target = failedUrl
        notice = null
        if (target != null && LoadFailure.retryable(target)) load(target) else session.reload()
    }

    /** BUG-110: the Android permission state behind a local-network failure. */
    private fun localNetworkAccess(): LocalNetworkAccess =
        if (LocalNetwork.permissionMissing(android.os.Build.VERSION.SDK_INT,
                engine.captureRuntime.granted(setOf(LocalNetwork.PERMISSION)))) LocalNetworkAccess.MISSING
        else LocalNetworkAccess.GRANTED

    /** BUG-110: Allow opens Android's Nearby devices prompt; once granted, the failed address loads again. */
    fun allowLocalNetwork() {
        val failed = notice as? TabNotice.LoadFailed ?: return
        if (failed.localNetwork != LocalNetworkAccess.MISSING) return
        engine.captureRuntime.request(setOf(LocalNetwork.PERMISSION)) { granted ->
            if (!open || notice !== failed) return@request
            if (granted) retryFailedLoad() else notice = failed.copy(localNetwork = LocalNetworkAccess.REFUSED)
        }
    }

    /** BUG-110: loads the tab's own stored HTTP offer after a tap; the UI never supplies the address. */
    fun openOverHttp() {
        val target = (notice as? TabNotice.LoadFailed)?.httpFallback ?: return
        if (isPrivate) return
        url = target
        load(target)
    }

    fun stop() = session.stop()

    /** Back in fullscreen leaves fullscreen first; the page and its media keep running. */
    fun exitFullScreen() {
        if (!fullScreen) return
        fullScreen = false
        session.exitFullScreen()
    }
    fun dismissNotice() {
        notice = null
    }

    /** Shared text from another app waits here; [submit] runs only when the user taps Open/Search. */
    fun offerShared(text: String, isLink: Boolean) {
        notice = TabNotice.Shared(text, isLink)
    }

    fun notifyTabLimit() {
        notice = TabNotice.TabLimit
    }

    /** Result of a long-press open: the new tab, or null at the tab limit. */
    fun notifyOpened(tab: BrowserTab?) {
        notice = if (tab == null) TabNotice.OpenTabLimit else TabNotice.OpenedInTab(tab)
    }

    /** Slice 10a: an image fetch's progress or outcome; nothing once the tab closed. */
    fun notifyImage(kind: ImageNotice, code: Int = 0) {
        if (open) notice = TabNotice.Image(kind, code)
    }

    /** Clears only an image fetch's notice, never another one shown since. */
    fun clearImageNotice() {
        if (notice is TabNotice.Image) notice = null
    }

    /** Replace a crashed/killed session. Nothing reloads (or plays) until the user asks. */
    private fun recoverFromCrash() {
        pdf.reset()
        notice = null
        val again = lastRequestedUrl
        fullScreen = false
        permissions.navigate("")
        prompts.reset()
        linkMenu = null
        find.close()
        media.release(session)
        engine.protection.unbind(session)
        session.close() // BUG-030: no retained engine/private context after replacement.
        session = newSession().also { protection = engine.protection.bind(it); it.open(engine.runtime) }
        if (again != null) load(url.ifEmpty { again })
    }

    private fun newSession(): GeckoSession {
        val s = GeckoSession(
            GeckoSessionSettings.Builder().usePrivateMode(isPrivate).build(),
        )
        s.navigationDelegate = Navigation()
        s.progressDelegate = Progress()
        s.contentDelegate = Content()
        s.mediaSessionDelegate = media.delegate
        s.permissionDelegate = permissions
        s.promptDelegate = prompts
        return s
    }

    /** Native API only: PDF viewer scripts never receive an app messaging bridge. */
    private fun inspectPdf(source: GeckoSession) {
        if (!open || source !== session || loading || httpWarning || notice is TabNotice.LoadFailed) return
        val address = url
        if (!address.startsWith("https://") && !address.startsWith("http://")) return
        val token = pdf.beginProbe() ?: return
        source.isPdfJs().accept({ nativePdf ->
            if (open && source === session && url == address && !loading && !httpWarning &&
                notice !is TabNotice.LoadFailed) pdf.accept(token, nativePdf == true)
        }, { /* Recognition failure never disables browsing or creates a PDF claim. */ })
    }

    private var warningLocation: String? = null

    /** BUG-052: endpoint of the private http:// request Shield upgrades; null otherwise. */
    private var privateHttpEndpoint: String? = null

    private fun trackPrivateHttp(uri: String) {
        // Engine-internal loads (a new tab's late initial about:blank) start no web request.
        val endpoint = PrivateTransport.endpoint(uri) ?: return
        if (PrivateTransport.insecure(uri, isPrivate)) privateHttpEndpoint = endpoint
        else if (endpoint != privateHttpEndpoint) privateHttpEndpoint = null
    }

    /** A private load whose HTTPS-only upgrade failed: no HTTP fallback exists in private tabs. */
    private fun privateHttpFailure(uri: String?, kind: LoadFailure): Boolean =
        kind == LoadFailure.NO_SECURE_VERSION || (privateHttpEndpoint != null &&
            PrivateTransport.endpoint(uri) == privateHttpEndpoint &&
            kind in setOf(LoadFailure.CONNECTION, LoadFailure.INSECURE_CONNECTION, LoadFailure.OTHER))

    private fun commitLocation(location: String) {
        url = if (location == "about:blank") "" else location
        restoringAddress = null
        // BUG-052: a committed web page ends any private HTTPS upgrade; about:blank does not.
        if (location.startsWith("https://") || location.startsWith("http://")) privateHttpEndpoint = null
        committedUrl = url
        permissions.committed(committedUrl)
        if (!isPrivate && committedUrl.isNotEmpty() && committedUrl != lastHistoryUrl &&
            history?.recordVisit(committedUrl) == true) lastHistoryUrl = committedUrl
        onChanged()
    }

    /** Synthetic fixture diagnostics only; never emits origins, paths or private data. */
    private fun traceHttp(event: String) {
        if (BrowserEngine.httpFixturesForTesting && failedUrl?.contains(".vh-http.invalid:") == true)
            android.util.Log.d("VHHttp", "$event warning=$httpWarning")
    }

    private inner class Navigation : GeckoSession.NavigationDelegate {
        override fun onLocationChange(
            session: GeckoSession,
            url: String?,
            perms: MutableList<ContentPermission>,
            hasUserGesture: Boolean,
        ) {
            // BUG-036: a stored site-permission answer must not decide a later request for this page.
            engine.storedPermissions.forget(perms)
            if (session === this@BrowserTab.session && url != null) {
                if (httpWarning) {
                    if (url.startsWith("http://") || url.startsWith("https://")) warningLocation = url
                    traceHttp("location http=${url.startsWith("http://")} sameFailed=${url == failedUrl}")
                    return
                }
                if (url.startsWith("data:")) return
                // BUG-022/055: initial about:blank can arrive after restore or a submitted
                // navigation is queued. Preserve the address waiting for startup checks.
                if ((restoringAddress != null || pendingUrl != null) && url == "about:blank") return
                commitLocation(url)
            }
        }

        override fun onCanGoBack(session: GeckoSession, canGoBack: Boolean) {
            if (session === this@BrowserTab.session) this@BrowserTab.canGoBack = canGoBack
        }

        override fun onCanGoForward(session: GeckoSession, canGoForward: Boolean) {
            if (session === this@BrowserTab.session) this@BrowserTab.canGoForward = canGoForward
        }

        override fun onLoadRequest(session: GeckoSession, request: LoadRequest): GeckoResult<AllowOrDeny>? {
            if (!open || session !== this@BrowserTab.session) return GeckoResult.deny()
            val newWindow = request.target == GeckoSession.NavigationDelegate.TARGET_WINDOW_NEW
            // BUG-114: an empty new-window address is about:blank (desktop parity).
            val uri = if (newWindow) request.uri.ifEmpty { "about:blank" } else request.uri
            // BUG-115: a private tab's window is never refused here; onNewSession decides (see RefusedWindow).
            val refuse: GeckoResult<AllowOrDeny>? = if (newWindow && isPrivate) null else GeckoResult.deny()
            return when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> {
                    trackPrivateHttp(request.uri)
                    if (PrivateTransport.blocked(request.uri, isPrivate,
                            engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)) {
                        notice = TabNotice.PrivateHttpBlocked
                        GeckoResult.deny()
                    } else null
                }
                is NavigationPolicy.Decision.DenySeparateNetwork -> {
                    notice = TabNotice.SeparateNetwork(d.network)
                    refuse
                }
                is NavigationPolicy.Decision.DenyExternalScheme -> {
                    notice = TabNotice.ExternalSchemeBlocked(d.scheme)
                    refuse
                }
            }
        }

        override fun onSubframeLoadRequest(session: GeckoSession, request: LoadRequest): GeckoResult<AllowOrDeny>? =
            if (!open || session !== this@BrowserTab.session ||
                PrivateTransport.blocked(request.uri, isPrivate,
                    engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)) GeckoResult.deny() else null

        override fun onNewSession(session: GeckoSession, requested: String): GeckoResult<GeckoSession>? {
            if (!open || session !== this@BrowserTab.session) return null
            val uri = requested.ifEmpty { "about:blank" } // BUG-114
            // A page's new-window request goes through the same policy, then opens as a new tab
            // (in this tab at the tab limit or without a tab manager).
            when (val d = NavigationPolicy.decide(uri)) {
                NavigationPolicy.Decision.Allow -> {
                    // BUG-115: a refused window in a private tab keeps Gecko's private context alive
                    // after the last private tab closes, so private tabs skip the pre-check. Shield
                    // still refuses a listed pop-up inside the new tab (first navigation and
                    // redirects) and closes that tab.
                    if (engine.shield !is com.voidhorizon.browser.engine.ShieldStatus.Active || isPrivate) {
                        return pageWindow(uri)?.let { GeckoResult.fromValue(it) }
                    }
                    // BUG-113: Horizon Shield's pop-up rules decide first, before any tab exists. A
                    // refusal (or no answer) completes with null: Gecko denies the window.
                    val result = GeckoResult<GeckoSession>()
                    engine.protection.popup(committedUrl, uri, isPrivate) { check ->
                        val stillHere = open && session === this@BrowserTab.session && session.isOpen
                        result.complete(if (check == com.voidhorizon.browser.shield.PopupCheck.ALLOW && stillHere) pageWindow(uri) else null)
                    }
                    return result
                }
                is NavigationPolicy.Decision.DenySeparateNetwork -> {
                    notice = TabNotice.SeparateNetwork(d.network)
                    // BUG-115: Shield cancels this window's first request before any lookup.
                    if (isPrivate && engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active) {
                        return GeckoResult.fromValue(RefusedWindow.create())
                    }
                }
                is NavigationPolicy.Decision.DenyExternalScheme -> {
                    notice = TabNotice.ExternalSchemeBlocked(d.scheme)
                    // BUG-115: another scheme makes no request from the throwaway window; nothing launches.
                    if (isPrivate) return GeckoResult.fromValue(RefusedWindow.create())
                }
            }
            return null
        }

        override fun onLoadError(session: GeckoSession, uri: String?, error: WebRequestError): GeckoResult<String>? {
            if (!open || session !== this@BrowserTab.session) return null
            pdf.reset()
            loading = false
            failedUrl = uri
            val kind = LoadFailure.from(error.code, error.category)
            notice = if (isPrivate && privateHttpFailure(uri, kind)) TabNotice.PrivateHttpBlocked
                else TabNotice.LoadFailed(kind, error.code,
                    // BUG-110: private tabs never fall back to HTTP.
                    httpFallback = if (isPrivate) null else LocalNetwork.httpFallback(uri, error.code),
                    localNetwork = if (kind == LoadFailure.LOCAL_NETWORK) localNetworkAccess() else null)
            val page = if (engine.shield is com.voidhorizon.browser.engine.ShieldStatus.Active)
                HttpErrorPage.forFailure(uri, error.code, isPrivate) else null
            httpWarning = page != null
            warningLocation = null
            traceHttp("error page=${page != null}")
            if (page != null) {
                // The engine owns the capability and applies its origin/session permission only
                // after a real tap in this local error document. No native bridge or TLS bypass.
                url = uri.orEmpty()
                return GeckoResult.fromValue(page)
            }
            return null
        }
    }

    /** A page-requested window as a new tab, or this tab at the tab limit (then null). */
    private fun pageWindow(uri: String): GeckoSession? {
        val child = openFromPage?.invoke(this)
        if (child != null) return child
        load(uri)
        return null
    }

    /** Load start/stop and progress: the toolbar's progress bar and loading state. */
    private inner class Progress : GeckoSession.ProgressDelegate {
        override fun onPageStart(session: GeckoSession, url: String) {
            if (session === this@BrowserTab.session) {
                pdf.reset()
                permissions.navigate("") // No consent for an uncommitted target or a previous document.
                find.close() // A new document: old matches and highlights are gone.
                prompts.pageStarted()
                linkMenu = null
                loading = true
                progress = 0
            }
        }

        override fun onPageStop(session: GeckoSession, success: Boolean) {
            if (session === this@BrowserTab.session) {
                loading = false
                progress = 100
                prompts.pageStopped()
                traceHttp("stop success=$success candidateHttp=${warningLocation?.startsWith("http://") == true}")
                if (httpWarning && success && warningLocation?.startsWith("http://") == true) {
                    httpWarning = false
                    commitLocation(warningLocation!!)
                    warningLocation = null
                }
                if (success && !httpWarning && notice is TabNotice.LoadFailed) notice = null
                if (success) inspectPdf(session)
            }
        }

        override fun onProgressChange(session: GeckoSession, progress: Int) {
            if (session === this@BrowserTab.session) this@BrowserTab.progress = progress
        }
    }

    private inner class Content : GeckoSession.ContentDelegate {
        override fun onTitleChange(session: GeckoSession, title: String?) {
            if (session === this@BrowserTab.session &&
                !(restoringAddress != null && title.isNullOrEmpty())) {
                if (title == HttpErrorPage.TITLE) return
                inspectPdf(session)
                this@BrowserTab.title = title.orEmpty()
                onChanged()
                // Only names an entry the engine already reported as a visit; blank titles never erase one.
                if (!session.settings.usePrivateMode && !httpWarning) history?.updateTitle(committedUrl, title)
            }
        }

        override fun onExternalResponse(session: GeckoSession, response: WebResponse) {
            val handler = onDownload
            if (session === this@BrowserTab.session) {
                // BUG-018: a download is not a navigation; keep the shown page and its address.
                url = committedUrl
                loading = false
                if (committedUrl.isEmpty()) started = false
                lastRequestedUrl = committedUrl.takeIf { it.isNotEmpty() }
                pendingUrl = null
                onChanged()
            }
            if (session === this@BrowserTab.session && open && handler != null) {
                handler(response)
            } else {
                try {
                    response.body?.close()
                } catch (_: java.io.IOException) {
                }
            }
        }

        override fun onFullScreen(session: GeckoSession, fullScreen: Boolean) {
            if (session === this@BrowserTab.session) this@BrowserTab.fullScreen = fullScreen
        }

        /** Slice 2: a long-pressed link or image. A page that cancels `contextmenu` gets no call. */
        override fun onContextMenu(
            session: GeckoSession,
            screenX: Int,
            screenY: Int,
            element: GeckoSession.ContentDelegate.ContextElement,
        ) {
            if (session !== this@BrowserTab.session || !open || prompts.request != null) return
            val image = element.srcUri.takeIf { element.type == GeckoSession.ContentDelegate.ContextElement.TYPE_IMAGE }
            linkMenu = LinkMenu.from(element.linkUri, element.linkText, image)
        }

        override fun onCrash(session: GeckoSession) = markCrashed(session)

        override fun onKill(session: GeckoSession) = markCrashed(session)

        private fun markCrashed(session: GeckoSession) {
            media.release(session) // BUG-016: a dead page keeps no media notification or service.
            if (session === this@BrowserTab.session) {
                loading = false
                fullScreen = false
                permissions.navigate("")
                prompts.reset()
                linkMenu = null
                find.close()
                pdf.reset()
                notice = TabNotice.Crashed
            }
        }
    }
}
