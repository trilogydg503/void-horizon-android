"""Log BUG-125: Gecko sometimes never reports that ended background media finished."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("**Next free ID:** `BUG-125`", "**Next free ID:** `BUG-126`"),
        ("**Open:** BUG-124 (low). BUG-123", "**Open:** BUG-125 (medium, background audio). BUG-124 (low). BUG-123"),
        ('''### BUG-124 — Date picker cuts off the last week when the phone is sideways
''', '''### BUG-125 — A background track sometimes ends without the engine saying so
- Found 2026-12-25 (Claude Code, phone suite); medium (Audio is King: the next video could stall in the background).
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19-debug, GeckoView 162.0.20261218144139. Daily 0.1.19 has the same
  engine and media code.
- Status: **Open**. Not caused by BUG-123, see the comparison below.
- Repro: run `YouTubeBackgroundChainTest` several times. About one class run in three fails, in a different test each time,
  always at "track ended → media no longer active" (5 s).
- Expected: when hidden page media ends, Gecko deactivates its media session and the app starts the BUG-105/106 wait for
  the next track.
- Actual: the sound stops, but the app gets only `onPause`; `onDeactivated`/`onStop` do not arrive within 5 s. The log has
  `PAUSED` updates and no `handoff: waiting for next media`. In passing runs the handoff starts about 25 ms after the
  sound stops.
- Effect: the page's session is not kept active, so its up-next countdown may be throttled (BUG-106). Whether a real
  YouTube playlist stalls is **NOT RUN**. No sound continues and nothing starts on its own.
- Evidence (local `logs/`): full suite `full-share` 296/297; three class reruns 1 failed (`chain-rerun-2`); app source
  without BUG-123 six runs 0 failed (`chain-base-*`); then alternating pairs (`ab-*`) — with BUG-123 **2 of 6** failed,
  without it **3 of 6**. Totals: 4 of 10 with, 3 of 12 without.
- Not known: whether GeckoView 162.0.2 introduced it. None of the older saved results shows it, but only one of them
  (`gecko1622-full`) ran on this engine.
- Affected: `media/MediaPlayback.kt` (`onPause`, `pageEnded`). Root cause not established.

### BUG-124 — Date picker cuts off the last week when the phone is sideways
'''),
    ]),
])
