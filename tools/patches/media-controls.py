"""Lock-screen / media-card previous, next, skip and Stop controls (owner request 2026-10-13).

New files (created directly): media/MediaControls.kt, drawable/ic_media_skip_back.xml,
ic_media_skip_forward.xml, ic_media_stop.xml, fixture and tests.
"""
from patch_support import apply

MEDIA = "app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt"
SERVICE = "app/src/main/java/com/voidhorizon/browser/media/MediaPlaybackService.kt"
STRINGS = "app/src/main/res/values/strings.xml"

OLD_UPDATE = (
    "        platform.setMetadata(\n"
    "            MediaMetadata.Builder()\n"
    "                .putString(MediaMetadata.METADATA_KEY_TITLE, title.ifEmpty { context.getString(R.string.media_untitled) })\n"
    "                .putString(MediaMetadata.METADATA_KEY_ARTIST, artist)\n"
    "                .build(),\n"
    "        )\n"
    "        platform.setPlaybackState(\n"
    "            PlaybackState.Builder()\n"
    "                .setActions(\n"
    "                    PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or\n"
    "                        PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_STOP,\n"
    "                )\n"
    "                .setState(\n"
    "                    if (playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED,\n"
    "                    PlaybackState.PLAYBACK_POSITION_UNKNOWN,\n"
    "                    if (playing) 1f else 0f,\n"
    "                )\n"
    "                .build(),\n"
    "        )\n"
    "        setNoisyReceiver(playing)\n"
    "        main.removeCallbacks(pausedTimeout)\n"
    "        if (!playing) main.postDelayed(pausedTimeout, PAUSED_LIMIT_MS)\n"
    "        // Paused media past the limit stays without a service until the user plays again.\n"
    "        if (playing || MediaPlaybackService.running) MediaPlaybackService.show(context, notification())\n"
    "    }\n"
)

