"""BUG-125: a background track that the engine reports only as "paused" at its end still gets the handoff.

At the end of a track Gecko's page process sends paused, silent, stopped. GeckoView turns "paused" into
onStop only when "stopped" has already arrived (GeckoViewMediaControl.sys.mjs, handlePlaybackStateChanged);
otherwise the app gets onPause. onDeactivated does not follow for a page that uses the Media Session API:
"silent" came before "stopped", so MediaStatusManager never clears the active media session and
MediaController::ShouldDeactivateController stays false. Read at FIREFOX_162_0_2_RELEASE.
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/media/MediaControls.kt", [
        ('''    const val END_PAUSE_GAP_MS = 3_000L
''', '''    const val END_PAUSE_GAP_MS = 3_000L
    const val END_POSITION_GAP_SECONDS = 1.0
'''),
        ('''    /**
     * What the engine supports for a session before any change is reported (BUG-026).
''', '''    /**
     * BUG-125: at a track's end the engine may report only a pause. A page that has just paused within
     * [END_POSITION_GAP_SECONDS] of a known end has finished; live streams have no end.
     */
    fun pausedAtEnd(position: Double, duration: Double, pausedAgoMs: Long) = known(duration, position) &&
        duration - position <= END_POSITION_GAP_SECONDS && pausedAgoMs in 0..END_PAUSE_GAP_MS

    /**
     * What the engine supports for a session before any change is reported (BUG-026).
'''),
    ]),
    ("app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt", [
        (''' * Stop, Pause, unplugged headphones or lost audio focus end the wait and keep the page's
 * next track from sounding while the app stays hidden.
''', ''' * Stop, Pause, unplugged headphones or lost audio focus end the wait and keep the page's
 * next track from sounding while the app stays hidden.
 * BUG-125: Gecko may report a track's end only as a pause. A hidden page that pauses itself at the
 * end of its media gets the same wait; a pause the app asked for never does.
'''),
        ('''    private var pausedAt = 0L
''', '''    private var pausedAt = 0L
    private var pauseSent = false
'''),
        ('''            playing = true
            requestFocus()
''', '''            playing = true
            pauseSent = false
            requestFocus()
'''),
        ('''            pausedAt = SystemClock.elapsedRealtime()
            playing = false
            update()
''', '''            pausedAt = SystemClock.elapsedRealtime()
            playing = false
            if (!endedAsPause()) update()
'''),
        ('''                positions.remove(session)
            }
            if (session === owner) update()
''', '''                positions.remove(session)
            }
            if (session === owner && !endedAsPause()) update()
'''),
        ('''        if (handoff) decline() else gecko?.pause()
    }
''', '''        if (handoff) {
            decline()
        } else {
            pauseSent = true
            gecko?.pause()
        }
    }

    /** BUG-125: starts the handoff when the last pause was a hidden page's own, at the end of its media. */
    private fun endedAsPause(): Boolean {
        if (gecko == null || playing || pauseSent || visible || !MediaPlaybackService.running) return false
        val at = owner?.let { positions[it] } ?: return false
        if (!MediaControls.pausedAtEnd(at.position, at.duration, SystemClock.elapsedRealtime() - pausedAt)) return false
        Log.i(TAG, "handoff: end reported as a pause")
        pageEnded()
        return true
    }
'''),
        ('''        endHandoff()
        playing = false
        owner = null
''', '''        endHandoff()
        playing = false
        pauseSent = false
        owner = null
'''),
        ('''            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT ->
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_TRANSIENT_LOSS)
            AudioManager.AUDIOFOCUS_LOSS -> {
                hasFocus = false
''', '''            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT -> {
                pauseSent = true
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_TRANSIENT_LOSS)
            }
            AudioManager.AUDIOFOCUS_LOSS -> {
                hasFocus = false
                pauseSent = true
'''),
    ]),
    ("app/src/test/java/com/voidhorizon/browser/media/MediaControlsTest.kt", [
        ('''    @Test
    fun skipsStayInsideTheMedia() {
''', '''    @Test
    fun bug125APauseAtTheEndIsAnEnding() {
        assertTrue(MediaControls.pausedAtEnd(59.831, 60.0, 0)) // the phone case
        assertTrue(MediaControls.pausedAtEnd(60.0, 60.0, 50))
        assertFalse(MediaControls.pausedAtEnd(57.0, 60.0, 0)) // paused mid-track
        assertFalse(MediaControls.pausedAtEnd(60.0, 60.0, 3_001)) // paused earlier, reported now
        assertFalse(MediaControls.pausedAtEnd(3_600.0, Double.POSITIVE_INFINITY, 0)) // live stream
    }

    @Test
    fun skipsStayInsideTheMedia() {
'''),
    ]),
])
