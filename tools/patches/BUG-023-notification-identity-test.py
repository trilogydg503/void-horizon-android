"""Verify the posted platform notification uses the app's horizon icon."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/MediaControlsTest.kt', [('''        compose.waitUntil(timeoutMillis = 20_000) { app.media().playing && MediaPlaybackService.running }
        return compose.runOnIdle { MediaController(context, app.media().sessionToken) }''', '''        compose.waitUntil(timeoutMillis = 20_000) { app.media().playing && MediaPlaybackService.running }
        // BUG-023: inspect the notification actually posted by this app, without
        // notification-listener privileges or interacting with other apps.
        compose.waitUntil(10_000) {
            context.getSystemService(android.app.NotificationManager::class.java).activeNotifications.any {
                it.notification.smallIcon?.resId == R.drawable.ic_stat_void_horizon
            }
        }
        return compose.runOnIdle { MediaController(context, app.media().sessionToken) }''')])])
