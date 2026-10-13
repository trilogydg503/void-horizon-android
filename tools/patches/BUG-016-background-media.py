"""BUG-016: user-started page media keeps playing in the background.

Device evidence (Pixel 9a, 2026-10-12): after Home, (1) YouTube paused itself
within 3 s on visibilitychange while a non-pausing fixture kept playing, and
(2) Android froze all app processes 60-90 s later (cached app, no foreground
service). Fix:
  - media/MediaPlayback.kt + MediaPlaybackService.kt (new): GeckoView
    MediaSession -> Android MediaSession, media notification, audio focus
    forwarded to Gecko, becoming-noisy pause, mediaPlayback foreground service
    only while media is active; stop/task removal really stops.
  - Wiring here: tab sessions get the media delegate; crashed/replaced
    sessions release it; manifest service + FOREGROUND_SERVICE(_MEDIA_PLAYBACK)
    (normal, install-time); permission-set test updated.
  - assets/shield/youtube-background.js (new): YouTube-only MAIN-world script
    that keeps the page "visible", declared here in the built-in manifest.
"""
from patch_support import apply

TAB = "app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt"
APP = "app/src/main/java/com/voidhorizon/browser/VoidHorizonApp.kt"
MANIFEST = "app/src/main/AndroidManifest.xml"
STRINGS = "app/src/main/res/values/strings.xml"
PERMS_TEST = "app/src/androidTest/java/com/voidhorizon/browser/FoundationLaunchTest.kt"
SHIELD = "app/src/main/assets/shield/manifest.json"

if __name__ == "__main__":
    apply([
        (TAB, [
            ("import com.voidhorizon.browser.engine.BrowserEngine\n",
             "import com.voidhorizon.browser.engine.BrowserEngine\nimport com.voidhorizon.browser.media.MediaPlayback\n"),
            ("class BrowserTab(private val engine: BrowserEngine, val searchSettings: SearchSettings) {",
             "class BrowserTab(\n"
             "    private val engine: BrowserEngine,\n"
             "    val searchSettings: SearchSettings,\n"
             "    private val media: MediaPlayback,\n"
             ") {"),
            ("        val again = lastRequestedUrl\n        engine.protection.unbind(session)\n",
             "        val again = lastRequestedUrl\n        media.release(session)\n        engine.protection.unbind(session)\n"),
            ("        s.contentDelegate = Content()\n",
             "        s.contentDelegate = Content()\n        s.mediaSessionDelegate = media.delegate\n"),
            ("        private fun markCrashed(session: GeckoSession) {\n",
             "        private fun markCrashed(session: GeckoSession) {\n"
             "            media.release(session) // BUG-016: a dead page keeps no media notification or service.\n"),
        ]),
        (APP, [
            ("import com.voidhorizon.browser.engine.BrowserEngine\n",
             "import com.voidhorizon.browser.engine.BrowserEngine\nimport com.voidhorizon.browser.media.MediaPlayback\n"),
            ("    private var tab: BrowserTab? = null\n",
             "    private var tab: BrowserTab? = null\n    private var media: MediaPlayback? = null\n"),
            ("    fun tab(): BrowserTab = tab ?: BrowserTab(engine(), SearchSettings(this)).also { tab = it }\n",
             """    fun tab(): BrowserTab = tab ?: BrowserTab(engine(), SearchSettings(this), media()).also { tab = it }

    @MainThread
    fun media(): MediaPlayback = media ?: MediaPlayback(this).also { media = it }

    /** For the media service: never creates the bridge, so a stray service start plays nothing. */
    fun mediaOrNull(): MediaPlayback? = media
"""),
        ]),
        (MANIFEST, [
            ("""    <!-- Browsing (GeckoView). No other permissions. -->
    <uses-permission android:name="android.permission.INTERNET" />
""",
             """    <!-- Browsing (GeckoView). -->
    <uses-permission android:name="android.permission.INTERNET" />
    <!--
        BUG-016: a mediaPlayback foreground service runs only while page media
        is active, so Android does not freeze the app mid-song. Both are normal
        install-time permissions. Media-session notifications are exempt from
        the notification runtime permission.
    -->
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE" />
    <uses-permission android:name="android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK" />
"""),
            ("""        </activity>
    </application>""",
             """        </activity>

        <service
            android:name=".media.MediaPlaybackService"
            android:exported="false"
            android:foregroundServiceType="mediaPlayback" />
    </application>"""),
        ]),
        (STRINGS, [
            ("    <string name=\"notice_retry\">Retry</string>\n",
             "    <string name=\"notice_retry\">Retry</string>\n"
             "    <string name=\"media_channel\">Media playback</string>\n"
             "    <string name=\"media_untitled\">Playing in VOID HORIZON</string>\n"
             "    <string name=\"media_play\">Play</string>\n"
             "    <string name=\"media_pause\">Pause</string>\n"
             "    <string name=\"media_stop\">Stop</string>\n"),
        ]),
        (PERMS_TEST, [
            ("""        // INTERNET is ours; the other three are merged from GeckoView and are normal (no prompt).
        val reviewed = setOf(
            "android.permission.INTERNET",""",
             """        // INTERNET and the two media foreground-service permissions (BUG-016) are ours; the other
        // three are merged from GeckoView. All are normal install-time permissions (no prompt).
        val reviewed = setOf(
            "android.permission.INTERNET",
            "android.permission.FOREGROUND_SERVICE",
            "android.permission.FOREGROUND_SERVICE_MEDIA_PLAYBACK","""),
        ]),
        (SHIELD, [
            ('"version": "0.4.0"', '"version": "0.4.1"'),
            ("""      "match_about_blank": true
    }
  ],""",
             """      "match_about_blank": true
    },
    {
      "matches": [
        "*://youtube.com/*", "*://*.youtube.com/*",
        "*://youtube-nocookie.com/*", "*://*.youtube-nocookie.com/*",
        "*://youtubekids.com/*", "*://*.youtubekids.com/*"
      ],
      "js": ["youtube-background.js"],
      "run_at": "document_start",
      "all_frames": true,
      "world": "MAIN"
    }
  ],"""),
        ]),
    ])
