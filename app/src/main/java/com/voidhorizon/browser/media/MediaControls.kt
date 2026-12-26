package com.voidhorizon.browser.media

import org.mozilla.geckoview.MediaSession.Feature

/**
 * Which media controls the lock screen / media card offers for the controlled page
 * (pure; JVM unit-tested). Owner decision 2026-10-13: ⏮/⏭ are the page's own
 * previous/next track when it has them; otherwise they skip back/forward
 * [SEEK_STEP_SECONDS] when the page can seek; otherwise the slot stays empty.
 */
object MediaControls {
    const val SEEK_STEP_SECONDS = 10.0
    const val END_PAUSE_GAP_MS = 3_000L
    const val END_POSITION_GAP_SECONDS = 1.0

    /**
     * BUG-105: page media that stops while playing, or just after its end's pause report, ended
     * by itself. Media paused earlier that the engine later deactivates did not.
     */
    fun endedNaturally(playing: Boolean, pausedAgoMs: Long) = playing || pausedAgoMs in 0..END_PAUSE_GAP_MS

    /**
     * BUG-125: at a track's end the engine may report only a pause. A page that has just paused within
     * [END_POSITION_GAP_SECONDS] of a known end has finished; live streams have no end.
     */
    fun pausedAtEnd(position: Double, duration: Double, pausedAgoMs: Long) = known(duration, position) &&
        duration - position <= END_POSITION_GAP_SECONDS && pausedAgoMs in 0..END_PAUSE_GAP_MS

    /**
     * What the engine supports for a session before any change is reported (BUG-026).
     * Gecko's MediaController starts with these keys (sDefaultSupportedKeys in
     * dom/media/mediacontrol/MediaController.cpp) and only reports changes, so a page
     * whose handlers are all defaults never calls Delegate.onFeatures.
     */
    const val ENGINE_DEFAULT_FEATURES = Feature.FOCUS or Feature.PLAY or Feature.PAUSE or Feature.STOP or
        Feature.SEEK_TO or Feature.SEEK_FORWARD or Feature.SEEK_BACKWARD

    enum class Slot { TRACK, SEEK, NONE }

    data class Plan(val previous: Slot, val next: Slot, val seekBar: Boolean)

    /** [positionKnown]: the page reported a finite duration and position (see [known]). */
    fun plan(features: Long, positionKnown: Boolean): Plan {
        val seekTo = features has Feature.SEEK_TO && positionKnown
        return Plan(
            previous = when {
                features has Feature.PREVIOUS_TRACK -> Slot.TRACK
                seekTo || features has Feature.SEEK_BACKWARD -> Slot.SEEK
                else -> Slot.NONE
            },
            next = when {
                features has Feature.NEXT_TRACK -> Slot.TRACK
                seekTo || features has Feature.SEEK_FORWARD -> Slot.SEEK
                else -> Slot.NONE
            },
            seekBar = seekTo,
        )
    }

    /** Live streams report an infinite duration; nothing to seek within. */
    fun known(duration: Double, position: Double): Boolean =
        duration.isFinite() && duration > 0 && position.isFinite() && position >= 0

    /** Position [elapsedMs] after the page reported [position], advancing only while playing. */
    fun extrapolate(position: Double, rate: Double, elapsedMs: Long, playing: Boolean, duration: Double): Double {
        val moved = if (playing && rate.isFinite()) rate * elapsedMs.coerceAtLeast(0) / 1000.0 else 0.0
        return (position + moved).coerceIn(0.0, duration)
    }

    /** Target of a ±[SEEK_STEP_SECONDS] skip, kept inside the media. */
    fun skipTarget(now: Double, forward: Boolean, duration: Double): Double =
        (now + if (forward) SEEK_STEP_SECONDS else -SEEK_STEP_SECONDS).coerceIn(0.0, duration)

    /** BUG-029: how long after the app's own seek an earlier position report may still arrive. */
    const val SEEK_SETTLE_MS = 1_500L

    /**
     * BUG-029: a report the page sent before the app's seek reached it can arrive after the
     * seek. Within [SEEK_SETTLE_MS], a report farther from [target] than 1 s plus the time
     * played since ([elapsedMs] at [rate]) is that stale report.
     */
    fun staleAfterSeek(reported: Double, target: Double, rate: Double, elapsedMs: Long): Boolean {
        if (elapsedMs !in 0 until SEEK_SETTLE_MS) return false
        val played = (if (rate.isFinite() && rate > 0) rate else 1.0) * elapsedMs / 1000.0
        return reported < target - 1.0 || reported > target + 1.0 + played
    }

    private infix fun Long.has(feature: Long) = this and feature != 0L
}
