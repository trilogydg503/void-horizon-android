"""Refresh YouTube's own inactivity guard at a naturally ended background video."""
from patch_support import apply

apply([
    ("app/src/main/assets/shield/youtube-background.js", [
        ("(() => {\n  try {\n",
         "(() => {\n"
         "  // Capture the engine's real visibility before applying the page-facing override.\n"
         "  const realHidden = Object.getOwnPropertyDescriptor(Document.prototype, \"hidden\")?.get;\n"
         "  try {\n"),
        ('  window.addEventListener("visibilitychange", (event) => event.stopImmediatePropagation(), true);\n',
         '  window.addEventListener("visibilitychange", (event) => event.stopImmediatePropagation(), true);\n'
         '\n'
         '  // BUG-105: mobile YouTube separately pauses autonav after 30 minutes without input.\n'
         '  // A naturally completed background video is a handoff within user-started playback.\n'
         '  // Refresh only that idle guard through the site\'s existing event. Its autoplay switch,\n'
         '  // Cancel, scroll/dialog guards and navigation still belong to the site. No play/click,\n'
         '  // polling, network request or native bridge is added.\n'
         '  const played = new WeakSet();\n'
         '  document.addEventListener("playing", (event) => {\n'
         '    if (event.isTrusted && event.target instanceof HTMLVideoElement) played.add(event.target);\n'
         '  }, true);\n'
         '  for (const type of ["pause", "emptied", "abort"]) {\n'
         '    document.addEventListener(type, (event) => {\n'
         '      if (event.target instanceof HTMLVideoElement && !event.target.ended) played.delete(event.target);\n'
         '    }, true);\n'
         '  }\n'
         '  document.addEventListener("ended", (event) => {\n'
         '    const video = event.target;\n'
         '    if (!event.isTrusted || !(video instanceof HTMLVideoElement) || !played.has(video)) return;\n'
         '    played.delete(video);\n'
         '    if (!video.ended || !Number.isFinite(video.duration) || video.duration <= 0 ||\n'
         '        video.currentTime < video.duration - 0.5 || !realHidden?.call(document)) return;\n'
         '    window.dispatchEvent(new Event("user-activity"));\n'
         '  }, true);\n'),
    ]),
    ("tools/shield/package.json", [(
        'node --test policy.test.mjs youtube-media-controls.test.mjs',
        'node --test policy.test.mjs youtube-background.test.mjs youtube-media-controls.test.mjs',
    )]),
])
