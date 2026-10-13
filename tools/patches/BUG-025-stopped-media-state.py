"""BUG-025: Stop/tab release must publish stopped state and remove page metadata."""
from patch_support import apply

apply([
    ("app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt", [
        ("        abandonFocus()\n        platform.isActive = false\n        hideNotification()\n",
         "        abandonFocus()\n        platform.setPlaybackState(\n            PlaybackState.Builder().setActions(0L)\n                .setState(PlaybackState.STATE_STOPPED, PlaybackState.PLAYBACK_POSITION_UNKNOWN, 0f).build(),\n        )\n        platform.setMetadata(null)\n        platform.isActive = false\n        hideNotification()\n"),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/MediaControlsTest.kt", [
        ("        // A stale controller after Stop restarts nothing.\n",
         "        // BUG-025: an inactive controller must not retain PLAYING or page metadata.\n        controller.waitFor { it.state == PlaybackState.STATE_STOPPED && it.actions == 0L }\n        assertTrue(controller.playbackState!!.customActions.isEmpty())\n        assertEquals(null, controller.metadata)\n\n        // A stale controller after Stop restarts nothing.\n"),
    ]),
])
