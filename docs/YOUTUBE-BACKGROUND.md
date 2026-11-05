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

## Candidate behavior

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
the baseline, including background and screen-off runs. No native media-service
grace period or global timer/autoplay preference change was made.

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