NEW_UPDATE = (
    "        val plan = controls()\n"
    "        val meta = MediaMetadata.Builder()\n"
    "            .putString(MediaMetadata.METADATA_KEY_TITLE, title.ifEmpty { context.getString(R.string.media_untitled) })\n"
    "            .putString(MediaMetadata.METADATA_KEY_ARTIST, artist)\n"
    "        val now = positionNow()\n"
    "        if (plan.seekBar && now != null) meta.putLong(MediaMetadata.METADATA_KEY_DURATION, (now.duration * 1000).toLong())\n"
    "        platform.setMetadata(meta.build())\n"
    "        platform.setPlaybackState(playbackState(plan, now))\n"
    "        if (plan != reservedFor) {\n"
    "            // Android 13+ cards fill an empty ⏮/⏭ slot with the first custom action; keep Stop out of them.\n"
    "            platform.setExtras(Bundle().apply {\n"
    "                putBoolean(RESERVE_PREVIOUS, plan.previous == MediaControls.Slot.NONE)\n"
    "                putBoolean(RESERVE_NEXT, plan.next == MediaControls.Slot.NONE)\n"
    "            })\n"
    "            reservedFor = plan\n"
    "        }\n"
    "        setNoisyReceiver(playing)\n"
    "        main.removeCallbacks(pausedTimeout)\n"
    "        if (!playing) main.postDelayed(pausedTimeout, PAUSED_LIMIT_MS)\n"
    "        // Paused media past the limit stays without a service until the user plays again.\n"
    "        // Position reports change no notification content, so they don't repost it.\n"
    "        val key = listOf(playing, title, artist, plan)\n"
    "        if ((playing || MediaPlaybackService.running) && (key != postedKey || !MediaPlaybackService.running)) {\n"
    "            postedKey = key\n"
    "            MediaPlaybackService.show(context, notification())\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private fun playbackState(plan: MediaControls.Plan, now: Reported?): PlaybackState {\n"
    "        var actions = PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or\n"
    "            PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_STOP\n"
    "        if (plan.previous == MediaControls.Slot.TRACK) actions = actions or PlaybackState.ACTION_SKIP_TO_PREVIOUS\n"
    "        if (plan.next == MediaControls.Slot.TRACK) actions = actions or PlaybackState.ACTION_SKIP_TO_NEXT\n"
    "        if (plan.seekBar) actions = actions or PlaybackState.ACTION_SEEK_TO\n"
    "        val builder = PlaybackState.Builder().setActions(actions)\n"
    "        if (plan.previous == MediaControls.Slot.SEEK) {\n"
    "            builder.addCustomAction(customAction(MediaPlaybackService.ACTION_REWIND, R.string.media_skip_back, R.drawable.ic_media_skip_back))\n"
    "        }\n"
    "        if (plan.next == MediaControls.Slot.SEEK) {\n"
    "            builder.addCustomAction(customAction(MediaPlaybackService.ACTION_FORWARD, R.string.media_skip_forward, R.drawable.ic_media_skip_forward))\n"
    "        }\n"
    "        builder.addCustomAction(customAction(MediaPlaybackService.ACTION_STOP, R.string.media_stop, R.drawable.ic_media_stop))\n"
    "        val state = if (playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED\n"
    "        if (plan.seekBar && now != null) {\n"
    "            builder.setState(state, (now.position * 1000).toLong(), if (playing) now.rate.toFloat() else 0f, now.at)\n"
    "        } else {\n"
    "            builder.setState(state, PlaybackState.PLAYBACK_POSITION_UNKNOWN, if (playing) 1f else 0f)\n"
    "        }\n"
    "        return builder.build()\n"
    "    }\n"
    "\n"
    "    private fun customAction(action: String, label: Int, icon: Int) =\n"
    "        PlaybackState.CustomAction.Builder(action, context.getString(label), icon).build()\n"
    "\n"
    "    private fun featuresOf(session: GeckoSession?): Long =\n"
    "        session?.let { pageFeatures[it] } ?: MediaSession.Feature.NONE\n"
    "\n"
    "    private fun controls() = MediaControls.plan(featuresOf(owner), owner?.let { positions[it] } != null)\n"
    "\n"
    "    /** The controlled page's position now, advanced from its last report while playing; null when unknown. */\n"
    "    private fun positionNow(): Reported? {\n"
    "        val reported = owner?.let { positions[it] } ?: return null\n"
    "        val at = SystemClock.elapsedRealtime()\n"
    "        return reported.copy(\n"
    "            position = MediaControls.extrapolate(reported.position, reported.rate, at - reported.at, playing, reported.duration),\n"
    "            at = at,\n"
    "        )\n"
    "    }\n"
    "\n"
    "    /** ±10 s within the page's reported position, else the page's own seek step. Controlled session only. */\n"
    "    private fun skip(forward: Boolean) {\n"
    "        val session = owner ?: return\n"
    "        val media = gecko ?: return\n"
    "        val features = featuresOf(session)\n"
    "        val now = positionNow()\n"
    "        when {\n"
    "            features has MediaSession.Feature.SEEK_TO && now != null ->\n"
    "                seekTo(MediaControls.skipTarget(now.position, forward, now.duration))\n"
    "            forward && features has MediaSession.Feature.SEEK_FORWARD -> media.seekForward()\n"
    "            !forward && features has MediaSession.Feature.SEEK_BACKWARD -> media.seekBackward()\n"
    "        }\n"
    "    }\n"
    "\n"
    "    private fun seekTo(seconds: Double) {\n"
    "        val session = owner ?: return\n"
    "        val media = gecko ?: return\n"
    "        val now = positionNow() ?: return\n"
    "        if (!(featuresOf(session) has MediaSession.Feature.SEEK_TO)) return\n"
    "        val target = seconds.coerceIn(0.0, now.duration)\n"
    "        media.seekTo(target, false)\n"
    "        positions[session] = now.copy(position = target)\n"
    "        update()\n"
    "    }\n"
)

OLD_NOTIFICATION_ACTIONS = (
    "        val stop = action(android.R.drawable.ic_menu_close_clear_cancel, R.string.media_stop, MediaPlaybackService.ACTION_STOP)\n"
    "        return Notification.Builder(context, CHANNEL)\n"
)
NEW_NOTIFICATION_ACTIONS = (
    "        val stop = action(android.R.drawable.ic_menu_close_clear_cancel, R.string.media_stop, MediaPlaybackService.ACTION_STOP)\n"
    "        // Android 12 and lower draw these actions; 13+ cards are built from the session's PlaybackState.\n"
    "        val plan = controls()\n"
    "        val actions = mutableListOf<Notification.Action>()\n"
    "        val compact = mutableListOf<Int>()\n"
    "        slotAction(plan.previous, forward = false)?.let { compact += actions.size; actions += it }\n"
    "        compact += actions.size\n"
    "        actions += toggle\n"
    "        slotAction(plan.next, forward = true)?.let { compact += actions.size; actions += it }\n"
    "        actions += stop\n"
    "        return Notification.Builder(context, CHANNEL)\n"
)

