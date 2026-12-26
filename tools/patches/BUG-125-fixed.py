"""Bug Tracker: BUG-125 root cause, fix and evidence."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("**Open:** BUG-125 (medium, background audio). BUG-124 (low). BUG-123",
         "**Open:** BUG-124 (low). BUG-125 (medium, background audio) Fixed — awaiting verification (owner; device PASS). BUG-123"),
        ('''- Status: **Open**. Not caused by BUG-123, see the comparison below.
''', '''- Status: **Fixed — awaiting verification** (owner: YouTube autoplay in the background). Not in daily 0.1.19. Not caused
  by BUG-123, see the comparison below.
'''),
        ('''- Not known: whether GeckoView 162.0.2 introduced it. None of the older saved results shows it, but only one of them
  (`gecko1622-full`) ran on this engine.
- Affected: `media/MediaPlayback.kt` (`onPause`, `pageEnded`). Root cause not established.
''', '''- Root cause (engine, read at `FIREFOX_162_0_2_RELEASE`): at a track's end the page process sends paused, silent, stopped.
  `GeckoViewMediaControl` sends the app "stopped" only if the third message has arrived when it handles the first;
  otherwise the app gets `onPause`, and the state does not change again. `onDeactivated` does not follow for a page using
  the Media Session API: `MediaStatusManager` re-checks the active session only on an audible change, and "silent" came
  before "stopped", so `ShouldDeactivateController` stays false. Gecko's fallback timer is 24 hours. That this order caused
  each random failure is inferred from the source and the logs; the forced case below behaves the same way.
- Not new in 162.0.2: the same end-of-track code is in 159.0.1.
- Fix (`tools/patches/BUG-125.py`, tests `BUG-125-tests.py`): a hidden page that pauses itself within 1 s of the known end
  of its media gets the BUG-105 wait. A pause the app asked for (media card, headphones, audio focus) never counts. Log
  line `handoff: end reported as a pause`. No permission, preference or dependency change.
- Limits: live streams and pages without a known position keep the old behavior. A hidden page that deliberately pauses in
  its last second loses its media card after at most 45 s.
- Files: `media/MediaPlayback.kt`, `media/MediaControls.kt`, `tools/fixtures/youtube_chain_fixtures.py`.
- Verification: automated PASS — JVM 194/194, lint, build, host 231/231. Device PASS (agent-observed, Pixel 9a debug) —
  the forced case failed before the fix (`logs/bug125-red`) and passes after; then **12 of 12** class runs, 9/9 each
  (`logs/bug125-fixed-1` to `-12`). In 3 of those runs the engine misreported a natural end (4 times) and the app caught
  every one. Full suite 300/300, 33/33 audits, restart 1/1 (`logs/bug125-full`).
- **NOT RUN:** a real YouTube playlist in the background, by ear (owner).
'''),
    ]),
])
