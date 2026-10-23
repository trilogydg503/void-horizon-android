"""Exercise repeated media-controller seek reversals on the phone."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/YouTubeMediaControlsTest.kt', [('''        assertTrue(app.media().playing)
        assertFalse(app.tab().started) // selected blank tab never receives the seek
''', '''        assertTrue(app.media().playing)
        assertFalse(app.tab().started) // selected blank tab never receives the seek
        // BUG-029: repeat reversals immediately after each engine seek acknowledgement.
        repeat(6) {
            val base = seeked(tab) { controller.transportControls.seekTo(20_000) }
            val next = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_FORWARD, null) }
            val previous = seeked(tab) { controller.transportControls.sendCustomAction(MediaPlaybackService.ACTION_REWIND, null) }
            assertTrue("rapid forward $base -> $next", next in base + 9..base + 12)
            assertTrue("rapid reverse $next -> $previous", previous in next - 11..next - 8)
        }
''')])])