apply([
    (MEDIA, [
        ("import android.os.Handler\n", "import android.os.Bundle\nimport android.os.Handler\n"),
        ("import android.os.Looper\n", "import android.os.Looper\nimport android.os.SystemClock\n"),
        ("    private var noisyRegistered = false\n",
         "    private var noisyRegistered = false\n"
         "\n"
         "    // What each page session supports and where it is (GeckoView may report before activation).\n"
         "    private val pageFeatures = java.util.WeakHashMap<GeckoSession, Long>()\n"
         "    private val positions = java.util.WeakHashMap<GeckoSession, Reported>()\n"
         "    private var reservedFor: MediaControls.Plan? = null\n"
         "    private var postedKey: List<Any>? = null\n"),
        ("            override fun onStop() { stop() }\n        }, main)\n",
         "            override fun onStop() { stop() }\n"
         "            override fun onSkipToPrevious() { onNotificationAction(MediaPlaybackService.ACTION_PREVIOUS) }\n"
         "            override fun onSkipToNext() { onNotificationAction(MediaPlaybackService.ACTION_NEXT) }\n"
         "            override fun onSeekTo(pos: Long) { seekTo(pos / 1000.0) }\n"
         "            override fun onCustomAction(action: String, extras: Bundle?) { onNotificationAction(action) }\n"
         "        }, main)\n"),
        ("        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            control(session, mediaSession)\n"
         "            playing = true\n",
         "        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {\n"
         "            control(session, mediaSession)\n"
         "            if (!playing) positionNow()?.let { positions[session] = it } // advance from now, not from the report\n"
         "            playing = true\n"),
        ("            if (session !== owner) return\n"
         "            playing = false\n",
         "            if (session !== owner) return\n"
         "            positionNow()?.let { positions[session] = it } // keep where it paused\n"
         "            playing = false\n"),
        ("        override fun onFullscreen(\n",
         "        override fun onFeatures(session: GeckoSession, mediaSession: MediaSession, features: Long) {\n"
         "            pageFeatures[session] = features\n"
         "            if (session === owner) update()\n"
         "        }\n"
         "\n"
         "        override fun onPositionState(session: GeckoSession, mediaSession: MediaSession, state: MediaSession.PositionState) {\n"
         "            if (MediaControls.known(state.duration, state.position)) {\n"
         "                positions[session] = Reported(state.position, state.duration, state.playbackRate, SystemClock.elapsedRealtime())\n"
         "            } else {\n"
         "                positions.remove(session)\n"
         "            }\n"
         "            if (session === owner) update()\n"
         "        }\n"
         "\n"
         "        override fun onFullscreen(\n"),
        ("    fun release(session: GeckoSession) {\n",
         "    fun release(session: GeckoSession) {\n"
         "        pageFeatures.remove(session)\n"
         "        positions.remove(session)\n"),
        ("            MediaPlaybackService.ACTION_STOP -> stop()\n        }\n",
         "            MediaPlaybackService.ACTION_STOP -> stop()\n"
         "            // Previous/next go to the controlled page only, and only when it offers them.\n"
         "            MediaPlaybackService.ACTION_PREVIOUS ->\n"
         "                if (featuresOf(owner) has MediaSession.Feature.PREVIOUS_TRACK) gecko?.previousTrack()\n"
         "            MediaPlaybackService.ACTION_NEXT ->\n"
         "                if (featuresOf(owner) has MediaSession.Feature.NEXT_TRACK) gecko?.nextTrack()\n"
         "            MediaPlaybackService.ACTION_REWIND -> skip(forward = false)\n"
         "            MediaPlaybackService.ACTION_FORWARD -> skip(forward = true)\n"
         "        }\n"),
        (OLD_UPDATE, NEW_UPDATE),
        ("    private fun hideNotification() {\n",
         "    private fun hideNotification() {\n        postedKey = null\n"),
        (OLD_NOTIFICATION_ACTIONS, NEW_NOTIFICATION_ACTIONS),
        ("            .addAction(toggle)\n"
         "            .addAction(stop)\n"
         "            .setStyle(Notification.MediaStyle().setMediaSession(platform.sessionToken).setShowActionsInCompactView(0, 1))\n"
         "            .build()\n"
         "    }\n",
         "            .apply { actions.forEach { addAction(it) } }\n"
         "            .setStyle(\n"
         "                Notification.MediaStyle().setMediaSession(platform.sessionToken)\n"
         "                    .setShowActionsInCompactView(*compact.toIntArray()),\n"
         "            )\n"
         "            .build()\n"
         "    }\n"
         "\n"
         "    private fun slotAction(slot: MediaControls.Slot, forward: Boolean): Notification.Action? = when (slot) {\n"
         "        MediaControls.Slot.TRACK -> if (forward) {\n"
         "            action(android.R.drawable.ic_media_next, R.string.media_next, MediaPlaybackService.ACTION_NEXT)\n"
         "        } else {\n"
         "            action(android.R.drawable.ic_media_previous, R.string.media_previous, MediaPlaybackService.ACTION_PREVIOUS)\n"
         "        }\n"
         "        MediaControls.Slot.SEEK -> if (forward) {\n"
         "            action(R.drawable.ic_media_skip_forward, R.string.media_skip_forward, MediaPlaybackService.ACTION_FORWARD)\n"
         "        } else {\n"
         "            action(R.drawable.ic_media_skip_back, R.string.media_skip_back, MediaPlaybackService.ACTION_REWIND)\n"
         "        }\n"
         "        MediaControls.Slot.NONE -> null\n"
         "    }\n"),
        ("    companion object {\n        private const val TAG = \"VHMedia\"\n",
         "    /** A page's reported position (seconds) at [at] (elapsedRealtime ms). */\n"
         "    private data class Reported(val position: Double, val duration: Double, val rate: Double, val at: Long)\n"
         "\n"
         "    private infix fun Long.has(feature: Long) = this and feature != 0L\n"
         "\n"
         "    /** The platform session token, for tests that drive the controls like the system UI does. */\n"
         "    internal val sessionToken get() = platform.sessionToken\n"
         "\n"
         "    companion object {\n        private const val TAG = \"VHMedia\"\n"
         "        // androidx.media MediaConstants SESSION_EXTRAS_KEY_SLOT_RESERVATION_SKIP_TO_PREV / _NEXT.\n"
         "        private const val RESERVE_PREVIOUS = \"android.media.playback.ALWAYS_RESERVE_SPACE_FOR.ACTION_SKIP_TO_PREVIOUS\"\n"
         "        private const val RESERVE_NEXT = \"android.media.playback.ALWAYS_RESERVE_SPACE_FOR.ACTION_SKIP_TO_NEXT\"\n"),
    ]),
    (SERVICE, [
        ("            ACTION_PLAY, ACTION_PAUSE, ACTION_STOP -> {\n",
         "            ACTION_PLAY, ACTION_PAUSE, ACTION_STOP, ACTION_PREVIOUS, ACTION_NEXT, ACTION_REWIND, ACTION_FORWARD -> {\n"),
        ("        const val ACTION_STOP = \"com.voidhorizon.browser.media.STOP\"\n",
         "        const val ACTION_STOP = \"com.voidhorizon.browser.media.STOP\"\n"
         "        const val ACTION_PREVIOUS = \"com.voidhorizon.browser.media.PREVIOUS\"\n"
         "        const val ACTION_NEXT = \"com.voidhorizon.browser.media.NEXT\"\n"
         "        const val ACTION_REWIND = \"com.voidhorizon.browser.media.REWIND\"\n"
         "        const val ACTION_FORWARD = \"com.voidhorizon.browser.media.FORWARD\"\n"),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ("from history_fixtures import history_response\n",
         "from history_fixtures import history_response\n"
         "from media_controls_fixtures import media_controls_response\n"),
        ("            if p.startswith(\"/history/\"):\n",
         "            controls = media_controls_response(p, query, run, THIRD)\n"
         "            if controls is not None:\n"
         "                return self.send(*controls)\n"
         "            if p.startswith(\"/history/\"):\n"),
    ]),
    (STRINGS, [
        ("    <string name=\"media_stop\">Stop</string>\n",
         "    <string name=\"media_stop\">Stop</string>\n"
         "    <string name=\"media_previous\">Previous</string>\n"
         "    <string name=\"media_next\">Next</string>\n"
         "    <string name=\"media_skip_back\">Skip back</string>\n"
         "    <string name=\"media_skip_forward\">Skip forward</string>\n"),
    ]),
])
