# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; no remote, never pushed)
- **Latest implementation commit:** `2d711c1` fix: BUG-013 bound Shield control initialization;
  panel/site controls in `4c7d5d2`.
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.
- **Phase:** 1 in progress — browser shell + Shield panel/site controls + DuckDuckGo delivered.

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (`tegu_beta`), user build.
- **Connection at session end:** USB, authorized; USB powered; battery 80 %;
  touch mode restored (`mInTouchMode=true`).
- **Installed:** `com.voidhorizon.browser.debug` 0.1.0-debug from `2d711c1`, Shield 0.3.4,
  its test APK, and the two spike apps. Installed over; firstInstallTime
  remains 2026-10-12 10:59:14, lastUpdateTime 14:01:43 (phone time).
  Historical one-time clear was approved/done in the previous Shield session;
  no clears or uninstalls this session.

## 3. What changed (this milestone)

- **Shield panel:** scrolling sheet with actual site mode, bounded observed
  request count, bundled list versions and separately attributed Gecko data.
- **Off/On for this site:** persistent normal-site choices, public-suffix and
  private-hosting scope, private sessions excluded. Engine config/choices load
  before READY/first navigation. Mode changes never automatically reload;
  user chooses Reload for existing content. Same-origin SPA URL changes retain
  controls and counts. No list downloads, new engine version or media player.
- **BUG-008 … BUG-012 closed:** replacement handle, PSL flags, content binding
  permission, private count refresh and SPA URL tracking. See Bug Tracker.
- **BUG-013 closed:** independent 15-second control initialization deadline;
  startup remains gated, explicit unprotected choice works instead of hanging.
  Debug-only isolated fault variant exercises the real engine and pending page.
- **Boundaries:** new `shield/ShieldController.kt`, `ui/ShieldPanel.kt` and
  `tools/shield/src/site-policy.js`; top-frame native messaging is read-only
  and validates the actual session/sender/URL. Control messages are accepted
  only from the bundled background port. No privileged page-command bridge.
- **Tools/docs:** `shield_panel_server.py` (8713), server audit helper;
  `docs/SHIELD-PANEL.md`, README, ARCHITECTURE and FILTER-ENGINE updated.

Previous milestones retained:

- **Current owner decision:** **DuckDuckGo** search (later instruction
  2026-10-12; supersedes the earlier “no search for now”). Search text is sent
  only on Go via HTTPS; suggestions remain off. Search control offers a
  persistent local DuckDuckGo/Disabled choice without page reload.
- **BUG-006 closed:** malformed, encoded, trailing-dot and Unicode
  `.onion`/`.i2p` input stays local before any search fallback. Malformed
  explicit HTTP(S) URLs produce a local error instead of search.
- **BUG-007 closed:** opening search options dismisses the address keyboard.
- **BUG-005 open:** owner reports YouTube ads still getting through. Agent
  reproduction/format evidence pending; missing scriptlet integration is a
  candidate gap, not an established cause. Do not claim YouTube is fixed.
- **Historical owner decisions 2026-10-12:** filter engine **A — Ghostery adblocker**
  (MPL-2.0); originally **no search provider** for now; **keep** Gecko's HTTPS-only
  "continue to HTTP"; one-time clear of the debug app approved and done.
- **Horizon Shield** now runs the Ghostery engine serialized from bundled
  EasyList + EasyPrivacy (`tools/shield/`, deterministic, committed output;
  release and debug engines). Cosmetic filtering works (content script +
  `tabs.insertCSS`). No runtime downloads; scriptlets, `$redirect` resources,
  CSP filters and in-app list updates not yet.
- **Fresh-profile app traffic:** approved Mozilla hosts only, plus UDP/53 to
  the phone's own resolver from Gecko's native HTTPS-record lookups → GAP-GK-6
  (possible Private DNS bypass, owner decision pending).
