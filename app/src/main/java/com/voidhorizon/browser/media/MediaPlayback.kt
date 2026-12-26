package com.voidhorizon.browser.media

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.drawable.Icon
import android.media.AudioAttributes
import android.media.AudioFocusRequest
import android.media.AudioManager
import android.media.MediaMetadata
import android.media.session.PlaybackState
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import android.util.Log
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.core.content.ContextCompat
import com.voidhorizon.browser.MainActivity
import com.voidhorizon.browser.R
import org.mozilla.geckoview.GeckoSession
import org.mozilla.geckoview.MediaSession
import android.media.session.MediaSession as PlatformSession

/**
 * Keeps user-started page media alive in the background (BUG-016).
 *
 * GeckoView reports page media sessions; this bridges the most recently active
 * one to Android: a platform MediaSession with a media notification (play/pause,
 * stop), Android audio focus forwarded to Gecko, "becoming noisy" (headphones
 * unplugged) pauses, and a mediaPlayback foreground service while media is
 * active so Android does not freeze the backgrounded app.
 *
 * Audio is King: nothing here starts playback on its own. Stop really stops and
 * releases everything; paused media gives up the foreground service after
 * [PAUSED_LIMIT_MS]. Page-provided metadata is shown only as plain, truncated text.
 *
 * BUG-105: Android refuses to start a foreground service from the background and freezes
 * the app soon after the old one stops. So when hidden page media ends by itself, the
 * service, audio focus and CPU are held for at most [HANDOFF_MS] while the page decides on
 * its next track (a site's up-next countdown). The page alone decides; nothing here plays.
 * BUG-106: that page's session is active for the wait. Once its media ends, Gecko otherwise
 * throttles or suspends a hidden page's timers, which stalls the page's own countdown.
 * Stop, Pause, unplugged headphones or lost audio focus end the wait and keep the page's
 * next track from sounding while the app stays hidden.
 * BUG-125: Gecko may report a track's end only as a pause. A hidden page that pauses itself at the
 * end of its media gets the same wait; a pause the app asked for never does.
 */
class MediaPlayback(private val context: Context) {

    private val main = Handler(Looper.getMainLooper())
    private val audio = context.getSystemService(AudioManager::class.java)
    private val notifications = context.getSystemService(NotificationManager::class.java)

    private val closedSessions = java.util.WeakHashMap<GeckoSession, Boolean>()
    private var owner: GeckoSession? = null
    private var gecko: MediaSession? = null
    private var title = ""
    private var artist = ""
    private var hasFocus = false
    private var noisyRegistered = false
    private var handoff = false
    private var handoffSession: GeckoSession? = null
    private var pausedAt = 0L
    private var pauseSent = false
    private var declined: GeckoSession? = null
    private var declinedUntil = 0L
    private val wakeLock = context.getSystemService(PowerManager::class.java)
        .newWakeLock(PowerManager.PARTIAL_WAKE_LOCK, "VoidHorizon:mediaHandoff")
        .apply { setReferenceCounted(false) }

    /** True while the browser's activity is started. Coming back ends a handoff: the page is on screen. */
    var visible = false
        set(value) {
            field = value
            if (value) {
                declined = null
                if (handoff) release()
            }
        }

    // What each page session supports and where it is (GeckoView may report before activation).
    private val pageFeatures = java.util.WeakHashMap<GeckoSession, Long>()
    private val positions = java.util.WeakHashMap<GeckoSession, Reported>()

    /** BUG-029: the app's own last seek per page, so a report sent before it cannot undo it. */
    private class SentSeek(val target: Double, val at: Long)
    private val seeksSent = java.util.WeakHashMap<GeckoSession, SentSeek>()
    private var reservedFor: MediaControls.Plan? = null
    private var postedKey: List<Any>? = null

    /** True while the controlled page media is playing. */
    var playing = false
        private set

    /** True while page media is active and controlled (playing or paused). */
    val active: Boolean get() = gecko != null

