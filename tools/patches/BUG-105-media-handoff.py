"""Hold the media service through a bounded handoff when hidden page media ends by itself."""
from patch_support import apply

MEDIA = "app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt"

apply([
    (MEDIA, [
        ("import android.os.Looper\n",
         "import android.os.Looper\n"
         "import android.os.PowerManager\n"),
        (" * [PAUSED_LIMIT_MS]. Page-provided metadata is shown only as plain, truncated text.\n",
         " * [PAUSED_LIMIT_MS]. Page-provided metadata is shown only as plain, truncated text.\n"
         " *\n"
         " * BUG-105: Android refuses to start a foreground service from the background and freezes\n"
         " * the app soon after the old one stops. So when hidden page media ends by itself, the\n"
         " * service, audio focus and CPU are held for at most [HANDOFF_MS] while the page decides on\n"
         " * its next track (a site's up-next countdown). The page alone decides; nothing here plays.\n"
         " * Stop, Pause, unplugged headphones or lost audio focus end the wait and keep the page's\n"
         " * next track from sounding while the app stays hidden.\n"),
        ("    private var noisyRegistered = false\n",
         "    private var noisyRegistered = false\n"
         "    private var handoff = false\n"
         "    private var pausedAt = 0L\n"
         "    private var declined: GeckoSession? = null\n"
         "    private var declinedUntil = 0L\n"
         "    private val wakeLock = context.getSystemService(PowerManager::class.java)\n"
         "        .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, \"VoidHorizon:mediaHandoff\")\n"
         "        .apply { setReferenceCounted(false) }\n"
         "\n"
         "    /** True while the browser's activity is started. Coming back ends a handoff: the page is on screen. */\n"
         "    var visible = false\n"
         "        set(value) {\n"
         "            field = value\n"
         "            if (value) {\n"
         "                declined = null\n"
         "                if (handoff) release()\n"
         "            }\n"
         "        }\n"),
        ("            override fun onPause() { gecko?.pause() }\n",
         "            override fun onPause() { pause() }\n"),
        ("if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) gecko?.pause()\n",
         "if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) pause()\n"),
        ("    private val pausedTimeout = Runnable { if (!playing) hideNotification() }\n",
         "    private val pausedTimeout = Runnable { if (!playing) hideNotification() }\n"
         "\n"
         "    private val handoffTimeout = Runnable {\n"
         "        Log.i(TAG, \"handoff: no next media\")\n"
         "        release()\n"
         "    }\n"),
        ("        override fun onActivated(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session in closedSessions) return\n",
         "        override fun onActivated(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session in closedSessions || isDeclined(session)) return\n"),
        ("        override fun onDeactivated(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session === owner) release()\n",
         "        override fun onDeactivated(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session === owner) pageEnded()\n"),
        ("        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session in closedSessions) return\n",
         "        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session in closedSessions) return\n"
         "            if (isDeclined(session)) {\n"
         "                mediaSession.pause()\n"
         "                return\n"
         "            }\n"),
        ("            positionNow()?.let { positions[session] = it } // keep where it paused\n",
         "            positionNow()?.let { positions[session] = it } // keep where it paused\n"
         "            pausedAt = SystemClock.elapsedRealtime()\n"),
        ("        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session === owner) release()\n",
         "        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            if (session === owner) pageEnded()\n"),
        ("    fun stop() {\n"
         "        gecko?.stop()\n",
         "    fun stop() {\n"
         "        if (handoff) {\n"
         "            decline()\n"
         "            return\n"
         "        }\n"
         "        gecko?.stop()\n"),
        ("        seeksSent.remove(session)\n"
         "        if (session === fullscreenSession) {\n",
         "        seeksSent.remove(session)\n"
         "        if (session === declined) declined = null\n"
         "        if (session === fullscreenSession) {\n"),
        ("            MediaPlaybackService.ACTION_PAUSE -> gecko?.pause()\n",
         "            MediaPlaybackService.ACTION_PAUSE -> pause()\n"),
        ("    private fun control(session: GeckoSession, mediaSession: MediaSession) {\n",
         "    private fun pause() {\n"
         "        if (handoff) decline() else gecko?.pause()\n"
         "    }\n"
         "\n"
         "    /** Page media stopped by itself or timed out; engine callbacks only, never the user's Stop. */\n"
         "    private fun pageEnded() {\n"
         "        if (handoff) return\n"
         "        val pausedAgo = SystemClock.elapsedRealtime() - pausedAt\n"
         "        if (visible || !MediaPlaybackService.running || !MediaControls.endedNaturally(playing, pausedAgo)) {\n"
         "            release()\n"
         "            return\n"
         "        }\n"
         "        Log.i(TAG, \"handoff: waiting for next media\")\n"
         "        handoff = true\n"
         "        playing = false\n"
         "        gecko = null\n"
         "        main.removeCallbacks(pausedTimeout)\n"
         "        main.postDelayed(handoffTimeout, HANDOFF_MS)\n"
         "        wakeLock.acquire(HANDOFF_MS)\n"
         "        platform.setPlaybackState(\n"
         "            PlaybackState.Builder().setActions(PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_STOP)\n"
         "                .addCustomAction(customAction(MediaPlaybackService.ACTION_STOP, R.string.media_stop, R.drawable.ic_media_stop))\n"
         "                .setState(PlaybackState.STATE_BUFFERING, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 0f).build(),\n"
         "        )\n"
         "    }\n"
         "\n"
         "    /** The user or another app ended the wait: the page's next track must not sound while hidden. */\n"
         "    private fun decline() {\n"
         "        Log.i(TAG, \"handoff: declined\")\n"
         "        declined = owner\n"
         "        declinedUntil = SystemClock.elapsedRealtime() + HANDOFF_MS\n"
         "        release()\n"
         "    }\n"
         "\n"
         "    private fun isDeclined(session: GeckoSession) =\n"
         "        session === declined && !visible && SystemClock.elapsedRealtime() < declinedUntil\n"
         "\n"
         "    private fun endHandoff() {\n"
         "        handoff = false\n"
         "        main.removeCallbacks(handoffTimeout)\n"
         "        if (wakeLock.isHeld) wakeLock.release()\n"
         "    }\n"
         "\n"
         "    private fun control(session: GeckoSession, mediaSession: MediaSession) {\n"
         "        if (handoff) {\n"
         "            Log.i(TAG, \"handoff: next media\")\n"
         "            endHandoff()\n"
         "        }\n"
         "        declined = null\n"),
        ("    private fun release() {\n"
         "        playing = false\n",
         "    private fun release() {\n"
         "        endHandoff()\n"
         "        playing = false\n"),
        ("    private fun onFocusChange(change: Int) {\n",
         "    private fun onFocusChange(change: Int) {\n"
         "        if (handoff) {\n"
         "            if (change == AudioManager.AUDIOFOCUS_LOSS || change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) {\n"
         "                hasFocus = false\n"
         "                decline()\n"
         "            }\n"
         "            return\n"
         "        }\n"),
        ("        const val PAUSED_LIMIT_MS = 10 * 60 * 1000L\n",
         "        const val PAUSED_LIMIT_MS = 10 * 60 * 1000L\n"
         "        const val HANDOFF_MS = 45_000L\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/media/MediaControls.kt", [
        ("    const val SEEK_STEP_SECONDS = 10.0\n",
         "    const val SEEK_STEP_SECONDS = 10.0\n"
         "    const val END_PAUSE_GAP_MS = 3_000L\n"
         "\n"
         "    /**\n"
         "     * BUG-105: page media that stops while playing, or just after its end's pause report, ended\n"
         "     * by itself. Media paused earlier that the engine later deactivates did not.\n"
         "     */\n"
         "    fun endedNaturally(playing: Boolean, pausedAgoMs: Long) = playing || pausedAgoMs in 0..END_PAUSE_GAP_MS\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/media/MediaPlaybackService.kt", [
        (" * mediaPlayback foreground service (BUG-016). Runs only while page media is\n"
         " * active, so Android does not freeze the backgrounded browser mid-song. It owns\n",
         " * mediaPlayback foreground service (BUG-016). Runs only while page media is\n"
         " * active or in a bounded next-track handoff (BUG-105), so Android does not freeze\n"
         " * the backgrounded browser mid-song or between tracks. It owns\n"),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/MainActivity.kt", [
        ("        (application as VoidHorizonApp).engine().captureRuntime.foreground = true\n",
         "        (application as VoidHorizonApp).engine().captureRuntime.foreground = true\n"
         "        (application as VoidHorizonApp).media().visible = true\n"),
        ("        app.engine().captureRuntime.foreground = false\n",
         "        app.engine().captureRuntime.foreground = false\n"
         "        app.media().visible = false\n"),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/media/MediaControlsTest.kt", [
        ("    @Test\n"
         "    fun skipsStayInsideTheMedia() {\n",
         "    @Test\n"
         "    fun bug105OnlySelfEndedMediaGetsAHandoff() {\n"
         "        assertTrue(MediaControls.endedNaturally(playing = true, pausedAgoMs = 600_000))\n"
         "        assertTrue(MediaControls.endedNaturally(playing = false, pausedAgoMs = 200))\n"
         "        assertFalse(MediaControls.endedNaturally(playing = false, pausedAgoMs = 60_000))\n"
         "    }\n"
         "\n"
         "    @Test\n"
         "    fun skipsStayInsideTheMedia() {\n"),
    ]),
    ("tools/fixtures/youtube_chain_fixtures.py", [
        ("v.addEventListener('timeupdate',position);\n",
         "v.addEventListener('timeupdate',position);\n"
         "v.addEventListener('pause',()=>{if(!v.ended&&v.currentSrc)report('paused'+track);});\n"),
        (" v.removeAttribute('src');v.load();ms.metadata=null;ms.playbackState='none';\n",
         " v.removeAttribute('src');v.load();ms.metadata=null;ms.playbackState='none';\n"
         " if(chainId.startsWith('solo105'))return;\n"),
        ("const v=document.querySelector('video'),ms=navigator.mediaSession;\n",
         "const v=document.querySelector('video'),ms=navigator.mediaSession,chainId='RUN';\n"),
    ]),
    ("tools/fixtures/check_background_chain.py", [
        ('        shell("am", "start", "-n", PACKAGE + "/com.voidhorizon.browser.MainActivity")\n',
         '        returned = time.time()\n'
         '        shell("am", "start", "-n", PACKAGE + "/com.voidhorizon.browser.MainActivity")\n'),
        ('        print(json.dumps(report), flush=True)\n',
         '        if args.long:\n'
         '            ended = next((row["t"] for row in rows if row["path"].endswith("&ev=ended1")), None)\n'
         '            samples = [json.loads(line) for line in (out / "freezer.jsonl").read_text().splitlines()]\n'
         '            hidden = [s for s in samples if ended is not None and ended + 3 <= s["t"] <= returned]\n'
         '            report["hidden_samples"] = len(hidden)\n'
         '            report["service_always"] = all(s["media_service"] for s in hidden)\n'
         '            report["app_adj_max"] = max((s["procs"]["app"][0] for s in hidden if "app" in s["procs"]), default=None)\n'
         '            report["frozen_samples"] = sum(any(p[1] for p in s["procs"].values()) for s in hidden)\n'
         '            report["long_ok"] = (bool(hidden) and report["service_always"] and not report["frozen_samples"]\n'
         '                                 and report["app_adj_max"] is not None and report["app_adj_max"] <= 250)\n'
         '        print(json.dumps(report), flush=True)\n'),
        ('report.get("hidden_next") == args.expect_stall:\n',
         'report.get("hidden_next") == args.expect_stall or report.get("long_ok") is False:\n'),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/YouTubeBackgroundChainTest.kt", [
        ("import com.voidhorizon.browser.media.MediaPlaybackService\n",
         "import com.voidhorizon.browser.media.MediaPlayback\n"
         "import com.voidhorizon.browser.media.MediaPlaybackService\n"),
        ("    @Test fun explicitStopDoesNotBecomeANextTrack() = chain(idleGuard = true, stop = true)\n",
         "    @Test fun explicitStopDoesNotBecomeANextTrack() = chain(idleGuard = true, stop = true)\n"
         "\n"
         "    @Test fun stopDuringHandoffKeepsTheNextTrackSilent() = chain(stopInHandoff = true)\n"
         "\n"
         "    @Test fun returningEndsTheHandoff() = chain(returnInHandoff = true)\n"
         "\n"
         "    @Test fun handoffExpiresWithoutANextTrack() = chain(run = \"solo105\")\n"),
        ("    private fun chain(idleGuard: Boolean = false, stop: Boolean = false) {\n"
         "        val run = if (idleGuard) \"idle105\" else \"chain105\"\n",
         "    private fun chain(\n"
         "        idleGuard: Boolean = false,\n"
         "        stop: Boolean = false,\n"
         "        stopInHandoff: Boolean = false,\n"
         "        returnInHandoff: Boolean = false,\n"
         "        run: String = if (idleGuard) \"idle105\" else \"chain105\",\n"
         "    ) {\n"),
        ("            waitFor(20_000) { tab.title.endsWith(\"playing2\") && app.media().playing && MediaPlaybackService.running }\n",
         "            waitFor(5_000) { !app.media().active }\n"
         "            if (stopInHandoff) {\n"
         "                instrumentation.runOnMainSync {\n"
         "                    assertTrue(MediaPlaybackService.running)\n"
         "                    app.media().stop()\n"
         "                }\n"
         "                waitFor(20_000) { tab.title.endsWith(\"paused2\") }\n"
         "                instrumentation.runOnMainSync {\n"
         "                    assertTrue(!app.media().playing && !MediaPlaybackService.running)\n"
         "                }\n"
         "                return\n"
         "            }\n"
         "            if (returnInHandoff) {\n"
         "                instrumentation.runOnMainSync {\n"
         "                    assertTrue(MediaPlaybackService.running)\n"
         "                    compose.activity.startActivity(Intent(compose.activity, MainActivity::class.java))\n"
         "                }\n"
         "                waitFor(5_000) { !MediaPlaybackService.running }\n"
         "                return\n"
         "            }\n"
         "            if (run == \"solo105\") {\n"
         "                val waited = SystemClock.elapsedRealtime()\n"
         "                waitFor(MediaPlayback.HANDOFF_MS + 5_000) {\n"
         "                    if (SystemClock.elapsedRealtime() - waited < MediaPlayback.HANDOFF_MS - 5_000) {\n"
         "                        assertTrue(\"service dropped early\", MediaPlaybackService.running)\n"
         "                    }\n"
         "                    !MediaPlaybackService.running\n"
         "                }\n"
         "                return\n"
         "            }\n"
         "            // BUG-105: Android would refuse a restart outside instrumentation, so it must never stop here.\n"
         "            waitFor(20_000) {\n"
         "                assertTrue(\"service dropped before the next track\", MediaPlaybackService.running)\n"
         "                tab.title.endsWith(\"playing2\") && app.media().playing\n"
         "            }\n"),
    ]),
])
