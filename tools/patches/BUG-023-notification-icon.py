"""Media notification uses the VOID HORIZON glyph, not Android's play triangle (BUG-023).

The drawable comes from tools/make_notification_icon.py (derived from the
existing monochrome launcher layer; launcher icons unchanged).
"""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt", [
        ("            .setSmallIcon(android.R.drawable.ic_media_play)\n",
         "            .setSmallIcon(R.drawable.ic_stat_void_horizon)\n"),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/MediaPlaybackTest.kt", [
        ("    private fun mediaNotificationShown() =\n"
         "        context.getSystemService(NotificationManager::class.java).activeNotifications\n"
         "            .any { it.id == MediaPlaybackService.NOTIFICATION_ID }\n",
         "    private fun mediaNotification() =\n"
         "        context.getSystemService(NotificationManager::class.java).activeNotifications\n"
         "            .firstOrNull { it.id == MediaPlaybackService.NOTIFICATION_ID }\n"
         "\n"
         "    private fun mediaNotificationShown() = mediaNotification() != null\n"),
        ("            compose.waitUntil(timeoutMillis = 5_000) { mediaNotificationShown() }\n"
         "        } finally {\n",
         "            compose.waitUntil(timeoutMillis = 5_000) { mediaNotificationShown() }\n"
         "            // BUG-023: the media card's app-icon slot shows the VOID HORIZON glyph.\n"
         "            val icon = mediaNotification()!!.notification.smallIcon\n"
         "            assertEquals(context.packageName, icon.resPackage)\n"
         "            assertEquals(R.drawable.ic_stat_void_horizon, icon.resId)\n"
         "        } finally {\n"),
        ("import org.junit.Assert.assertFalse\n",
         "import org.junit.Assert.assertEquals\nimport org.junit.Assert.assertFalse\n"),
    ]),
])
