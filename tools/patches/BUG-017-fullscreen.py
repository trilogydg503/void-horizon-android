"""BUG-017: page fullscreen fills the whole screen.

GeckoView reports ContentDelegate.onFullScreen(session, true); the app ignored
it, so the page's fullscreen layout was drawn inside the unchanged view under
the address bar, Shield strip and search row. Now:
  - BrowserTab tracks fullScreen (reset on crash/replacement) and exposes
    exitFullScreen() and the media layer's landscape hint for its session.
  - BrowserScreen hides all browser chrome and padding in fullscreen, hides the
    system bars (transient on swipe), and Back exits fullscreen first.
  - MediaPlayback records onFullscreen element metadata: a wider-than-tall
    video requests sensor landscape; exit restores the unspecified orientation.
Nothing reloads; the activity already handles orientation changes in place,
so playback is not interrupted.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
SCREEN = "app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt"
MEDIA = "app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("""    /** A URL the user submitted before Shield was attached. */""",
             """    /** The page asked for fullscreen (BUG-017); the browser chrome hides while true. */
    var fullScreen: Boolean by mutableStateOf(false)
        private set

    /** Orientation hint for a fullscreen video in this tab: true landscape, otherwise no preference. */
    val fullScreenLandscape: Boolean?
        get() = media.fullscreenLandscape(session)

    /** A URL the user submitted before Shield was attached. */"""),
            ("""    fun stop() = session.stop()
""",
             """    fun stop() = session.stop()

    /** Back in fullscreen leaves fullscreen first; the page and its media keep running. */
    fun exitFullScreen() {
        if (!fullScreen) return
        fullScreen = false
        session.exitFullScreen()
    }
"""),
            ("""        val again = lastRequestedUrl
        media.release(session)
""",
             """        val again = lastRequestedUrl
        fullScreen = false
        media.release(session)
"""),
            ("""        override fun onCrash(session: GeckoSession) = markCrashed(session)
""",
             """        override fun onFullScreen(session: GeckoSession, fullScreen: Boolean) {
            if (session === this@BrowserTab.session) this@BrowserTab.fullScreen = fullScreen
        }

        override fun onCrash(session: GeckoSession) = markCrashed(session)
"""),
            ("""            if (session === this@BrowserTab.session) {
                loading = false
                notice = TabNotice.Crashed""",
             """            if (session === this@BrowserTab.session) {
                loading = false
                fullScreen = false
                notice = TabNotice.Crashed"""),
        ]),
        (MEDIA, [
            ("import androidx.core.content.ContextCompat\n",
             "import androidx.compose.runtime.getValue\n"
             "import androidx.compose.runtime.mutableStateOf\n"
             "import androidx.compose.runtime.setValue\n"
             "import androidx.core.content.ContextCompat\n"),
            ("""    private val pausedTimeout = Runnable { if (!playing) hideNotification() }
""",
             """    private val pausedTimeout = Runnable { if (!playing) hideNotification() }

    // BUG-017: the fullscreen media element's shape, so the UI can turn landscape video sideways.
    private var fullscreenSession: GeckoSession? by mutableStateOf(null)
    private var fullscreenIsLandscape: Boolean? by mutableStateOf(null)

    /** True when [session] shows a wider-than-tall media element in fullscreen; null = no preference. */
    fun fullscreenLandscape(session: GeckoSession): Boolean? =
        if (session === fullscreenSession) fullscreenIsLandscape else null
"""),
            ("""        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {
            if (session === owner) release()
        }
    }""",
             """        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {
            if (session === owner) release()
        }

        override fun onFullscreen(
            session: GeckoSession,
            mediaSession: MediaSession,
            enabled: Boolean,
            meta: MediaSession.ElementMetadata?,
        ) {
            fullscreenSession = if (enabled) session else null
            fullscreenIsLandscape = if (enabled && meta != null && meta.width > 0 && meta.height > 0) {
                meta.width > meta.height
            } else {
                null
            }
        }
    }"""),
            ("""    fun release(session: GeckoSession) {
        if (session === owner) release()
    }""",
             """    fun release(session: GeckoSession) {
        if (session === fullscreenSession) {
            fullscreenSession = null
            fullscreenIsLandscape = null
        }
        if (session === owner) release()
    }"""),
        ]),
        (SCREEN, [
            ("import androidx.activity.compose.BackHandler\n",
             "import android.content.pm.ActivityInfo\n"
             "import androidx.activity.compose.BackHandler\n"
             "import androidx.activity.compose.LocalActivity\n"),
            ("import androidx.compose.ui.viewinterop.AndroidView\n",
             "import androidx.compose.ui.viewinterop.AndroidView\n"
             "import androidx.core.view.WindowCompat\n"
             "import androidx.core.view.WindowInsetsCompat\n"
             "import androidx.core.view.WindowInsetsControllerCompat\n"),
            ("""    BackHandler(enabled = tab.canGoBack) { tab.goBack() }

    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .safeDrawingPadding()
                .imePadding(),
        ) {
            Toolbar(tab)
            ShieldStrip(engine, tab)
            SearchOptions(tab.searchSettings)
            if (tab.loading) {
                LinearProgressIndicator(
                    progress = { tab.progress / 100f },
                    modifier = Modifier.fillMaxWidth(),
                )
            }
            tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload) }
""",
             """    BackHandler(enabled = tab.canGoBack) { tab.goBack() }
    // BUG-017: declared later, so it takes Back first while the page is fullscreen.
    BackHandler(enabled = tab.fullScreen) { tab.exitFullScreen() }
    FullScreenWindow(tab.fullScreen, tab.fullScreenLandscape)

    Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        Column(
            modifier = if (tab.fullScreen) {
                Modifier.fillMaxSize()
            } else {
                Modifier
                    .fillMaxSize()
                    .safeDrawingPadding()
                    .imePadding()
            },
        ) {
            if (!tab.fullScreen) {
                Toolbar(tab)
                ShieldStrip(engine, tab)
                SearchOptions(tab.searchSettings)
                if (tab.loading) {
                    LinearProgressIndicator(
                        progress = { tab.progress / 100f },
                        modifier = Modifier.fillMaxWidth(),
                    )
                }
                tab.notice?.let { NoticeCard(it, onDismiss = tab::dismissNotice, onReload = tab::reload) }
            }
"""),
            ("""/** Hosts the tab's GeckoSession.""",
             """/**
 * BUG-017: in page fullscreen the system bars hide (a swipe shows them briefly) and a
 * landscape video turns the screen sideways; leaving fullscreen restores both.
 */
@Composable
private fun FullScreenWindow(fullScreen: Boolean, landscape: Boolean?) {
    val activity = LocalActivity.current ?: return
    LaunchedEffect(fullScreen, landscape) {
        val bars = WindowCompat.getInsetsController(activity.window, activity.window.decorView)
        if (fullScreen) {
            bars.systemBarsBehavior = WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
            bars.hide(WindowInsetsCompat.Type.systemBars())
            activity.requestedOrientation = if (landscape == true) {
                ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE
            } else {
                ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
            }
        } else {
            bars.show(WindowInsetsCompat.Type.systemBars())
            activity.requestedOrientation = ActivityInfo.SCREEN_ORIENTATION_UNSPECIFIED
        }
    }
}

/** Hosts the tab's GeckoSession."""),
        ]),
    ])
