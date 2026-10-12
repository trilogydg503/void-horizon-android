# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; never pushed — no remote configured)
- **Latest implementation commit:** `22f26df` feat: Phase 0 Kotlin + Compose scaffold, verified on Pixel 9a / Android 17
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\` (build/test logs, `vh_shot_foundation.png`).

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (product `tegu_beta`, i.e. a beta/QPR build), user build.
- **System WebView:** `com.google.android.webview` 156.0.8078.25.
- **Connection at milestone:** USB, authorized `device`; USB powered: true; battery 80 %.
- **Last successful install:** `com.voidhorizon.browser.debug` 0.1.0-debug from
  `22f26df`, first installed 2026-10-12 10:59 (phone time); test APK
  `com.voidhorizon.browser.debug.test` is also installed.

## 3. What changed

- Owner confirmed **application ID `com.voidhorizon.browser`** (debug suffix
  `.debug`) and **minSdk 26**. Owner installed the SDK via Studio's setup wizard.
- Git initialized with local identity; AGENTS.md adopted as the governing
  contract (CLAUDE.md points at it); HANDOFF moved from `docs/` to the root.
- Toolchain verified from upstream and pinned: AGP **9.4.1**, Gradle 9.6.1
  (SHA-256 pinned), Kotlin 2.4.21 (AGP built-in Kotlin), Compose BOM
  2026.09.00, compile/target SDK 37. Builds use Studio's JBR (OpenJDK 25.0.3).
- Scaffold: single activity, Compose + Material 3, VOID dark palette, honest
  foundation screen ("no engine, Shield not active"). No permissions; all
  backup/device-transfer excluded; cleartext off; config changes handled
  in-activity; predictive back; edge-to-edge.
- BUG-001 (test tooling): Compose ui-test pulled espresso-core 3.5.0, which
  crashes on API 37 → pinned 3.7.0.
- **Discovered safety hazard:** AGP's `connectedDebugAndroidTest`
  **uninstalls the app after the run** by default, wiping the profile. Always
  run it with `-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true`
  (README updated). AGENTS.md §7 and CLAUDE.md still list the bare command;
  the owner should approve a wording change to those contracts.
- Fixture servers for the spike: `tools/fixtures/shield_fixture_server.py`
  (ports **8711** first party `localhost`, **8712** third party `127.0.0.1`).

## 4. Verification

| Check | Result |
| --- | --- |
| Local Git identity | automated PASS |
| Gradle wrapper distribution SHA-256 vs published | automated PASS |
| Fixture servers: pages, redirect hop, request log (curl on PC) | automated PASS |
| `.\gradlew.bat lintDebug` | automated PASS — 0 errors, 3 accepted warnings (see ARCHITECTURE §1) |
| `.\gradlew.bat testDebugUnitTest` | NO-SOURCE — no unit tests exist yet (honest baseline) |
| `.\gradlew.bat assembleDebug` | automated PASS — `app-debug.apk` 11.9 MB |
| Device check (adb devices, props, battery) | device PASS |
| `.\gradlew.bat installDebug` (install over, no wipe) | device PASS |
| Launch via monkey; `MainActivity` top-resumed; screenshot reviewed | device PASS |
| App log during launch (PID-scoped, 42 lines) | device PASS — no errors/crashes |
| `connectedDebugAndroidTest -P...leaveApksInstalledAfterRun=true` | device PASS — 3/3 (after BUG-001 fix); app still installed, same firstInstallTime |
| Rotation / split screen / theme switch keep state | NOT RUN — needs owner hands or a settings change |
| Icons regenerate identically on Windows | NOT RUN — numpy/Pillow not installed (Linux check of 2026-10-10 stands) |
| Launcher icon on home screen + themed icon | NOT RUN — owner-confirmed check pending |

## 5. Bugs

- **Open:** none
- **Closed:** BUG-001 (Espresso 3.5.0 on API 37) — fixed in `22f26df`
- **Next free ID:** `BUG-002`
- **Upstream / engine gaps:** to be recorded by the Phase 0 spike

## 6. Blocked on owner

1. **Icon check:** on the Pixel's home screen / app drawer, confirm the
   VOID HORIZON icon looks right; then enable *Wallpaper & style → Themed
   icons* (if you use it) and confirm the monochrome arc + sparkle reads well.
2. **Contract wording:** approve adding the `leaveApksInstalledAfterRun`
   property to the `connectedDebugAndroidTest` command in AGENTS.md / CLAUDE.md.
3. After the spike: **pick the engine** (WebView or GeckoView).

## 7. Next task — WebView engine spike

Build a bounded WebView prototype (not a browser) in a spike source set or
module and prove first-request blocking on the phone:

1. Add `INTERNET` + debug-only network security config allowing cleartext to
   `localhost` and `127.0.0.1` only; verify the merged **release** manifest
   has neither.
2. One WebView with a hard-coded spike rule set (`127.0.0.1:8712/ads/*`,
   `/track/*`) in `shouldInterceptRequest`, attached before the first `loadUrl`.
   Add `androidx.webkit` 1.17.1; check `MULTI_PROFILE` at runtime.
3. Start fixtures, `adb reverse tcp:8711 tcp:8711` and `tcp:8712 tcp:8712`,
   load `http://localhost:8711/cold.html?run=<id>` cold; repeat for popup,
   redirect, media, service-worker cases.

**Acceptance:** `logs/fixtures/requests.jsonl` shows **no** `/ads/` or
`/track/` request for each run while every `/ok/` request is present; gaps
(e.g. redirect hops, service worker, WebSocket) recorded honestly as FAIL/gap
in ARCHITECTURE §5. Then the same for GeckoView, then the owner gate.

## 8. Safety notes

- Never uninstall or clear app data on the phone without a human gate. Always
  pass `leaveApksInstalledAfterRun=true` to connected tests.
- Fixture mappings: remove only this project's (`adb reverse --remove tcp:8711`,
  `tcp:8712`); never `--remove-all`. **None are active now.**
- Temp files: `/data/local/tmp/vh_shot.png` was removed after pulling.
- Debug-only network security config for fixtures; never in release.
- No serials, keystores, signing passwords, or browsing logs in Git. The device
  serial lives only in the session's `ANDROID_SERIAL`.
