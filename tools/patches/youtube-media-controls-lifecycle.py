"""Validate YouTube seeking and clear controls when a finite video becomes live/empty."""
from patch_support import apply

apply([
    ("app/src/main/assets/shield/youtube-media-controls.js", [
        ("  const STEP_SECONDS = 10;\n", "  const STEP_SECONDS = 10;\n  let installed = false;\n  let reportedVideo = null;\n"),
        ("    if (!video || !Number.isFinite(video.duration) || !Number.isFinite(time)) return;\n",
         "    if (!video || !Number.isFinite(video.duration) || video.duration <= 0 || !Number.isFinite(time)) return;\n"),
        ("  const handlers = {\n", "  const offset = (details) => Number.isFinite(details?.seekOffset) && details.seekOffset > 0\n    ? details.seekOffset : STEP_SECONDS;\n\n  const handlers = {\n"),
        ("seek(video.currentTime - ((details && details.seekOffset) || STEP_SECONDS));", "seek(video.currentTime - offset(details));"),
        ("seek(video.currentTime + ((details && details.seekOffset) || STEP_SECONDS));", "seek(video.currentTime + offset(details));"),
        ("  const install = () => {\n", "  const install = (enabled) => {\n    if (!enabled && !installed) return;\n"),
        ("        session.setActionHandler(action, handler);\n", "        session.setActionHandler(action, enabled ? handler : null);\n"),
        ("    }\n  };\n\n  // Media events", "    }\n    installed = enabled;\n  };\n\n  // Media events"),
        ("    const video = event.target;\n    if (!(video instanceof HTMLVideoElement) || video !== current()) return;\n    install();\n    if (!Number.isFinite(video.duration) || video.duration <= 0) return; // live: no seek bar\n",
         "    if (!(event.target instanceof HTMLVideoElement)) return;\n    const video = current();\n    if (event.target !== video && event.target !== reportedVideo) return;\n    const finite = video && Number.isFinite(video.duration) && video.duration > 0 &&\n      Number.isFinite(video.currentTime) && Number.isFinite(video.playbackRate) && video.playbackRate > 0;\n    install(Boolean(finite));\n    if (!finite) {\n      if (reportedVideo) {\n        try { session.setPositionState(); } catch { /* Position remains unknown. */ }\n      }\n      reportedVideo = null;\n      return; // live/unloaded: no synthetic seek actions or stale seek bar\n    }\n    reportedVideo = video;\n"),
        ('["loadedmetadata", "durationchange", "play", "pause", "seeked", "ratechange"]',
         '["loadedmetadata", "durationchange", "play", "playing", "pause", "seeked", "ratechange", "emptied"]'),
    ]),
])
