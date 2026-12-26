"""BUG-125 docs: why a track's end can arrive as a pause, and what the app does about it."""
from patch_support import apply

apply([
    ("docs/YOUTUBE-BACKGROUND.md", [
        ('''## Candidate behavior (idle guard)
''', '''## Ends that arrive only as a pause (BUG-125)

At the end of a track Gecko's page process reports paused, silent and stopped, in that order. GeckoView
tells the app "stopped" only if the third message has arrived when it handles the first; otherwise the
app gets a plain pause. Nothing follows for a page that uses the Media Session API, as YouTube does:
Gecko clears the active media session only on an audible change, and "silent" came too early. Read in
Gecko's `MediaStatusManager`, `MediaPlaybackStatus`, `MediaController` and `GeckoViewMediaControl` at
`FIREFOX_162_0_2_RELEASE`; the same code is in 159.0.1.

`MediaPlayback` therefore also starts the wait when a hidden page pauses itself within 1 s of the known
end of its media. A pause the app asked for (media card, unplugged headphones, lost audio focus) never
counts. Live streams and pages that report no position keep the old behavior. Trade-off: a hidden page
that deliberately pauses itself in the last second is treated as finished, so its media card goes away
after at most 45 s.

`YouTubeBackgroundChainTest` covers it with fixture runs `late105` (the engine reports only a pause,
every time) and `mid105` (a page pausing mid-track stays paused), plus a user pause near the end.

## Candidate behavior (idle guard)
'''),
    ]),
    ("docs/ARCHITECTURE.md", [
        ('''the wait only, because Gecko otherwise throttles or suspends the hidden page's timers. No new
''', '''the wait only, because Gecko otherwise throttles or suspends the hidden page's timers. BUG-125 starts
the same wait when Gecko reports a hidden track's end only as a pause. No new
'''),
    ]),
    ("README.md", [
        ('''  media ends by itself on any site, the media card and service stay for up to 45 s so the
''', '''  media ends by itself on any site (also when the engine reports the end only as a pause,
  BUG-125, debug app only so far), the media card and service stay for up to 45 s so the
'''),
    ]),
])
