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
import android.os.Handler
import android.os.Looper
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
 */
class MediaPlayback(private val context: Context) {

    private val main = Handler(Looper.getMainLooper())
    private val audio = context.getSystemService(AudioManager::class.java)
    private val notifications = context.getSystemService(NotificationManager::class.java)

    private var owner: GeckoSession? = null
    private var gecko: MediaSession? = null
    private var title = ""
    private var artist = ""
    private var hasFocus = false
    private var noisyRegistered = false

    /** True while the controlled page media is playing. */
    var playing = false
        private set

    /** True while page media is active and controlled (playing or paused). */
    val active: Boolean get() = gecko != null

    private val platform = PlatformSession(context, "VoidHorizonMedia").apply {
        setCallback(object : PlatformSession.Callback() {
            override fun onPlay() { gecko?.play() }
            override fun onPause() { gecko?.pause() }
            override fun onStop() { stop() }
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
            if (intent.action == AudioManager.ACTION_AUDIO_BECOMING_NOISY) gecko?.pause()
        }
    }

    private val pausedTimeout = Runnable { if (!playing) hideNotification() }

    // BUG-017: the fullscreen media element's shape, so the UI can turn landscape video sideways.
    private var fullscreenSession: GeckoSession? by mutableStateOf(null)
    private var fullscreenIsLandscape: Boolean? by mutableStateOf(null)

    /** True when [session] shows a wider-than-tall media element in fullscreen; null = no preference. */
    fun fullscreenLandscape(session: GeckoSession): Boolean? =
        if (session === fullscreenSession) fullscreenIsLandscape else null

    val delegate = object : MediaSession.Delegate {
        override fun onActivated(session: GeckoSession, mediaSession: MediaSession) {
            control(session, mediaSession)
            update()
        }

        override fun onDeactivated(session: GeckoSession, mediaSession: MediaSession) {
            if (session === owner) release()
        }

        override fun onMetadata(session: GeckoSession, mediaSession: MediaSession, meta: MediaSession.Metadata) {
            if (session !== owner) return
            title = plain(meta.title)
            artist = plain(meta.artist)
            update()
        }

        override fun onPlay(session: GeckoSession, mediaSession: MediaSession) {
            control(session, mediaSession)
            playing = true
            requestFocus()
            update()
        }

        override fun onPause(session: GeckoSession, mediaSession: MediaSession) {
            if (session !== owner) return
            playing = false
            update()
        }

        override fun onStop(session: GeckoSession, mediaSession: MediaSession) {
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
    }

    /** The user pressed Stop (notification, media controls) or removed the app task. */
    fun stop() {
        gecko?.stop()
        release()
    }

    /** A tab's session crashed, was killed or is being replaced: drop it without restarting anything. */
    fun release(session: GeckoSession) {
        if (session === fullscreenSession) {
            fullscreenSession = null
            fullscreenIsLandscape = null
        }
        if (session === owner) release()
    }

    internal fun onNotificationAction(action: String?) {
        when (action) {
            MediaPlaybackService.ACTION_PLAY -> gecko?.play()
            MediaPlaybackService.ACTION_PAUSE -> gecko?.pause()
            MediaPlaybackService.ACTION_STOP -> stop()
        }
    }

    private fun control(session: GeckoSession, mediaSession: MediaSession) {
        if (session !== owner) {
            owner = session
            title = ""
            artist = ""
        }
        gecko = mediaSession
    }

    private fun release() {
        playing = false
        owner = null
        gecko = null
        main.removeCallbacks(pausedTimeout)
        abandonFocus()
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
        val session = gecko ?: return
        when (change) {
            AudioManager.AUDIOFOCUS_GAIN -> {
                hasFocus = true
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_GAIN)
            }
            AudioManager.AUDIOFOCUS_LOSS_TRANSIENT ->
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_TRANSIENT_LOSS)
            AudioManager.AUDIOFOCUS_LOSS -> {
                hasFocus = false
                session.notifySystemAudioFocusChange(MediaSession.SYSTEM_AUDIO_FOCUS_PERMANENT_LOSS)
            }
            // AUDIOFOCUS_LOSS_TRANSIENT_CAN_DUCK: Android ducks the volume itself.
        }
    }

    private fun update() {
        if (gecko == null) return
        platform.isActive = true
        platform.setMetadata(
            MediaMetadata.Builder()
                .putString(MediaMetadata.METADATA_KEY_TITLE, title.ifEmpty { context.getString(R.string.media_untitled) })
                .putString(MediaMetadata.METADATA_KEY_ARTIST, artist)
                .build(),
        )
        platform.setPlaybackState(
            PlaybackState.Builder()
                .setActions(
                    PlaybackState.ACTION_PLAY or PlaybackState.ACTION_PAUSE or
                        PlaybackState.ACTION_PLAY_PAUSE or PlaybackState.ACTION_STOP,
                )
                .setState(
                    if (playing) PlaybackState.STATE_PLAYING else PlaybackState.STATE_PAUSED,
                    PlaybackState.PLAYBACK_POSITION_UNKNOWN,
                    if (playing) 1f else 0f,
                )
                .build(),
        )
        setNoisyReceiver(playing)
        main.removeCallbacks(pausedTimeout)
        if (!playing) main.postDelayed(pausedTimeout, PAUSED_LIMIT_MS)
        // Paused media past the limit stays without a service until the user plays again.
        if (playing || MediaPlaybackService.running) MediaPlaybackService.show(context, notification())
    }

    private fun hideNotification() {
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
        return Notification.Builder(context, CHANNEL)
            .setSmallIcon(android.R.drawable.ic_media_play)
            .setContentTitle(title.ifEmpty { context.getString(R.string.media_untitled) })
            .setContentText(artist.ifEmpty { context.getString(R.string.app_name) })
            .setContentIntent(open)
            .setDeleteIntent(MediaPlaybackService.intent(context, MediaPlaybackService.ACTION_STOP))
            .setOngoing(playing)
            .setShowWhen(false)
            .addAction(toggle)
            .addAction(stop)
            .setStyle(Notification.MediaStyle().setMediaSession(platform.sessionToken).setShowActionsInCompactView(0, 1))
            .build()
    }

    private fun action(icon: Int, label: Int, action: String) =
        Notification.Action.Builder(
            Icon.createWithResource(context, icon),
            context.getString(label),
            MediaPlaybackService.intent(context, action),
        ).build()

    companion object {
        private const val TAG = "VHMedia"
        const val CHANNEL = "media"
        const val PAUSED_LIMIT_MS = 10 * 60 * 1000L

        /** Page-provided text: plain, single line, bounded. */
        internal fun plain(text: String?): String =
            text.orEmpty().replace(Regex("\\s+"), " ").trim().take(120)
    }
}
