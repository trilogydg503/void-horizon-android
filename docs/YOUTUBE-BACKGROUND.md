# YouTube background next-video handoff (BUG-105)

The owner reported that the media card disappears at the end of a YouTube video,
and the up-next countdown resumes only after returning to VOID HORIZON.

The existing `youtube-background.js` keeps the page-facing visibility state visible.
Mobile YouTube also has a separate inactivity guard: the mobile bundle inspected
2026-11-04 schedules it after 1,800,000 ms and clears its autoplay interval when
paused. Its existing `user-activity` event refreshes this guard. The interval
countdown decrements once per second; it is not an animation-frame countdown.

Primary implementation inspected: the mobile bundle linked by
[mobile YouTube](https://m.youtube.com/) on that date, under
`/s/_/ytmweb/_/js/`; relevant functions in that response were `Icb`, `Gcb`,
`hJ`, `R5a`, and `F5a`. These generated names and event behavior can change.
Raw research responses remain local under ignored `logs/`; they are not bundled.

## Main cause and native handoff (2026-11-04)

The idle guard below is real, but only applies after 30 minutes without input. The main
cause is native: the media foreground service stopped at the end of each video.

- Android then keeps the app at previous-app priority (adj 700) for about 60 s, then cached
  (adj 900), and freezes all its processes about 10 s later.
- Android refuses to restart a foreground service from the background, so a next track
  that does start has no protection and is frozen while playing.

`MediaPlayback` now holds the service, audio focus and a timed partial wake lock for at most
`HANDOFF_MS` (45 s) when hidden media ends by itself, and new page media takes over that
service. The media card shows buffering with Stop during the wait, so it can linger up to
45 s after the last video when the site has no next track. This applies to every site, not
only YouTube. Expiry, returning to the app or closing the tab release everything. Stop, Pause,
unplugged headphones or lost audio focus end the wait; the page's next track is then paused if it
starts while the app stays hidden. Media paused earlier that the engine later deactivates gets
no handoff. The app still never calls Play and never picks a video.

Check, no lock or sleep (`check_background_chain.py --long`): plays about 78 s hidden, then
requires the service, app adj at most 250 and no frozen process until the app returns:

```powershell
python tools\fixtures\check_background_chain.py --output logs\bug105-long-check --long
```

`tools\fixtures\watch_media_handoff.py` is a read-only watcher for owner-driven live runs.
It sends no input and never touches the screen state.

Results and what is not yet proven: see BUG-105 and BUG-106 in `Bug Tracker.md` and HANDOFF.

## Hidden page timers during the wait (BUG-106)

With only the handoff, real YouTube took about 29–35 s or stalled until the 45 s limit. Once a
hidden page's media ends, nothing keeps the page awake, so Gecko throttles its timers and can
suspend it. YouTube's countdown is a 1 s `setInterval`, and video load is only about 2 s.

`MediaPlayback` now makes the waiting page's session active for the handoff only, and inactive
again when the handoff ends. Other hidden tabs stay throttled, and no engine preference changes.
Turning off `dom.timeout.enable_budget_timer_throttling` or `dom.suspend_inactive.enabled` was
rejected because every hidden tab would then run timers, at a standing battery cost.

Trade-off: during the wait a page on another site can see itself as visible, then hidden again.
YouTube's own script already hides visibility changes from the page.

Measured on 2026-11-04, locked by hand on USB power: the next video played about 12 s after the
end in 4 of 4 runs, with ticks 1.0 s apart. The owner's stopwatch had Brave at 15–18 s; these are
different methods, so treat them as "on par", which is how the owner described it.

Check, no lock or sleep: the page burns CPU on timers between tracks, and ticks must stay at most
3 s apart with the next track starting while hidden:

```powershell
python tools\fixtures\check_background_chain.py --output logs\bug106-heavy-check --heavy
```

## Ends that arrive only as a pause (BUG-125)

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

At a genuine natural completion of a finite video observed playing in a hidden
document, the static YouTube-only script emits that existing site event once.
It captures the real engine visibility getter before applying the page-facing
override. It does not emit for ordinary Pause/Stop, an unloaded/never-played video,
a synthetic event, a live stream or a foreground completion. It keeps no persistent
state and adds no polling timer, service, permission, network endpoint or dependency.

The site still owns autoplay, Cancel, scroll/dialog guards and navigation. The app
does not call play, click Play now, choose a video, change the site's autoplay
setting or relax the engine's autoplay policy. Shield Off does not disable this
existing media-support script. Private sessions use the same ephemeral behavior.

This targets a confirmed independent site guard. It does **not** establish that
the owner's particular live stall had this cause; live owner verification remains
separate from the accelerated fixture. Short plain countdowns already worked in
the baseline, including background and screen-off runs. This section's script makes
no native change; the native handoff is described above. No global timer/autoplay
preference change was made.

## Reproduction and verification

`YouTubeBackgroundChainTest` uses the debug-only `/youtube-chain.html` registration
to execute the shipped script in real Gecko. Its ordinary interval countdown is
the control. Runs whose ID starts `idle105` accelerate the independent site idle
guard to 3 seconds while the first track is playing; the first track ends after
about 5 seconds. This is a behavioral model, not an execution of YouTube's bundle
or a claim of a real 30-minute YouTube run.

The fixture server observes `playing1`, `idle`, `activity`, `ended1`, countdown
ticks and `playing2`. The same fixture without the candidate script remains idle.
The host-driven check runs without instrumentation and records protected profile
hashes before/after; it backs up and restores only the debug session/history.
Use a new output directory each time and leave the phone idle during restoration:

```powershell
python tools\fixtures\check_background_chain.py --output logs\bug105-host-check --idle-guard
```

Inspect its `ready.png` before creating `continue.txt` in that output folder;
the script then touches the known fixture Play button. It refuses other focused
apps or existing media. Background-only is the default. `--screen-off` explicitly
sleeps/wakes the phone and requires the owner to unlock it afterward; do not use
that option in routine verification after the owner's 2026-11-04 feedback.

Offline checks are part of `npm test` in `tools/shield`. They include the
independent idle guard, autoplay Off, Cancel, explicit pause/stop and invalid/stale
events. Device results and remaining live acceptance are recorded in HANDOFF.

2026-11-04 candidate `3ef9776`: 3/3 new phone tests, 5/5 existing media tests,
YouTube-controls server audit and host-driven idle handoff PASS; protected profile
hashes unchanged. Offline checks 17 engine + 95 Node, 153 JVM, lint/debug/test APK
PASS. No live YouTube or owner-confirmed audible result is claimed. Daily 0.1.8/9
was not rebuilt or installed over during this investigation.
