# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; never pushed — no remote configured)
- **Latest implementation commit:** `9ba65dc` feat: WebView engine spike with server-verified blocking results
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\` (build/test logs, screenshot, `fixtures\requests.jsonl`, `spike\*.txt`).

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (product `tegu_beta`, i.e. a beta/QPR build), user build.
- **System WebView:** `com.google.android.webview` 156.0.8078.25.
- **Connection at milestone:** USB, authorized `device`; USB powered: true; battery 80 %.
- **Last successful install:** `com.voidhorizon.browser.debug` 0.1.0-debug from
  `22f26df`, first installed 2026-10-12 10:59 (phone time); test APK
  `com.voidhorizon.browser.debug.test` is also installed.
- **Spike app installed:** `com.voidhorizon.spike.webview` 0.0.1-spike (from
  `9ba65dc`). Throwaway; removing it later is harmless but is still an
  uninstall → ask the owner first.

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
  (README, and with owner approval AGENTS.md §7 and CLAUDE.md, updated).
- Fixture servers for the spike: `tools/fixtures/shield_fixture_server.py`
  (ports **8711** first party `localhost`, **8712** third party `127.0.0.1`).
- **WebView engine spike** (`:spike-webview`, `tools/spike/Invoke-SpikeCase.ps1`):
  results in `docs/ARCHITECTURE.md` §5.1. Network blocking works for cold
  loads, iframes (incl. inside allowed frames), popups, media, main-frame
  redirects and service workers (with the SW client). **Engine gaps:**
  subresource redirect hops and WebSockets are never offered to the app.
  MULTI_PROFILE is supported on this phone. ~206 MB PSS after a cold load.
- GeckoView spike **not started**: it is a new dependency from a new Maven
  repository that bundles its own engine and may make its own network
  requests → owner gate (CLAUDE.md human gates).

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
| Launcher icon (App info / launcher) | **owner-confirmed PASS** 2026-10-12 — "close enough"; the star field is not visible at launcher size (optional owner-gated generator tweak, not a bug) |
| Themed (monochrome) icon | NOT RUN — owner has not checked it yet (optional) |
| `:spike-webview` unit tests (`SpikeRulesTest`) | automated PASS — 4/4 |
| `:spike-webview` lint | automated PASS — 0 errors (4 spike-only warnings; `MissingOnRenderProcessGone` is a false positive, override present) |
| WebView spike: cold/iframe/popup/media/main-frame redirect/SW | device PASS — 0 leaks in the fixture server log (runs `wvcold1`, `wvpopup1`, `wvmedia1`, `wvrnav1`, `wvswon1`) |
| WebView spike: subresource redirect, WebSocket | **FAIL (engine gap)** — 1 leak each (`wvredir1`, `wvws1`) |
| WebView spike: SW client off (control) | FAIL as expected — 1 leak (`wvswoff1`) |
| WebView private profile isolation | NOT RUN |
| GeckoView spike | BLOCKED — owner approval for the dependency |

## 5. Bugs

- **Open:** none
- **Closed:** BUG-001 (Espresso 3.5.0 on API 37) — fixed in `22f26df`
- **Next free ID:** `BUG-002`
- **Upstream / engine gaps:** GAP-WV-1 (subresource redirect hops), GAP-WV-2
  (WebSockets), GAP-WV-3 (SW client mandatory) — see Bug Tracker

## 6. Blocked on owner

1. **GeckoView spike approval** — adds `org.mozilla.geckoview` (latest
   `158.0.20261007201254`) from `https://maven.mozilla.org/maven2/`, MPL-2.0,
   bundling the Gecko engine (APK grows by tens of MB per ABI — to be
   measured). Gecko may contact Mozilla services on its own; the spike would
   turn off what GeckoRuntimeSettings allows and **measure** any remaining
   self-initiated traffic before anything is recorded as acceptable.
2. Optional: themed-icon check; optional star-visibility generator tweak.
3. After both spikes: **pick the engine** (WebView or GeckoView).

## 7. Next task

If GeckoView is approved: `:spike-gecko` module mirroring `:spike-webview`
(same fixture cases, same LEAK criteria, built-in WebExtension or the current
GeckoView request-filter API), plus APK size per ABI and memory.

If not yet approved (independent work): **prove WebView private-profile
isolation** in `:spike-webview` using androidx.webkit `ProfileStore`
(MULTI_PROFILE is supported): set a fixture cookie and localStorage in the
default profile, load in a named private profile, show via the fixture
server log (add a has-cookie boolean, never cookie values) that nothing
crosses; then delete the profile and show its storage is gone.

**Acceptance:** server-log evidence for each claim, recorded in ARCHITECTURE §5.

## 8. Safety notes

- Never uninstall or clear app data on the phone without a human gate. Always
  pass `leaveApksInstalledAfterRun=true` to connected tests.
- Fixture mappings: remove only this project's (`adb reverse --remove tcp:8711`,
  `tcp:8712`); never `--remove-all`. **None are active now**; fixture server stopped.
- Memory measurements: `ps -A` on the phone lists other apps' processes — record
  only this project's numbers; never copy other app names into docs.
- Temp files: `/data/local/tmp/vh_shot.png` was removed after pulling.
- Debug-only network security config for fixtures; never in release.
- No serials, keystores, signing passwords, or browsing logs in Git. The device
  serial lives only in the session's `ANDROID_SERIAL`.
