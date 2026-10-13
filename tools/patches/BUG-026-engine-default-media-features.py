"""BUG-026: a media session's features start at Gecko's defaults, not at NONE.

Gecko's MediaController starts every tab with its default supported keys (focus,
play, pause, playpause, stop, seekto, seekforward, seekbackward, mute, unmute,
setvolume; dom/media/mediacontrol/MediaController.cpp sDefaultSupportedKeys) and
fires "supportedkeyschange" only when the set changes. GeckoView forwards only those
changes to Delegate.onFeatures. A page whose handlers are all defaults (YouTube's
play/pause, the YouTube seek fallback, plain <audio>/<video>) is therefore never
reported, and the app treated it as Feature.NONE: no skip and no seek bar on the
lock screen. Phone probe 2026-10-13: no onFeatures at all for the YouTube fixture,
features=0x3bf (defaults + previous/next) for the track fixture.
"""
from patch_support import apply

CONTROLS = "app/src/main/java/com/voidhorizon/browser/media/MediaControls.kt"
PLAYBACK = "app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt"
UNIT = "app/src/test/java/com/voidhorizon/browser/media/MediaControlsTest.kt"

apply([
    (CONTROLS, [
        ("    const val SEEK_STEP_SECONDS = 10.0\n",
         "    const val SEEK_STEP_SECONDS = 10.0\n"
         "\n"
         "    /**\n"
         "     * What the engine supports for a session before any change is reported (BUG-026).\n"
         "     * Gecko's MediaController starts with these keys (sDefaultSupportedKeys in\n"
         "     * dom/media/mediacontrol/MediaController.cpp) and only reports changes, so a page\n"
         "     * whose handlers are all defaults never calls Delegate.onFeatures.\n"
         "     */\n"
         "    const val ENGINE_DEFAULT_FEATURES = Feature.FOCUS or Feature.PLAY or Feature.PAUSE or Feature.STOP or\n"
         "        Feature.SEEK_TO or Feature.SEEK_FORWARD or Feature.SEEK_BACKWARD\n"),
    ]),
    (PLAYBACK, [
        ("    private fun featuresOf(session: GeckoSession?): Long =\n"
         "        session?.let { pageFeatures[it] } ?: MediaSession.Feature.NONE\n",
         "    /** The session's last reported features; until a change is reported, the engine's defaults (BUG-026). */\n"
         "    private fun featuresOf(session: GeckoSession?): Long =\n"
         "        session?.let { pageFeatures[it] ?: MediaControls.ENGINE_DEFAULT_FEATURES } ?: MediaSession.Feature.NONE\n"),
    ]),
    (UNIT, [
        ("    @Test\n"
         "    fun positionsAreFiniteAndAdvanceOnlyWhilePlaying() {\n",
         "    @Test\n"
         "    fun bug026UnreportedSessionsHaveTheEngineDefaults() {\n"
         "        // 0x23f: the set GeckoView reports when a page's extra handlers go away (phone, 2026-10-13).\n"
         "        assertEquals(0x23fL, MediaControls.ENGINE_DEFAULT_FEATURES)\n"
         "        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = true),\n"
         "            MediaControls.plan(MediaControls.ENGINE_DEFAULT_FEATURES, true))\n"
         "        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = false),\n"
         "            MediaControls.plan(MediaControls.ENGINE_DEFAULT_FEATURES, false))\n"
         "    }\n"
         "\n"
         "    @Test\n"
         "    fun positionsAreFiniteAndAdvanceOnlyWhilePlaying() {\n"),
    ]),
])
