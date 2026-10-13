# Lock-screen and media-card controls

Owner request 2026-10-13: previous/next buttons on the lock screen, like the
owner's separate Void Browser. Owner decision: when a page has no previous/next
track, the buttons skip back/forward about 10 seconds.

## How it works

GeckoView 158 tells the app, per page media session, which actions the page
supports (`MediaSession.Delegate.onFeatures`: `PREVIOUS_TRACK`, `NEXT_TRACK`,
`SEEK_TO`, `SEEK_FORWARD`, `SEEK_BACKWARD`, …) and where it is
(`onPositionState`: duration, position, rate). `media/MediaControls.plan()`
(pure, unit-tested) turns that into the card.

GeckoView reports features only when they **change**. Gecko starts every tab's
controller with its default keys (play, pause, stop, seek-to, seek-forward,
seek-backward, focus; `0x23f`), so a page whose handlers are all defaults is never
reported. An unreported session therefore counts as the engine defaults, not as
"nothing" (BUG-026, `MediaControls.ENGINE_DEFAULT_FEATURES`).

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
  *(Correction, BUG-026: this passed only because the same tab had reported
  features for the previous fixture page. A plain page in a fresh tab got no skips.)*
- **YouTube (`m.youtube.com`, signed in):** title/channel, no tracks, no position;
  card ⏯ and ■ only (`actions=519`). *(Correction, BUG-026: `actions=519` was the
  app treating an unreported session as "nothing", not proof that YouTube's
  session cannot seek.)* Owner chose a YouTube page script (option A).
- Tests: `MediaControlsTest` (JVM, 5) and `MediaControlsTest` (phone, 2 — page
  tracks through a real `MediaController`; 10 s skips, seek bar, Stop really
  stops, stale controller restarts nothing), 3/3 repeated runs; full suite 61/61.

Historical finding: an inactive session still reported its last PlaybackState
(`PLAYING`) after Stop. BUG-025 now publishes STOPPED, removes all actions and
clears page metadata on release. Phone regression verification is pending.

## YouTube seek fallback (2026-10-13)

`assets/shield/youtube-media-controls.js` supplements YouTube's play/pause-only
session with `seekbackward`, `seekforward`, `seekto` and finite position reports.
Android then displays **Skip back 10 seconds**, **Skip forward 10 seconds**, a
seek bar and Stop. These buttons move within the current video. A page's existing
next/previous track handlers remain untouched and take precedence in the native
card. No playlist navigation is invented.

This static reviewed script runs at document start in the top frame's MAIN world
on YouTube, youtube-nocookie and YouTube Kids hosts only. It changes the page's own
video position; it does not play, navigate, fetch artwork, extract streams or
expose a page-to-native bridge. It is media support, so Shield's **Off for this
site** does not disable it. No new dependency, permission or self-initiated
network traffic. YouTube can change its player; unsupported/live videos get no
synthetic seek handlers or position, so no seek bar. Their card still has the
skip slots from the engine defaults (BUG-026), handled by Gecko's own default
seeking; that is untested on a YouTube live stream. Media lifecycle events update the position; there is no
timer or timeupdate polling. Transitioning to live/unloaded clears prior position
and synthetic seek handlers. Seeking paused media stays paused.

The debug extension manifest additionally matches just
`http://localhost/youtube-controls.html*` (Gecko match patterns cannot hold a port).
Its video fixture declares only
play/pause and never loads the fallback itself, so the phone test exercises the
actual shipped extension registration. Node checks require main/debug manifests
to differ only by that fixture match; release retains YouTube-only scope.

Windows reproduction (selected USB phone, fixture server/mappings from README):

```powershell
npm test --prefix tools\shield
.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.YouTubeMediaControlsTest"
python tools\fixtures\verify_youtube_controls.py --since-file logs\ytc-start.txt
```

Run one class per command: on this setup a comma-separated `class=` list ran
only its first class. Write `logs\ytc-start.txt` (`Get-Date -Format o`) before
the run. The fixture page reports each non-play/pause handler the fallback
declares (`ev=handler-<action>` in the server log), which proves the shipped
script was injected into the page's MAIN world.

Phone, 2026-10-13 (Claude Code): first runs FAILED. (1) The debug match had a
port, so the script was never injected. (2) Once it was, the card still lacked
skips: BUG-026. After both fixes: `YouTubeMediaControlsTest` 2/2 and
`verify_youtube_controls.py` PASS (10 s forward/back, seek bar, paused seek).

`YouTubeMediaControlsTest` checks 10 s seeking through a real Android controller,
seeking the playing tab while a blank tab is selected, no playback from a paused
seek, Stop and tab close releasing controls, and stale commands doing nothing.
Node tests cover finite-to-live/unloaded transitions, clamping, invalid inputs,
track-handler preservation, top-frame scope and release/debug registrations.
Phone and owner audible/screen-off results will be recorded in HANDOFF.

References: [Android playback-control slots](https://developer.android.com/about/versions/13/behavior-changes-13#playback-controls),
[MediaSession handlers](https://developer.mozilla.org/en-US/docs/Web/API/MediaSession/setActionHandler),
[position reporting/clearing](https://developer.mozilla.org/en-US/docs/Web/API/MediaSession/setPositionState).

Not yet: page artwork on the card.
