# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; no remote, never pushed)
- **Latest implementation commit:** `78565f9` fix: BUG-014 address bar select-all on tap;
  BUG-015 load-error notice. (Claude Code session after Codex's `2d711c1`/`17bb017`.)
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.
- **Phase:** 1 in progress — browser shell + Shield panel/site controls + DuckDuckGo
  + load-error notices delivered. Still missing for Phase 1: multiple tabs, basic
  downloads, owner-confirmed launcher icon.

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (`tegu_beta`), user build.
- **Connection at session end:** USB, authorized; USB powered; battery 80 %;
  touch mode true. The phone locked once mid-session (charging screensaver);
  the owner unlocked it.
- **Installed:** `com.voidhorizon.browser.debug` 0.1.0-debug from `78565f9`, Shield 0.3.4
  (unchanged), its test APK, and the two spike apps. Installed over by
  `connectedDebugAndroidTest` with `leaveApksInstalledAfterRun=true`; no clears or
  uninstalls this session.

## 3. What changed (this milestone — 2026-10-12, Claude Code)

- **BUG-014 fixed:** one tap on the address bar now selects the whole URL. Compose
  applied the tap's caret after focus and undid select-all; the first
  selection-only change after focus is kept as select-all (`ui/BrowserScreen.kt`).
  Found while driving the phone: a typed address was spliced mid-URL.
- **BUG-015 fixed:** failed top-level loads showed a blank white page
  (`onLoadError` not implemented → GeckoView halts silently). New
  `browser/LoadFailure.kt` maps WebRequestError to offline / unknown host /
  connection / untrusted certificate / no HTTPS version / redirect loop / other;
  the notice card shows it with Retry (re-requests the failed http(s) address
  through `load()` and the Shield gate) and Dismiss. **No certificate or
  HTTPS-only bypass.**
- **Finding — HTTPS-only "continue to HTTP":** recorded earlier as a kept owner
  decision, but GeckoView never shows Gecko's interstitial; `ERROR_HTTPS_ONLY`
  comes to the app like any other error. HTTP-only sites cannot be opened. See
  Blocked on owner #2.
- **BUG-005 investigated → Blocked on owner:** root cause established from the
  shipped rules/engine (Bug Tracker). EasyList has 0 scriptlet rules; YouTube
  video ads ride in the same first-party player data as the video; Ghostery
  scriptlets need uBO-format resources; the usable resources and lists are GPL-3.0.
  A video-page ad was not yet observed by the agent (phone locked mid-test).
- **Docs:** Bug Tracker mojibake (`â€”` etc., 30 lines) repaired; README,
  ARCHITECTURE updated.

Previous milestone (Codex, `4c7d5d2`/`2d711c1`):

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

BUG-014/015 milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1` | automated PASS — pinned = latest 158.0.20261007201254 |
| Baseline before edits: `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS (up to date) |
| `python tools/patches/BUG-015-load-error-notice.py`, `…/BUG-014-address-select-all-on-tap.py`, each run twice | automated PASS — applied, then "Already applied"; diff reviewed |
| Same Gradle command after the fix | automated PASS — lint 0 errors (same 7 warnings/2 hints); units 21/21 (4 new `LoadFailureTest`); APK 211,042,214 bytes |
| `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"` (fixture servers + reverse 8711–8713) | device PASS (agent-observed) — 20/20, incl. `bug014TapSelectsTheWholeAddress`, `bug015RefusedConnectionShowsRetryNoticeAndRetryRequestsAgain` |
| `python tools\fixtures\verify_shield_panel.py --since-file logs\bug014-015-suite-start.txt` | device PASS (agent-observed) — On/other/back-on/private/SPA 0 ad/track arrivals; Off 3; controls arrived |
| Before fix, by hand: tap URL-filled bar | FAIL observed — caret at tap point, typed text spliced (`logs\bug014-tap.png`) |
| Before fix: `nonexistent-host.invalid`, `expired.badssl.com` | FAIL observed — blank white page (`logs\bug015-dns.png`, `bug015-cert.png`) |
| After fix, by hand: tap bar → whole URL selected; DNS-failure and expired-cert notices | device PASS (agent-observed) — `logs\bug014-after-tap.png`, `bug015-after-dns.png`, `bug015-after-cert.png` |
| HTTPS-only error on the phone | NOT RUN — `neverssl.com` now redirects to an HTTPS host; mapping unit-tested only |
| BUG-005 YouTube watch-page ad observation | NOT RUN — phone locked mid-test; signed-out `m.youtube.com` home loaded with Shield on |
| Self-traffic socket check, media/Audio is King | NOT RUN this milestone — no engine, Shield or media change |

Previous Shield panel milestone (2026-10-12, Codex):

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

- **Open:** BUG-005 (YouTube ads, **Blocked** on owner licence/source decision).
  Closed: BUG-001 … BUG-004, BUG-006/007 (`4b75f29`), BUG-008 … BUG-012 (`4c7d5d2`),
  BUG-013 (`2d711c1`), BUG-014/015 (`78565f9`). **Next free ID:** `BUG-016`.
- **Engine gaps:** GAP-GK-1..6 (GAP-GK-6 new) — see Bug Tracker.

## 6. Blocked on owner

1. **GAP-GK-6 — Gecko's own DNS lookups.** Keep `network.dns.native_https_query`
   on (HTTPS-record features such as Encrypted Client Hello hints; may bypass
   Android Private DNS if you use it), or turn it off (all lookups through
   Android's resolver, respecting Private DNS)? To *test* the bypass I would
   need you to switch Private DNS on temporarily (phone setting).
2. **HTTPS-only sites.** Your 2026-10-12 decision kept Gecko's "continue to HTTP",
   but GeckoView never shows that screen; HTTP-only sites now get a "no secure
   version" notice with no way through. Keep it that way, or should a deliberate
   per-site "Open insecure HTTP site" button be designed later (needs an engine
   exception mechanism)?
3. **BUG-005 — YouTube video ads need GPL-3.0 parts.** Options: (A) bundle uBlock
   Origin's scriptlet resources + YouTube-relevant uBlock filters (GPL-3.0;
   copyleft for the extension that includes them, and they need frequent
   updates — a new update source); (B) write our own small MPL scriptlet for
   YouTube player data (owned maintenance and an arms race); (C) keep EasyList-only
   and document the limit. Recommendation: (A) only after your licence call,
   with list updates through the future HTTPS updater. Also wanted: which ads you
   see (pre-roll / mid-roll / feed banner; signed in or out).
4. **Sensory checks still pending:** launcher/themed icon, audible background
   playback and stop behavior (AGENTS.md §8/12). No new media claims.

## 7. Next task (default if no other priority is given)

**Multiple tabs (Phase 1).** BUG-005 is blocked on the owner's licence decision
(Blocked on owner #3), so the next unblocked Phase 1 slice is tabs: a tab
manager owning several `BrowserTab`s/`GeckoSession`s outside Compose, new tab,
switch, close, and pages opening `target=_blank`/popups in a new tab through
`NavigationPolicy`. Acceptance: Shield attached before every new tab's first
navigation (fixture server shows 0 LEAKs for cold load in a 2nd/3rd tab and a
popup tab); switching tabs never reloads a page or stops its media; closing a
tab releases its session (no ghost audio — owner-confirmed); tab churn ×20
shows no unbounded memory growth (`dumpsys meminfo`); panel/site controls follow
the selected tab. Reproduce with `Invoke-AppCase.ps1` + `connectedDebugAndroidTest`.

If the owner answers #3 with (A): BUG-005 per the Bug Tracker root cause — bundle
reviewed resources/rules, offline fixture first, then the real YouTube case and
owner-confirmed audible play/stop. No blanket video-host blocks or "ad-free
YouTube" claims.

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
  Port **8719** is reserved as never-listened (LoadErrorTest's refused connection).
- Phone left in the app on a neverssl.com page (HTTPS), Shield on, touch mode
  true. The app's normal profile now has history for m.youtube.com (one Short
  opened by a mis-aimed agent tap), badssl/neverssl test pages — no sign-in.
  Media volume was muted throughout; no owner audio was playing. Pulled
  screenshots, UI dumps and logs remain local/ignored; phone temp files removed.
- Driving tip: `input tap 300 377` (Shield strip text) is a safe spot to restore
  touch mode; y≈2200 lands on page content (it opened a YouTube Short).
- Manual taps paused when the owner showed the notification shade, then resumed
  after their “ready”. Automatic approval review later rejected an optional
  touch-mode-restoration tap; it was omitted. A subsequent read-only query
  observed touch mode already true. No system-setting change was used for tests.
- `dumpsys netstats` / `ps -A` output contains the owner's Wi-Fi name and
  other apps — use the byte/socket scripts, never paste raw output.
- Gecko `MOZ_LOG` files can contain API keys in URLs — local only.
