package com.voidhorizon.browser.media

import com.voidhorizon.browser.media.MediaControls.Slot
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mozilla.geckoview.MediaSession.Feature

class MediaControlsTest {

    private val basic = Feature.PLAY or Feature.PAUSE or Feature.STOP

    @Test
    fun pageTracksComeFirst() {
        val plan = MediaControls.plan(basic or Feature.PREVIOUS_TRACK or Feature.NEXT_TRACK or Feature.SEEK_TO, true)
        assertEquals(MediaControls.Plan(Slot.TRACK, Slot.TRACK, seekBar = true), plan)
    }

    @Test
    fun withoutTracksTheSlotsSkipWhenThePageCanSeek() {
        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = true), MediaControls.plan(basic or Feature.SEEK_TO, true))
        // Only one direction of track control: the other slot still skips.
        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.TRACK, seekBar = true),
            MediaControls.plan(basic or Feature.NEXT_TRACK or Feature.SEEK_TO, true))
        // The page's own seek step without a known position.
        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = false),
            MediaControls.plan(basic or Feature.SEEK_BACKWARD or Feature.SEEK_FORWARD, false))
    }

    @Test
    fun nothingToSkipLeavesTheSlotsEmpty() {
        assertEquals(MediaControls.Plan(Slot.NONE, Slot.NONE, seekBar = false), MediaControls.plan(basic, false))
        // Seeking to a position needs a known position (live streams have none).
        assertEquals(MediaControls.Plan(Slot.NONE, Slot.NONE, seekBar = false), MediaControls.plan(basic or Feature.SEEK_TO, false))
    }

    @Test
    fun bug026UnreportedSessionsHaveTheEngineDefaults() {
        // 0x23f: the set GeckoView reports when a page's extra handlers go away (phone, 2026-10-13).
        assertEquals(0x23fL, MediaControls.ENGINE_DEFAULT_FEATURES)
        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = true),
            MediaControls.plan(MediaControls.ENGINE_DEFAULT_FEATURES, true))
        assertEquals(MediaControls.Plan(Slot.SEEK, Slot.SEEK, seekBar = false),
            MediaControls.plan(MediaControls.ENGINE_DEFAULT_FEATURES, false))
    }

    @Test
    fun bug029AReportFromBeforeTheAppsSeekIsStale() {
        assertTrue(MediaControls.staleAfterSeek(20.2, 30.0, 1.0, 90)) // the phone case
        assertTrue(MediaControls.staleAfterSeek(45.0, 30.0, 1.0, 200))
        assertFalse(MediaControls.staleAfterSeek(30.05, 30.0, 1.0, 90)) // the seek's own report
        assertFalse(MediaControls.staleAfterSeek(31.2, 30.0, 1.0, 1_000)) // played on since
        assertFalse(MediaControls.staleAfterSeek(20.0, 30.0, 1.0, 1_500)) // later: the page moved itself
    }

    @Test
    fun positionsAreFiniteAndAdvanceOnlyWhilePlaying() {
        assertTrue(MediaControls.known(60.0, 0.0))
        assertFalse(MediaControls.known(Double.POSITIVE_INFINITY, 3.0))
        assertFalse(MediaControls.known(0.0, 0.0))
        assertFalse(MediaControls.known(60.0, Double.NaN))
        assertEquals(12.0, MediaControls.extrapolate(10.0, 1.0, 2_000, playing = true, duration = 60.0), 1e-9)
        assertEquals(14.0, MediaControls.extrapolate(10.0, 2.0, 2_000, playing = true, duration = 60.0), 1e-9)
        assertEquals(10.0, MediaControls.extrapolate(10.0, 1.0, 2_000, playing = false, duration = 60.0), 1e-9)
        assertEquals(60.0, MediaControls.extrapolate(59.0, 1.0, 9_000, playing = true, duration = 60.0), 1e-9)
    }

    @Test
    fun bug105OnlySelfEndedMediaGetsAHandoff() {
        assertTrue(MediaControls.endedNaturally(playing = true, pausedAgoMs = 600_000))
        assertTrue(MediaControls.endedNaturally(playing = false, pausedAgoMs = 200))
        assertFalse(MediaControls.endedNaturally(playing = false, pausedAgoMs = 60_000))
    }

    @Test
    fun bug125APauseAtTheEndIsAnEnding() {
        assertTrue(MediaControls.pausedAtEnd(59.831, 60.0, 0)) // the phone case
        assertTrue(MediaControls.pausedAtEnd(60.0, 60.0, 50))
        assertFalse(MediaControls.pausedAtEnd(57.0, 60.0, 0)) // paused mid-track
        assertFalse(MediaControls.pausedAtEnd(60.0, 60.0, 3_001)) // paused earlier, reported now
        assertFalse(MediaControls.pausedAtEnd(3_600.0, Double.POSITIVE_INFINITY, 0)) // live stream
    }

    @Test
    fun skipsStayInsideTheMedia() {
        assertEquals(30.0, MediaControls.skipTarget(20.0, forward = true, duration = 60.0), 1e-9)
        assertEquals(10.0, MediaControls.skipTarget(20.0, forward = false, duration = 60.0), 1e-9)
        assertEquals(0.0, MediaControls.skipTarget(4.0, forward = false, duration = 60.0), 1e-9)
        assertEquals(60.0, MediaControls.skipTarget(55.0, forward = true, duration = 60.0), 1e-9)
    }
}
