// VOID HORIZON — YouTube lock-screen controls (owner request 2026-10-13). Not part of Horizon
// Shield's filtering, and not affected by "Off for this site". Static, reviewed file; runs in
// the page world, top frame only, on YouTube hosts only (manifest content_scripts, world MAIN).
//
// YouTube's mobile site tells the browser only play/pause, so the lock screen could neither
// skip nor seek. This declares Media Session seek handlers for YouTube's own <video> and
// reports its position; the lock screen then offers 10 s skip back/forward and a seek bar.
// Nothing here starts playback, navigates or touches the network: the handlers only move the
// current video's position. YouTube's own handlers (e.g. next/previous in a playlist) are kept.
(() => {
  if (window.top !== window || !("mediaSession" in navigator)) return;
  const session = navigator.mediaSession;
  const STEP_SECONDS = 10;
  let installed = false;
  let reportedVideo = null;

  /** The video the user is watching: a playing one first, else any with a source. */
  const current = () => {
    const videos = Array.from(document.querySelectorAll("video"));
    return videos.find((v) => v.currentSrc && !v.paused) || videos.find((v) => v.currentSrc) || null;
  };

  const seek = (time) => {
    const video = current();
    if (!video || !Number.isFinite(video.duration) || video.duration <= 0 || !Number.isFinite(time)) return;
    video.currentTime = Math.min(Math.max(time, 0), video.duration);
  };

  const offset = (details) => Number.isFinite(details?.seekOffset) && details.seekOffset > 0
    ? details.seekOffset : STEP_SECONDS;

  const handlers = {
    seekbackward: (details) => {
      const video = current();
      if (video) seek(video.currentTime - offset(details));
    },
    seekforward: (details) => {
      const video = current();
      if (video) seek(video.currentTime + offset(details));
    },
    seekto: (details) => {
      if (details && typeof details.seekTime === "number") seek(details.seekTime);
    },
  };

  const install = (enabled) => {
    if (!enabled && !installed) return;
    for (const [action, handler] of Object.entries(handlers)) {
      try {
        session.setActionHandler(action, enabled ? handler : null);
      } catch (e) {
        // An engine without this action keeps YouTube's own controls only.
      }
    }
    installed = enabled;
  };

  // Media events do not bubble, but a capturing listener on the document sees them all,
  // including a video element YouTube creates later. No timeupdate: the browser advances
  // the position itself from the reported rate.
  const report = (event) => {
    if (!(event.target instanceof HTMLVideoElement)) return;
    const video = current();
    if (event.target !== video && event.target !== reportedVideo) return;
    const finite = video && Number.isFinite(video.duration) && video.duration > 0 &&
      Number.isFinite(video.currentTime) && Number.isFinite(video.playbackRate) && video.playbackRate > 0;
    install(Boolean(finite));
    if (!finite) {
      if (reportedVideo) {
        try { session.setPositionState(); } catch { /* Position remains unknown. */ }
      }
      reportedVideo = null;
      return; // live/unloaded: no synthetic seek actions or stale seek bar
    }
    reportedVideo = video;
    try {
      session.setPositionState({
        duration: video.duration,
        playbackRate: video.playbackRate || 1,
        position: Math.min(Math.max(video.currentTime, 0), video.duration),
      });
    } catch (e) {
      // Invalid state for this engine: leave the position unknown.
    }
  };
  for (const type of ["loadedmetadata", "durationchange", "play", "playing", "pause", "seeked", "ratechange", "emptied"]) {
    document.addEventListener(type, report, true);
  }
})();
