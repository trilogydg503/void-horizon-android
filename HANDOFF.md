# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; never pushed — no remote configured)
- **Latest implementation commit:** `4789e71` feat: GeckoView engine spike with blocking, race and self-traffic results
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
- **Spike apps installed:** `com.voidhorizon.spike.webview` (from `9ba65dc`)
  and `com.voidhorizon.spike.gecko` (~200 MB, from `4789e71`). Throwaway;
  removing them is harmless but is still an uninstall → ask the owner first.
- **SDK:** AGP auto-installed SDK Platform 37.2 (needed by GeckoView).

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
- **GeckoView engine spike** (owner-approved "Install any test you need"):
  `:spike-gecko`, built-in WebExtension with `webRequestBlocking`. 0 leaks in
  19 runs, **including the two WebView gaps** (subresource redirect,
  WebSocket), service worker, popup, private mode and 6/6 startup-race runs.
  Costs: 198.5 MB debug APK (arm64), ~739 MB PSS vs ~206 MB, compileSdk 37.2,
  app must ship Gecko security updates, and **27.6 MB of self-initiated
  first-run traffic** (Mozilla Remote Settings; Safe Browsing v5 despite
  `SafeBrowsing.NONE`). Details and comparison: ARCHITECTURE §5.2 and §6.
- To reset the spike's own Gecko profile for the first-run traffic test, the
  spike gained a `reset_profile` extra that deletes only
  `com.voidhorizon.spike.gecko`'s `files/mozilla` (never the product app).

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
| `:spike-gecko` unit tests (`SpikeCasesTest`) | automated PASS — 3/3 |
| All modules `lintDebug` | automated PASS — 0 errors (app 3, webview 4, gecko 3 warnings) |
| Gecko spike: cold/iframe/redirects/WebSocket/media/SW/popup (pref)/private | device PASS — 0 leaks (runs `gk*`, see ARCHITECTURE §5.2) |
| Gecko spike: startup race, load before Shield ready | device PASS — 0 leaks 6/6 (mechanism not verified in Gecko source) |
| Gecko spike: scripted popup with default prefs (`gkpopup1`) | NOT RUN (popup blocker) |
| Gecko self-traffic, fresh profile 120 s (`gkfirst1`) | measured — 27.6 MB in / 311 KB out; hosts listed in ARCHITECTURE §5.2 |
| WebView self-traffic (SB + metrics off), 10+ runs | measured — 0 B |
| Private-session storage isolation (either engine) | NOT RUN |

## 5. Bugs

- **Open:** none
- **Closed:** BUG-001 (Espresso 3.5.0 on API 37) — fixed in `22f26df`
- **Next free ID:** `BUG-002`
- **Upstream / engine gaps:** GAP-WV-1 (subresource redirect hops), GAP-WV-2
  (WebSockets), GAP-WV-3 (SW client mandatory), GAP-GK-1 (first-run Remote
  Settings traffic), GAP-GK-2 (Safe Browsing v5 despite NONE), GAP-GK-3
  (popup blocker) — see Bug Tracker

## 6. Blocked on owner

1. 🛑 **Pick the engine: WebView or GeckoView** (ARCHITECTURE §6).
   Agent recommendation: **GeckoView**, because Horizon Shield's blocking is
   the product, and WebView's two leak classes cannot be fixed in app code.
   Conditions: commit to shipping each Gecko security release; decide the
   self-traffic policy (keep certificate revocation and tracking-protection
   lists? find the pref that stops Safe Browsing v5?); measure a release build
   for size. Choose WebView if a small, low-memory, auto-updated app with
   documented gaps matters more.
2. Optional: themed-icon check; optional star-visibility generator tweak.
3. Optional: uninstall the two spike apps when Phase 0 closes.

## 7. Next task

After the engine choice: **Phase 0 close-out + Phase 1 start.**

- GeckoView chosen: settle the self-traffic policy (find and verify the
  pref(s) for Safe Browsing v5 and Remote Settings, re-measure with
  `Get-UidTraffic.ps1` from a fresh spike profile → target 0 B or an
  owner-approved list), pick the filter-engine route for the built-in
  extension (license review), then move the engine into `:app` behind a
  tab/session boundary.
- WebView chosen: prove multi-profile private isolation in `:spike-webview`
  (`ProfileStore`; fixture has-cookie boolean, never values), pick a native
  filter engine for `shouldInterceptRequest`, document GAP-WV-1/2 to users.

**Acceptance:** server-log / netstats evidence for each claim, recorded in
ARCHITECTURE; engine decision recorded in ARCHITECTURE §7.

## 8. Safety notes

- Never uninstall or clear app data on the phone without a human gate. Always
  pass `leaveApksInstalledAfterRun=true` to connected tests.
- Fixture mappings: remove only this project's (`adb reverse --remove tcp:8711`,
  `tcp:8712`); never `--remove-all`. **None are active now**; fixture server stopped.
- Memory measurements: `ps -A` on the phone lists other apps' processes — record
  only this project's numbers; never copy other app names into docs.
- `dumpsys netstats detail` output includes the owner's Wi-Fi network name —
  use `tools\spike\Get-UidTraffic.ps1` (bytes only) and never paste raw output.
- Gecko MOZ_LOG files (`logs\gecko-net\`) contain Safe Browsing API keys in
  URLs — local only, git-ignored; redact `key=` before quoting.
- Temp files: `/data/local/tmp/vh_shot.png` was removed after pulling.
- Debug-only network security config for fixtures; never in release.
- No serials, keystores, signing passwords, or browsing logs in Git. The device
  serial lives only in the session's `ANDROID_SERIAL`.
