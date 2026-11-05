package com.voidhorizon.browser.media

import android.annotation.SuppressLint
import android.app.Notification
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.content.pm.ServiceInfo
import android.os.Build
import android.os.IBinder
import android.util.Log
import com.voidhorizon.browser.VoidHorizonApp

/**
 * mediaPlayback foreground service (BUG-016). Runs only while page media is
 * active or in a bounded next-track handoff (BUG-105), so Android does not freeze
 * the backgrounded browser mid-song or between tracks. It owns
 * no playback itself: notification actions are forwarded to [MediaPlayback].
 * Not sticky: after process death nothing restarts or autoplays.
 */
class MediaPlaybackService : Service() {

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        running = true
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (val action = intent?.action) {
            ACTION_SHOW -> {
                val notification = pending
                if (notification == null) {
                    stopSelf()
                } else if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                    startForeground(NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PLAYBACK)
                } else {
                    startForeground(NOTIFICATION_ID, notification)
                }
            }
            ACTION_PLAY, ACTION_PAUSE, ACTION_STOP, ACTION_PREVIOUS, ACTION_NEXT, ACTION_REWIND, ACTION_FORWARD -> {
                val media = (application as VoidHorizonApp).mediaOrNull()
                if (media == null) stopSelf() else media.onNotificationAction(action)
            }
            else -> stopSelf()
        }
        return START_NOT_STICKY
    }

    /** The user swiped VOID HORIZON away: stop the page media too, no ghost playback. */
    override fun onTaskRemoved(rootIntent: Intent?) {
        (application as VoidHorizonApp).mediaOrNull()?.stop()
        stopSelf()
    }

    override fun onDestroy() {
        running = false
        super.onDestroy()
    }

    companion object {
        private const val TAG = "VHMedia"
        const val NOTIFICATION_ID = 0x564d // "VM"
        const val ACTION_SHOW = "com.voidhorizon.browser.media.SHOW"
        const val ACTION_PLAY = "com.voidhorizon.browser.media.PLAY"
        const val ACTION_PAUSE = "com.voidhorizon.browser.media.PAUSE"
        const val ACTION_STOP = "com.voidhorizon.browser.media.STOP"
        const val ACTION_PREVIOUS = "com.voidhorizon.browser.media.PREVIOUS"
        const val ACTION_NEXT = "com.voidhorizon.browser.media.NEXT"
        const val ACTION_REWIND = "com.voidhorizon.browser.media.REWIND"
        const val ACTION_FORWARD = "com.voidhorizon.browser.media.FORWARD"

        @Volatile
        var running = false
            private set

        @Volatile
        private var pending: Notification? = null

        /**
         * Posts or updates the media notification, entering the foreground if needed.
         * Media-session notifications (MediaStyle + session token) are exempt from the
         * Android 13+ notification runtime permission, so no prompt is requested.
         */
        @SuppressLint("NotificationPermission")
        fun show(context: Context, notification: Notification) {
            pending = notification
            if (running) {
                context.getSystemService(NotificationManager::class.java).notify(NOTIFICATION_ID, notification)
                return
            }
            try {
                context.startForegroundService(Intent(context, MediaPlaybackService::class.java).setAction(ACTION_SHOW))
            } catch (e: IllegalStateException) {
                // Android refuses foreground starts from the background (e.g. after the paused limit).
                Log.w(TAG, "media service not started: ${e.javaClass.simpleName}")
            }
        }

        fun hide(context: Context) {
            pending = null
            context.stopService(Intent(context, MediaPlaybackService::class.java))
            context.getSystemService(NotificationManager::class.java).cancel(NOTIFICATION_ID)
        }

        fun intent(context: Context, action: String): PendingIntent =
            PendingIntent.getService(
                context, action.hashCode(),
                Intent(context, MediaPlaybackService::class.java).setAction(action),
                PendingIntent.FLAG_IMMUTABLE,
            )
    }
}
