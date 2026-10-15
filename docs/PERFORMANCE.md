# Performance baseline

**2026-10-15 — BUG-049 (Open, test tooling): do not run
`Measure-Performance.ps1` until its backup-failure cleanup is fixed.** An isolated
mock-ADB run of the actual script shows that a rejected backup is still copied
over the intact original in `finally`, before restoration validation fails.
No real phone/profile operation was used or data loss observed. The successful
measurements below remain historical evidence; they do not verify failure safety.
See [`Bug Tracker.md`](../Bug%20Tracker.md) for reproduction and the next fix.

Phase 3 "measured performance". These are **samples on one named phone and a debug
build**, not a benchmark: debug builds are not R8-optimised, the owner's phone is
in normal daily use, and battery drain is not measured (the phone was on USB power,
where Android does not attribute discharge). Re-measure release/R8 in Phase 4.

## What is measured, and how

| Measure | Tool | Method |
| --- | --- | --- |
| Cold start to first frame | `tools/perf/Measure-Performance.ps1` | `am force-stop` (this app only), then `am start -W`; `TotalTime` |
| Cold start to "ready" | same | Platform **Fully drawn** time. `MainActivity` calls `ReportDrawnWhen { engine.navigationAllowed }`: Horizon Shield is attached and stored site-permission answers are cleared (BUG-036), i.e. the user can start browsing. No page load is awaited. |
| Hot start | same | Home key, then `am start -W` (`LaunchState: HOT`) |
| Memory | script + `PerformanceBaselineTest` | Summed `TOTAL PSS` of this app's own processes (`pkg` and `pkg:*`; the `.test` runner is excluded), `dumpsys meminfo <pid>` each |
| Idle CPU | script | `utime+stime` from `/proc/<pid>/stat` of every own process, before/after a 60 s idle window, foreground (New Tab) and background |
| Tab churn | `PerformanceBaselineTest#tabChurnMemoryLevelsOffAcrossRounds` | 4 rounds: open 5 fixture tabs (`cold.html`), close them, settle 5 s, sample. Round 0 is warm-up; growth from round 0 to round 3 must stay under 48 MB (a coarse leak guard; `TabsTest#tabChurnClosesEverySession` checks every engine session closes) |
| Media while using chrome | `PerformanceBaselineTest#mediaKeepsPlayingWhileEveryChromeToolIsUsed` | Fixture `media-bg.html` playing; address bar, Find, Shield panel, Downloads panel and tab switcher used in turn; after each, media still playing, foreground service running, same GeckoSession |

The script never loads the owner's saved pages: it backs `files/profile/session.json`
up in the app's cache (SHA-256 checked), removes it so every cold start opens a blank
New Tab, and restores it byte-for-byte with the app stopped. It refuses to run while
this app's media is playing (Audio is King), while another app is in front, or while
an earlier backup exists. Cookies, bookmarks, history, downloads and settings are not
touched; no data clear, uninstall or setting change. The app is left stopped.

```powershell
$env:ANDROID_SERIAL = '<serial of the authorized USB phone>'
.\tools\perf\Measure-Performance.ps1 -ColdRuns 5 -HotRuns 5 -IdleSeconds 60
# Fixture server for the in-app part: python tools\fixtures\shield_fixture_server.py ; adb reverse tcp:8711 tcp:8711
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.PerformanceBaselineTest"
adb logcat -d -v brief | Select-String "I/VHPerf"
```

The report is written to `logs\perf-<timestamp>.txt` (git-ignored).

## Baseline — 2026-10-15

Pixel 9a, Android 17 / SDK 37 (DP11.260918.006 beta), USB powered, battery 80 %.
`com.voidhorizon.browser.debug` 0.1.0-debug, GeckoView 158.0.20261007201254,
debug APK 211,514,622 bytes. Run `20261015-063123` (script) and two
`PerformanceBaselineTest` runs; **device PASS (agent-observed)**.

| Measure | Result |
| --- | --- |
| Cold start, first frame | 679 / 694 / 712 / 723 / 729 ms — **median 712 ms** |
| Cold start, ready to browse (Fully drawn) | 1615 / 1620 / 1685 / 1686 / 1838 ms — **median 1685 ms** (5/5 reported) |
| Hot start, first frame | 28 / 33 / 34 / 40 / 45 ms — **median 34 ms** |
| Memory after cold start + 10 s (blank New Tab) | 5 processes, 658 MB PSS |
| Memory in background (Home, ~70 s) | 4 processes, 502 MB PSS |
| Foreground idle, 60 s, New Tab | 0.28 CPU-seconds (≈0.5 % of one core) |
| Background idle, 60 s | 0.38 CPU-seconds (≈0.6 % of one core) |

Tab churn (second run, with per-process breakdown; first run agreed within 20 MB):

| Point | Processes | Total PSS |
| --- | --- | --- |
| Start (one restored tab) | 4, then 5 a moment later: main 318 MB, gpu 96, crashhelper 62, two content 103–105 | 584 MB (4 processes) |
| 5 fixture tabs open (round 0) | 8: main 411, gpu 301, crashhelper 59, five content 91–112 | 1,281 MB |
| After closing them (round 0) | 6: main 395, gpu 123, crashhelper 59, three content 95–109 | 884 MB |
| After closing them (rounds 1/2/3) | 6 | 864 / 866 / 873 MB |

**Churn growth after warm-up: −11 MB** (first run −14 MB): memory levels off; no
per-round leak. Media continuity: **PASS** (all five chrome tools, same session).

## Findings

- **Each open tab got its own Gecko content process** (~90–120 MB each), even for
  five tabs on the same fixture origin; closing the tabs returns all but one extra
  content process, which Gecko keeps warm (884 MB vs 584 MB after the first round,
  then flat). With the 32-tab cap this is the dominant memory cost on a phone.
  Gecko's process model is engine behaviour; any change (e.g. a content-process
  limit pref) affects site isolation and is a separate, reviewed decision — not
  made here.
- The GPU process grows to ~300 MB with five tabs open (one visible) and drops back
  to ~120 MB when they close.
- The `:crashhelper` process (~60 MB) is Gecko's out-of-process crash handler.
- The main process grows ~75 MB in the first churn round and then stays flat.
- Idle CPU is low in both foreground and background: no hot polling or busy loop
  observed. Background CPU includes Gecko's own timers. Wake locks were not inspected.
- Startup "ready" (~1.7 s cold) is dominated by Gecko runtime + Shield extension
  start; first frame (~0.7 s) shows the New Tab before that, with navigation held
  by the existing Shield gate.

## Not measured

Release/R8 build, battery drain over hours, Doze, thermal throttling, heavy real
sites, private-tab churn, low-memory kills of content processes, scrolling jank /
frame timing. These need either Phase 4 builds or owner participation.