- **BUG-004** fixed: after Go the page takes focus (also outside touch mode).
- Tools: `tools\spike\Invoke-AppCase.ps1` (fixture case through the real
  app's address bar), `Watch-UidSockets.ps1` now lists `system-dns`
  separately, `tools\shield\update-lists.ps1`.
- Docs: `docs/FILTER-ENGINE.md` (decision, implementation, acceptance
  results), `docs/THIRD-PARTY.md` (licences), README, ARCHITECTURE.

## 4. Verification

Current Shield panel milestone (2026-10-12):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1`; Java/wrapper | automated PASS — pinned/latest Gecko 158.0.20261007201254; JBR 25.0.3; Gradle 9.6.1 unchanged |
| `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — lint 0 errors/7 warnings/2 hints; units 17/17; APK 211,038,410 bytes |
| `npm test` in `tools/shield` | automated PASS — 11 filter + 5 site-policy checks (16 total) |
| `npm run build`; compare all six asset SHA-256 hashes | automated PASS — deterministic; filter binaries/list metadata unchanged |
| `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — final 18/18, 0 skipped, incl. normal startup, exact `.com` PSL and SPA cases |
| Same command plus `-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ShieldStartupFailureTest -Pandroid.testInstrumentationRunnerArguments.vhControlFault=true` | device PASS (agent-observed) — isolated fault 1/1; 0 fixture arrivals before explicit choice, all three targets plus allowed image after choice |
| `python tools/fixtures/verify_shield_startup.py --since-file logs/fault-start.txt --stage waiting` then `--stage continued` | device PASS (agent-observed) — server audit PASS at both checkpoints; README describes the cache-marker coordination |
| `python tools/fixtures/verify_shield_panel.py --since-file logs/panel-final-start.txt` | device PASS (agent-observed) — On, other IP site, private, On restored, SPA: 0 target arrivals; Off: all 3 target types arrived; allowed control arrived in every case |
| Manual panel → Off → app restart → On restored | device PASS (agent-observed) — persistence, 0/3/0 target arrivals, hidden/visible/hidden cosmetics; fixture protection restored |
| Panel screenshot at current font scale | device PASS (agent-observed) — readable scrolling sheet, actual list versions; local `logs/shield-panel.png` |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved Mozilla endpoint, 0 unapproved; no fresh-profile wipe/rerun |
| Earlier failures/attempts | Retained: missing content permission → 3 panel timeouts; binding/count ordering hardened; exact-count=3 assumption failed on new-ID retries. BUG-013 JUnit assumption appeared as a failure despite Gradle exit 0; replaced with normal/fault variants. Final suite/XML 18/18; isolated fault 1/1. Test compile typo corrected. Asset rebuild initially denied helper spawn by sandbox; approved local rebuild deterministic |
| Media audibility/background, full private storage isolation, BFCache/renderer death | NOT RUN; only explicit session replacement and synthetic private exception boundary tested |

Previous search milestone (2026-10-12):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1`; JBR `java -version`; `gradlew.bat --version` | automated PASS — pinned/latest Gecko 158.0.20261007201254; JDK 25.0.3; Gradle 9.6.1 |
| `gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — lint 0 errors/5 warnings/2 hints; units 17/17; debug APK 211,030,308 bytes |
| `gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — final 12/12 incl. submit-only search, disabled mode, settings persistence, BUG-006 and BUG-007 |
| Initial instrumentation attempt | 10/11: test raced prior DuckDuckGo redirect; test isolated with stable fixture; rerun 11/11, final 12/12 after BUG-007 test |
| DuckDuckGo through address bar Go | device PASS (agent-observed) — actual result page loaded; local `logs/duckduckgo-results.png` |
| `python tools/patches/duckduckgo-search.py`, `python tools/patches/search-network-marker-hardening.py` | automated PASS — applied then repeated verified no-op; diff reviewed |
| `npm test` in `tools/shield` | automated PASS — 11/11 shipped-engine checks |
| `Invoke-AppCase.ps1 -Case cold -Run ddgcold1`, `-Case engine -Run ddgengine1` | device PASS (agent-observed) — 0 LEAKs, all allowed controls arrived; exception arrived, cosmetic report hidden |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — one approved Mozilla endpoint, 0 unapproved; no fresh-profile run/data wipe |
| Audio/background/YouTube playback, rotation/split screen | NOT RUN this session; media architecture unchanged |

Previous Shield milestone evidence (retained, not upgraded or all rerun):

| Check | Result |
| --- | --- |
| `npm test` (tools/shield, against shipped engine.bin) | automated PASS — 11/11 |
| Shield build deterministic (rebuild → identical hashes) | automated PASS |
| `lintDebug` / `testDebugUnitTest` / `assembleDebug` | automated PASS — 0 lint errors; unit 14/14 |
| `connectedDebugAndroidTest` (touch mode and verified non-touch mode) | device PASS — 8/8 each |
| Shield suite via the app (`appeng3`–`appeng8`: cold, redirect, redirect-nav, ws, sw, media) | device PASS — 0 LEAKs, allowed requests arrived |
| `@@` exception + cosmetic `.ad-banner` hidden (`appeng2`) | device PASS |
| Self-traffic with the engine (`Watch-UidSockets.ps1`, 60 s) | device PASS — approved host only |
| App fresh-profile first launch (120 s) | device PASS with note — approved hosts + system DNS (GAP-GK-6) |
| Cold start → Shield READY | measured — 1.35–1.42 s after process start; activity 0.60–0.66 s |
| Memory, cold page loaded | measured — ~906 MB PSS across 7 app processes (high; Phase 3 performance work) |
| Real-world sites by hand (news site, video site) | NOT RUN — owner check welcome |
| Audio is King / rotation / split screen | NOT RUN |

## 5. Bugs

- **Open:** BUG-005 (YouTube ads, owner report). Closed: BUG-001 … BUG-004,
  BUG-006/007 (`4b75f29`), BUG-008 … BUG-012 (`4c7d5d2`), BUG-013 (`2d711c1`). **Next free ID:** `BUG-014`.
- **Engine gaps:** GAP-GK-1..6 (GAP-GK-6 new) — see Bug Tracker.

## 6. Blocked on owner

1. **GAP-GK-6 — Gecko's own DNS lookups.** Keep `network.dns.native_https_query`
   on (HTTPS-record features such as Encrypted Client Hello hints; may bypass
   Android Private DNS if you use it), or turn it off (all lookups through
   Android's resolver, respecting Private DNS)? To *test* the bypass I would
   need you to switch Private DNS on temporarily (phone setting).
2. **Sensory checks still pending:** launcher/themed icon, audible background
   playback and stop behavior (AGENTS.md §8/12). No new media claims.
3. **For BUG-005 investigation later:** capture a repeatable YouTube ad case
   (pre-roll/mid-roll/banner; signed-in versus signed-out) and confirm audible
   normal playback/stop after any video filtering change. Not blocking search
   or independent browser work.

## 7. Next task (default if no other priority is given)

**BUG-005 — bounded YouTube/scriptlet investigation.** Capture the reported ad
format/scenario; inspect current Ghostery-supported scriptlets/resources and
upstream YouTube rules, licences and injection isolation. Prepare a bounded
offline fixture for supported response/scriptlet rules before integrating.
Acceptance: fixture proves supported ad fields/requests are removed without
breaking normal media data, Shield suite stays clean, actual YouTube scenario
is exercised, and owner confirms audible play/stop/continuity. No blanket
video-host blocks, site-player replacement or “ad-free YouTube” claim without
evidence. New self-initiated traffic/sources require the existing owner gate.

Phase 1 still lacks tabs and basic downloads; full private UI/storage isolation,
filter updater and media/background milestones remain open. BFCache/history
without a network request needs explicit count/lifecycle coverage.

## 8. Safety notes

- Never uninstall or clear app data without a human gate (the one-time debug
  clear was approved and is done). Connected tests always with
  `leaveApksInstalledAfterRun=true`.
- `Invoke-AppCase.ps1` sends a hardware Enter → the phone leaves touch mode;
  tap the screen to restore before touch-sensitive tests.
- Fixture mappings: only `adb reverse --remove tcp:8711` / `tcp:8712` / `tcp:8713`.
  **None active now**; both project fixture helpers stopped and 0 listeners remain.
  BUG-013's project-owned cache markers removed.
- Phone left in the app's new-tab screen with DuckDuckGo selected, Shield
  active, keyboard hidden and touch mode restored. Pulled screenshots/local
  logs remain ignored; project-owned phone screenshot temp removed.
- Manual taps paused when the owner showed the notification shade, then resumed
  after their “ready”. Automatic approval review later rejected an optional
  touch-mode-restoration tap; it was omitted. A subsequent read-only query
  observed touch mode already true. No system-setting change was used for tests.
- `dumpsys netstats` / `ps -A` output contains the owner's Wi-Fi name and
  other apps — use the byte/socket scripts, never paste raw output.
- Gecko `MOZ_LOG` files can contain API keys in URLs — local only.
