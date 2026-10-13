"""BUG-029: a position report sent before the app's own seek must not undo it.

Phone 2026-10-13 (logs/bug027-run1): seekTo 20 s, skip forward (app recorded 30 s),
then a report the page had sent at 20 s arrived through Gecko after the seek and
overwrote the 30; the next skip back asked the page for 10 s (fixture server: one
seeked per command, t=20, 30, 10). For SEEK_SETTLE_MS after a seek the app sent, a
report farther from the target than 1 s plus the time played since is ignored.
"""
from patch_support import apply

CONTROLS = "app/src/main/java/com/voidhorizon/browser/media/MediaControls.kt"
PLAYBACK = "app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt"
UNIT = "app/src/test/java/com/voidhorizon/browser/media/MediaControlsTest.kt"

apply([
    (CONTROLS, [
        ("    fun skipTarget(now: Double, forward: Boolean, duration: Double): Double =\n"
         "        (now + if (forward) SEEK_STEP_SECONDS else -SEEK_STEP_SECONDS).coerceIn(0.0, duration)\n",
         "    fun skipTarget(now: Double, forward: Boolean, duration: Double): Double =\n"
         "        (now + if (forward) SEEK_STEP_SECONDS else -SEEK_STEP_SECONDS).coerceIn(0.0, duration)\n"
         "\n"
         "    /** BUG-029: how long after the app's own seek an earlier position report may still arrive. */\n"
         "    const val SEEK_SETTLE_MS = 1_500L\n"
         "\n"
         "    /**\n"
         "     * BUG-029: a report the page sent before the app's seek reached it can arrive after the\n"
         "     * seek. Within [SEEK_SETTLE_MS], a report farther from [target] than 1 s plus the time\n"
         "     * played since ([elapsedMs] at [rate]) is that stale report.\n"
         "     */\n"
         "    fun staleAfterSeek(reported: Double, target: Double, rate: Double, elapsedMs: Long): Boolean {\n"
         "        if (elapsedMs !in 0 until SEEK_SETTLE_MS) return false\n"
         "        val played = (if (rate.isFinite() && rate > 0) rate else 1.0) * elapsedMs / 1000.0\n"
         "        return reported < target - 1.0 || reported > target + 1.0 + played\n"
         "    }\n"),
    ]),
    (PLAYBACK, [
        ("    private val positions = java.util.WeakHashMap<GeckoSession, Reported>()\n",
         "    private val positions = java.util.WeakHashMap<GeckoSession, Reported>()\n"
         "\n"
         "    /** BUG-029: the app's own last seek per page, so a report sent before it cannot undo it. */\n"
         "    private class SentSeek(val target: Double, val at: Long)\n"
         "    private val seeksSent = java.util.WeakHashMap<GeckoSession, SentSeek>()\n"),
        ("        override fun onPositionState(session: GeckoSession, mediaSession: MediaSession, state: MediaSession.PositionState) {\n",
         "        override fun onPositionState(session: GeckoSession, mediaSession: MediaSession, state: MediaSession.PositionState) {\n"
         "            seeksSent[session]?.let { sent ->\n"
         "                val elapsed = SystemClock.elapsedRealtime() - sent.at\n"
         "                if (MediaControls.staleAfterSeek(state.position, sent.target, state.playbackRate, elapsed)) return\n"
         "                seeksSent.remove(session)\n"
         "            }\n"),
        ("    fun release(session: GeckoSession) {\n"
         "        pageFeatures.remove(session)\n"
         "        positions.remove(session)\n",
         "    fun release(session: GeckoSession) {\n"
         "        pageFeatures.remove(session)\n"
         "        positions.remove(session)\n"
         "        seeksSent.remove(session)\n"),
        ("        media.seekTo(target, false)\n"
         "        positions[session] = now.copy(position = target)\n",
         "        media.seekTo(target, false)\n"
         "        seeksSent[session] = SentSeek(target, SystemClock.elapsedRealtime())\n"
         "        positions[session] = now.copy(position = target)\n"),
    ]),
    (UNIT, [
        ("    @Test\n"
         "    fun positionsAreFiniteAndAdvanceOnlyWhilePlaying() {\n",
         "    @Test\n"
         "    fun bug029AReportFromBeforeTheAppsSeekIsStale() {\n"
         "        assertTrue(MediaControls.staleAfterSeek(20.2, 30.0, 1.0, 90)) // the phone case\n"
         "        assertTrue(MediaControls.staleAfterSeek(45.0, 30.0, 1.0, 200))\n"
         "        assertFalse(MediaControls.staleAfterSeek(30.05, 30.0, 1.0, 90)) // the seek's own report\n"
         "        assertFalse(MediaControls.staleAfterSeek(31.2, 30.0, 1.0, 1_000)) // played on since\n"
         "        assertFalse(MediaControls.staleAfterSeek(20.0, 30.0, 1.0, 1_500)) // later: the page moved itself\n"
         "    }\n"
         "\n"
         "    @Test\n"
         "    fun positionsAreFiniteAndAdvanceOnlyWhilePlaying() {\n"),
    ]),
])
