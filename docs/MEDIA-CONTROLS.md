# Lock-screen and media-card controls

Owner request 2026-10-13: previous/next buttons on the lock screen, like the
owner's separate Void Browser. Owner decision: when a page has no previous/next
track, the buttons skip back/forward about 10 seconds.

## How it works

GeckoView 158 tells the app, per page media session, which actions the page
supports (`MediaSession.Delegate.onFeatures`: `PREVIOUS_TRACK`, `NEXT_TRACK`,
`SEEK_TO`, `SEEK_FORWARD`, `SEEK_BACKWARD`, …) and where it is
(`onPositionState`: duration, position, rate). `media/MediaControls.plan()`
(pure, unit-tested) turns that into the card:

| Slot | Shown as | When |
| --- | --- | --- |
| ⏮ / ⏭ | page's previous / next track (`ACTION_SKIP_TO_PREVIOUS/NEXT`) | page declares the track handler |
| ⏮ / ⏭ position | "Skip back" / "Skip forward" custom action | page can seek: 10 s via `seekTo` when the position is known, else the page's own `seekbackward/seekforward` step |
| ⏮ / ⏭ position | empty (slot reserved, so Stop never lands there) | neither |
| seek bar | `ACTION_SEEK_TO` + duration/position | page supports `SEEK_TO` and reports a finite position |
| ■ | "Stop" custom action | always |

Android 13+ builds the card from the session's PlaybackState; Android 12 and
lower draw the MediaStyle notification actions, which follow the same plan.
Position is extrapolated from the last report while playing and frozen on
pause. All actions go to the controlled (most recently playing) tab's GeckoView
media session only; previous/next are sent only while the page offers them.
After Stop or tab close the bridge is released, so a stale controller does
nothing.

## Observed on the phone (2026-10-13)

Pixel 9a, Android 17, GeckoView 158.0.20261007201254.

- Fixture with Media Session handlers (`/media-controls.html?handlers=1`):
  card ⏮ · seek bar · ⏭ · ■; `cmd media_session dispatch next/previous`
  reached the page's `nexttrack`/`previoustrack` handlers.
- Plain `<audio>` (`?handlers=0`): GeckoView reports seeking and position by
  default; card ⏪ · seek bar · ⏩ · ■. Tapping ⏩ on the real card: 21 s → 31 s;
  ⏪: 33 s → 23 s; ■: page paused, session inactive, service gone.
- **YouTube (`m.youtube.com`, signed in):** the page declares only play/pause
  and gives title/channel; no tracks, no seeking, no position
  (`actions=519`). Card: ⏯ and ■ only. Making ⏮/⏭ work on YouTube needs a
  YouTube-specific page script (owner decision pending, HANDOFF).
- Tests: `MediaControlsTest` (JVM, 5) and `MediaControlsTest` (phone, 2 — page
  tracks through a real `MediaController`; 10 s skips, seek bar, Stop really
  stops, stale controller restarts nothing), 3/3 repeated runs; full suite 61/61.

Not yet: page artwork on the card, and an inactive session still reports its
last PlaybackState (`PLAYING`) after Stop (no visible effect observed; the card
is removed).