    private val platform = PlatformSession(context, "VoidHorizonMedia").apply {
        setCallback(object : PlatformSession.Callback() {
            override fun onPlay() { gecko?.play() }
            override fun onPause() { pause() }
            override fun onStop() { stop() }
            override fun onSkipToPrevious() { onNotificationAction(MediaPlaybackService.ACTION_PREVIOUS) }
            override fun onSkipToNext() { onNotificationAction(MediaPlaybackService.ACTION_NEXT) }
            override fun onSeekTo(pos: Long) { seekTo(pos / 1000.0) }
            override fun onCustomAction(action: String, extras: Bundle?) { onNotificationAction(action) }
        }, main)
    }

    private val focusRequest = AudioFocusRequest.Builder(AudioManager.AUDIOFOCUS_GAIN)
        .setAudioAttributes(
            AudioAttributes.Builder()
                .setUsage(AudioAttributes.USAGE_MEDIA)
                .setContentType(AudioAttributes.CONTENT_TYPE_MOVIE)
                .build(),
        )
        .setOnAudioFocusChangeListener({ change -> onFocusChange(change) }, main)
        .build()

    private val noisy = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) pause()
        }
    }

    private val pausedTimeout = Runnable { if (!playing) hideNotification() }

    private val handoffTimeout = Runnable {
        Log.i(TAG, "handoff: no next media")
        release()
    }

    // BUG-017: the fullscreen media element's shape, so the UI can turn landscape video sideways.
    private var fullscreenSession: GeckoSession? by mutableStateOf(null)
    private var fullscreenIsLandscape: Boolean? by mutableStateOf(null)

    /** True when [session] shows a wider-than-tall media element in fullscreen; null = no preference. */
    fun fullscreenLandscape(session: GeckoSession): Boolean? =
        if (session === fullscreenSession) fullscreenIsLandscape else null

    val delegate = object : MediaSession.Delegate {
        override fun onActivated(session: GeckoSession, mediaSession: MediaSession) {
            if (session in closedSessions || isDeclined(session)) return
            control(session, mediaSession)
            update()
        }

        override fun onDeactivated(session: GeckoSession, mediaSession: MediaSession) {
            if (session === owner) pageEnded()
        }

        override fun onMetadata(session: GeckoSession, mediaSession: MediaSession, meta: MediaSession.Metadata) {
            if (session !== owner) return
            title = if (session.settings.usePrivateMode) context.getString(R.string.private_media) else plain(meta.title)
            artist = if (session.settings.usePrivateMode) "" else plain(meta.artist)
            update()
        }

        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {
            if (session in closedSessions) return
            if (isDeclined(session)) {
                mediaSession.pause()
                return
            }
            control(session, mediaSession)
            if (!playing) positionNow()?.let { positions[session] = it } // advance from now, not from the report
            playing = true
            pauseSent = false
            requestFocus()
            update()
        }

        override fun onPause(session: GeckoSession, mediaSession: MediaSession) {
            if (session !== owner) return
            positionNow()?.let { positions[session] = it } // keep where it paused
            pausedAt = SystemClock.elapsedRealtime()
            playing = false
            if (!endedAsPause()) update()
        }

        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {
            if (session === owner) pageEnded()
        }

        override fun onFeatures(session: GeckoSession, mediaSession: MediaSession, features: Long) {
            if (session in closedSessions) return
            pageFeatures[session] = features
            if (session === owner) update()
        }

        override fun onPositionState(session: GeckoSession, mediaSession: MediaSession, state: MediaSession.PositionState) {
            if (session in closedSessions) return
            seeksSent[session]?.let { sent ->
                val elapsed = SystemClock.elapsedRealtime() - sent.at
                if (MediaControls.staleAfterSeek(state.position, sent.target, state.playbackRate, elapsed)) return
                seeksSent.remove(session)
            }
            if (MediaControls.known(state.duration, state.position)) {
                positions[session] = Reported(state.position, state.duration, state.playbackRate, SystemClock.elapsedRealtime())
            } else {
                positions.remove(session)
            }
            if (session === owner && !endedAsPause()) update()
        }

        override fun onFullscreen(
            session: GeckoSession,
            mediaSession: MediaSession,
            enabled: Boolean,
            meta: MediaSession.ElementMetadata?,
        ) {
            if (session in closedSessions) return
            fullscreenSession = if (enabled) session else null
            fullscreenIsLandscape = if (enabled && meta != null && meta.width > 0 && meta.height > 0) {
                meta.width > meta.height
            } else {
                null
            }
        }
    }

    /** The user pressed Stop (notification, media controls) or removed the app task. */
    fun stop() {
        if (handoff) {
            decline()
            return
        }
        gecko?.stop()
        release()
    }

    /** A tab's session crashed, was killed or is being replaced: drop it without restarting anything. */
    fun release(session: GeckoSession) {
        closedSessions[session] = true
        pageFeatures.remove(session)
        positions.remove(session)
        seeksSent.remove(session)
        if (session === declined) declined = null
        if (session === fullscreenSession) {
            fullscreenSession = null
            fullscreenIsLandscape = null
        }
        if (session === owner) release()
    }

    internal fun onNotificationAction(action: String?) {
        when (action) {
            MediaPlaybackService.ACTION_PLAY -> gecko?.play()
            MediaPlaybackService.ACTION_PAUSE -> pause()
            MediaPlaybackService.ACTION_STOP -> stop()
            // Previous/next go to the controlled page only, and only when it offers them.
            MediaPlaybackService.ACTION_PREVIOUS ->
                if (featuresOf(owner) has MediaSession.Feature.PREVIOUS_TRACK) gecko?.previousTrack()
            MediaPlaybackService.ACTION_NEXT ->
                if (featuresOf(owner) has MediaSession.Feature.NEXT_TRACK) gecko?.nextTrack()
            MediaPlaybackService.ACTION_REWIND -> skip(forward = false)
            MediaPlaybackService.ACTION_FORWARD -> skip(forward = true)
        }
    }

    private fun pause() {
        if (handoff) {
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

    /** Page media stopped by itself or timed out; engine callbacks only, never the user's Stop. */
    private fun pageEnded() {
        if (handoff) return
        val pausedAgo = SystemClock.elapsedRealtime() - pausedAt
        if (visible || !MediaPlaybackService.running || !MediaControls.endedNaturally(playing, pausedAgo)) {
            release()
            return
        }
        Log.i(TAG, "handoff: waiting for next media")
        handoff = true
        playing = false
        gecko = null
        main.removeCallbacks(pausedTimeout)
        main.postDelayed(handoffTimeout, HANDOFF_MS)
        wakeLock.acquire(HANDOFF_MS)
        handoffSession = owner?.also { it.setActive(true) }
        platform.setPlaybackState(
            PlaybackState.Builder().setActions(PlaybackState.ACTION_PAUSE or PlaybackState.ACTION_STOP)
                .addCustomAction(customAction(MediaPlaybackService.ACTION_STOP, R.string.media_stop, R.drawable.ic_media_stop))
                .setState(PlaybackState.STATE_BUFFERING, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 0f).build(),
        )
    }

    /** The user or another app ended the wait: the page's next track must not sound while hidden. */
    private fun decline() {
        Log.i(TAG, "handoff: declined")
        declined = owner
        declinedUntil = SystemClock.elapsedRealtime() + HANDOFF_MS
        release()
    }

    private fun isDeclined(session: GeckoSession) =
        session === declined && !visible && SystemClock.elapsedRealtime() < declinedUntil

    private fun endHandoff() {
        handoff = false
        main.removeCallbacks(handoffTimeout)
        if (wakeLock.isHeld) wakeLock.release()
        // GeckoView reactivates the session it shows when its surface returns.
        handoffSession?.takeIf { it.isOpen }?.setActive(false)
        handoffSession = null
    }

    private fun control(session: GeckoSession, mediaSession: MediaSession) {
        if (handoff) {
            Log.i(TAG, "handoff: next media")
            endHandoff()
        }
        declined = null
        if (session !== owner) {
            owner = session
            title = if (session.settings.usePrivateMode) context.getString(R.string.private_media) else ""
            artist = ""
        }
        gecko = mediaSession
    }

    private fun release() {
        endHandoff()
        playing = false
        pauseSent = false
        owner = null
        gecko = null
        main.removeCallbacks(pausedTimeout)
        abandonFocus()
        platform.setPlaybackState(
            PlaybackState.Builder().setActions(0L)
                .setState(PlaybackState.STATE_STOPPED, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 0f).build(),
        )
        platform.setMetadata(null)
        platform.isActive = false
        hideNotification()
    }

    private fun requestFocus() {
        if (hasFocus) return
        hasFocus = audio.requestAudioFocus(focusRequest) == AudioManager.AUDIOFOCUS_REQUEST_GRANTED
        if (!hasFocus) Log.w(TAG, "audio focus not granted")
    }

    private fun abandonFocus() {
        if (hasFocus) audio.abandonAudioFocusRequest(focusRequest)
        hasFocus = false
    }

    private fun onFocusChange(change: Int) {
        if (handoff) {
            if (change == AudioManager.AUDIOFOCUS_LOSS || change == AudioManager.AUDIOFOCUS_LOSS_TRANSIENT) {
                hasFocus = false
                decline()
            }
            return
        }
        val session = gecko ?: return
        when (change) {
            AudioManager.AUDIOFOCUS_GAIN -> {
                hasFocus = true
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_GAIN)
            }
            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT -> {
                pauseSent = true
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_TRANSIENT_LOSS)
            }
            AudioManager.AUDIOFOCUS_LOSS -> {
                hasFocus = false
                pauseSent = true
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_PERMANENT_LOSS)
            }
            // AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK: Android ducks the volume itself.
        }
    }

    private fun update() {
        if (gecko == null) return
        platform.isActive = true
        val plan = controls()
        val meta = MediaMetadata.Builder()
            .putString(MediaMetadata.METADATA_KEY_TITLE, title.ifEmpty { context.getString(R.string.media_untitled) })
            .putString(MediaMetadata.METADATA_KEY_ARTIST, artist)
        val now = positionNow()
        if (plan.seekBar && now != null) meta.putLong(MediaMetadata.METADATA_KEY_DURATION, (now.duration * 1000).toLong())
        platform.setMetadata(meta.build())
        platform.setPlaybackState(playbackState(plan, now))
        if (plan != reservedFor) {
            // Android 13+ cards fill an empty ⏮/⏭ slot with the first custom action; keep Stop out of them.
            platform.setExtras(Bundle().apply {
                putBoolean(RESERVE_PREVIOUS, plan.previous == MediaControls.Slot.NONE)
                putBoolean(RESERVE_NEXT, plan.next == MediaControls.Slot.NONE)
            })
            reservedFor = plan
        }
        setNoisyReceiver(playing)
        main.removeCallbacks(pausedTimeout)
        if (!playing) main.postDelayed(pausedTimeout, PAUSED_LIMIT_MS)
        // Paused media past the limit stays without a service until the user plays again.
        // Position reports change no notification content, so they don't repost it.
        val key = listOf(playing, title, artist, plan)
        if ((playing || MediaPlaybackService.running) && (key != postedKey || !MediaPlaybackService.running)) {
            postedKey = key
            MediaPlaybackService.show(context, notification())
        }
    }

    private fun playbackState(plan: MediaControls.Plan, now: Reported?): PlaybackState {
        var actions = PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or
            PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_STOP
        if (plan.previous == MediaControls.Slot.TRACK) actions = actions or PlaybackState.ACTION_SKIP_TO_PREVIOUS
        if (plan.next == MediaControls.Slot.TRACK) actions = actions or PlaybackState.ACTION_SKIP_TO_NEXT
        if (plan.seekBar) actions = actions or PlaybackState.ACTION_SEEK_TO
        val builder = PlaybackState.Builder().setActions(actions)
        if (plan.previous == MediaControls.Slot.SEEK) {
            builder.addCustomAction(customAction(MediaPlaybackService.ACTION_REWIND, R.string.media_skip_back, R.drawable.ic_media_skip_back))
        }
        if (plan.next == MediaControls.Slot.SEEK) {
            builder.addCustomAction(customAction(MediaPlaybackService.ACTION_FORWARD, R.string.media_skip_forward, R.drawable.ic_media_skip_forward))
        }
        builder.addCustomAction(customAction(MediaPlaybackService.ACTION_STOP, R.string.media_stop, R.drawable.ic_media_stop))
        val state = if (playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED
        if (plan.seekBar && now != null) {
            builder.setState(state, (now.position * 1000).toLong(), if (playing) now.rate.toFloat() else 0f, now.at)
        } else {
            builder.setState(state, PlaybackState.PLAYBACK_POSITION_UNKNOWN, if (playing) 1f else 0f)
        }
        return builder.build()
    }

    private fun customAction(action: String, label: Int, icon: Int) =
        PlaybackState.CustomAction.Builder(action, context.getString(label), icon).build()

    /** The session's last reported features; until a change is reported, the engine's defaults (BUG-026). */
    private fun featuresOf(session: GeckoSession?): Long =
        session?.let { pageFeatures[it] ?: MediaControls.ENGINE_DEFAULT_FEATURES } ?: MediaSession.Feature.NONE

    private fun controls() = MediaControls.plan(featuresOf(owner), owner?.let { positions[it] } != null)

    /** The controlled page's position now, advanced from its last report while playing; null when unknown. */
    private fun positionNow(): Reported? {
        val reported = owner?.let { positions[it] } ?: return null
        val at = SystemClock.elapsedRealtime()
        return reported.copy(
            position = MediaControls.extrapolate(reported.position, reported.rate, at - reported.at, playing, reported.duration),
            at = at,
        )
    }

    /** ±10 s within the page's reported position, else the page's own seek step. Controlled session only. */
    private fun skip(forward: Boolean) {
        val session = owner ?: return
        val media = gecko ?: return
        val features = featuresOf(session)
        val now = positionNow()
        when {
            features has MediaSession.Feature.SEEK_TO && now != null ->
                seekTo(MediaControls.skipTarget(now.position, forward, now.duration))
            forward && features has MediaSession.Feature.SEEK_FORWARD -> media.seekForward()
            !forward && features has MediaSession.Feature.SEEK_BACKWARD -> media.seekBackward()
        }
    }

    private fun seekTo(seconds: Double) {
        val session = owner ?: return
        val media = gecko ?: return
        val now = positionNow() ?: return
        if (!(featuresOf(session) has MediaSession.Feature.SEEK_TO)) return
        val target = seconds.coerceIn(0.0, now.duration)
        media.seekTo(target, false)
        seeksSent[session] = SentSeek(target, SystemClock.elapsedRealtime())
        positions[session] = now.copy(position = target)
        update()
    }

    private fun hideNotification() {
        postedKey = null
        setNoisyReceiver(false)
        MediaPlaybackService.hide(context)
    }

    private fun setNoisyReceiver(on: Boolean) {
        if (on == noisyRegistered) return
        if (on) {
            ContextCompat.registerReceiver(
                context, noisy, IntentFilter(AudioManager.ACTION_AUDIO_BECOMING_NOISY), ContextCompat.RECEIVER_NOT_EXPORTED,
            )
        } else {
            context.unregisterReceiver(noisy)
        }
        noisyRegistered = on
    }

    private fun notification(): Notification {
        if (notifications.getNotificationChannel(CHANNEL) == null) {
            notifications.createNotificationChannel(
                NotificationChannel(CHANNEL, context.getString(R.string.media_channel), NotificationManager.IMPORTANCE_LOW)
                    .apply { setShowBadge(false) },
            )
        }
        val open = PendingIntent.getActivity(
            context, 0,
            Intent(context, MainActivity::class.java).addFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP),
            PendingIntent.FLAG_IMMUTABLE,
        )
        val toggle = if (playing) {
            action(android.R.drawable.ic_media_pause, R.string.media_pause, MediaPlaybackService.ACTION_PAUSE)
        } else {
            action(android.R.drawable.ic_media_play, R.string.media_play, MediaPlaybackService.ACTION_PLAY)
        }
        val stop = action(android.R.drawable.ic_menu_close_clear_cancel, R.string.media_stop, MediaPlaybackService.ACTION_STOP)
        // Android 12 and lower draw these actions; 13+ cards are built from the session's PlaybackState.
        val plan = controls()
        val actions = mutableListOf<Notification.Action>()
        val compact = mutableListOf<Int>()
        slotAction(plan.previous, forward = false)?.let { compact += actions.size; actions += it }
        compact += actions.size
        actions += toggle
        slotAction(plan.next, forward = true)?.let { compact += actions.size; actions += it }
        actions += stop
        return Notification.Builder(context, CHANNEL)
            .setSmallIcon(R.drawable.ic_stat_void_horizon)
            .setContentTitle(title.ifEmpty { context.getString(R.string.media_untitled) })
            .setContentText(artist.ifEmpty { context.getString(R.string.app_name) })
            .setContentIntent(open)
            .setDeleteIntent(MediaPlaybackService.intent(context, MediaPlaybackService.ACTION_STOP))
            .setOngoing(playing)
            .setShowWhen(false)
            .apply { actions.forEach { addAction(it) } }
            .setStyle(
                Notification.MediaStyle().setMediaSession(platform.sessionToken)
                    .setShowActionsInCompactView(*compact.toIntArray()),
            )
            .build()
    }

    private fun slotAction(slot: MediaControls.Slot, forward: Boolean): Notification.Action? = when (slot) {
        MediaControls.Slot.TRACK -> if (forward) {
            action(android.R.drawable.ic_media_next, R.string.media_next, MediaPlaybackService.ACTION_NEXT)
        } else {
            action(android.R.drawable.ic_media_previous, R.string.media_previous, MediaPlaybackService.ACTION_PREVIOUS)
        }
        MediaControls.Slot.SEEK -> if (forward) {
            action(R.drawable.ic_media_skip_forward, R.string.media_skip_forward, MediaPlaybackService.ACTION_FORWARD)
        } else {
            action(R.drawable.ic_media_skip_back, R.string.media_skip_back, MediaPlaybackService.ACTION_REWIND)
        }
        MediaControls.Slot.NONE -> null
    }

    private fun action(icon: Int, label: Int, action: String) =
        Notification.Action.Builder(
            Icon.createWithResource(context, icon),
            context.getString(label),
            MediaPlaybackService.intent(context, action),
        ).build()

    /** A page's reported position (seconds) at [at] (elapsedRealtime ms). */
    private data class Reported(val position: Double, val duration: Double, val rate: Double, val at: Long)

    private infix fun Long.has(feature: Long) = this and feature != 0L

    /** The platform session token, for tests that drive the controls like the system UI does. */
    internal val sessionToken get() = platform.sessionToken

    companion object {
        private const val TAG = "VHMedia"
        // androidx.media MediaConstants SESSION_EXTRAS_KEY_SLOT_RESERVATION_SKIP_TO_PREV / _NEXT.
        private const val RESERVE_PREVIOUS = "android.media.playback.ALWAYS_RESERVE_SPACE_FOR.ACTION_SKIP_TO_PREVIOUS"
        private const val RESERVE_NEXT = "android.media.playback.ALWAYS_RESERVE_SPACE_FOR.ACTION_SKIP_TO_NEXT"
        const val CHANNEL = "media"
        const val PAUSED_LIMIT_MS = 10 * 60 * 1000L
        const val HANDOFF_MS = 45_000L

        /** Page-provided text: plain, single line, bounded. */
        internal fun plain(text: String?): String =
            text.orEmpty().replace(Regex("\\s+"), " ").trim().take(120)
    }
}
