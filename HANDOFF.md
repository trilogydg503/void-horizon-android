# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; no remote, never pushed)
- **Latest implementation commit:** `3566580` feat: Phase 1 slice 1 - GeckoView browser shell with Horizon Shield attached before first load
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\` (build/test logs, screenshots, `fixtures\`, `spike\`, `gecko-net\`).
- **Phase:** 0 closed (engine chosen: GeckoView). Phase 1 slice 1 delivered.

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (`tegu_beta`), user build. WebView 156.0.8078.25 (unused now).
- **Connection at session end:** USB, authorized; USB powered; battery 80 %.
- **Installed:** `com.voidhorizon.browser.debug` 0.1.0-debug from `3566580`
  (first installed 10:59, data kept through every update), its test APK,
  and the two spike apps `com.voidhorizon.spike.webview` / `.gecko`.

## 3. What changed (this session)

- Phase 0: Git, contracts, scaffold, fixture servers, WebView and GeckoView
  spikes with server-verified results (ARCHITECTURE §5–6).
- **Owner decisions:** app ID `com.voidhorizon.browser`, minSdk 26, engine
  **GeckoView**; keep certificate revocation + Gecko tracker lists (attributed
  separately in the Shield panel); Safe Browsing off by default (later opt-in);
  GPU blocklist + both webcompat lists kept; add-on settings sync off; add-on
  blocklist and password recipes cannot be turned off by pref (GAP-GK-4/5,
  approved with note); Gecko bump routine in CLAUDE.md and AGENTS.md §10A.
- **Engine prefs** single source of truth `app/src/main/assets/gecko/engine-prefs.json`;
  `tools\gecko\check_gecko_prefs.py` verified 21/21 against `FIREFOX_158_0_BUILD2`.
- **Filter-engine comparison** written: `docs/FILTER-ENGINE.md` (owner gate).
- **Phase 1 slice 1** (`3566580`): GeckoView in `:app`; Horizon Shield
  built-in extension attached before the first load (release: empty rule set,
  says so; debug: fixture pipeline-test rules); one tab, address bar,
  back/forward/reload/stop, navigation policy, crash notice; BUG-002/BUG-003
  fixed. Details: README "Current state", ARCHITECTURE §3.
- New tools: `tools\spike\Watch-UidSockets.ps1` (primary self-traffic check),
  `tools\gecko\Get-GeckoRelease.ps1`, `tools\gecko\check_gecko_prefs.py`.

## 4. Verification

| Check | Result |
| --- | --- |
| `lintDebug` (app / spike-webview / spike-gecko) | automated PASS — 0 errors (4 / 4 / 3 accepted warnings) |
| `testDebugUnitTest` (app 14, webview spike 4, gecko spike 3) | automated PASS |
| `assembleDebug` | automated PASS — app debug APK ~208 MB (arm64) |
| `installDebug` over existing app | device PASS — `firstInstallTime` unchanged |
| Shield READY before any page; truthful strip | device PASS (`logs\vh_shot_shell1.png`) |
| Fixture cold page typed into the app (`app2`, `app3`) | device PASS — 0 LEAKs, 7 requests, 8 blocks |
| `connectedDebugAndroidTest -P…leaveApksInstalledAfterRun=true` | device PASS — 8/8 |
| App self-traffic, fresh launch 60 s (`Watch-UidSockets.ps1`) | device PASS — only `content-signature-2.cdn.mozilla.net:443` (approved) |
| App first-run (fresh Gecko profile) host list | NOT RUN — needs clearing the debug app's data (owner gate); spike `gkfirst3` stands |
| Spike `gkfirst3`: add-on settings off, Shield loads with add-on data off | device PASS — 0 leaks, collections as approved |
| `check_gecko_prefs.py` vs `FIREFOX_158_0_BUILD2` | automated PASS — 21/21 |
| Launcher icon | owner-confirmed PASS ("close enough") |
| On-screen keyboard Go (by hand) | NOT RUN by owner — automated IME test passes |
| Rotation / split screen / dark-light keep the page | NOT RUN |
| Audio is King (media, background, screen off) | NOT RUN — no media session yet |

## 5. Bugs

- **Open:** none. Closed: BUG-001, BUG-002, BUG-003. **Next free ID:** `BUG-004`.
- **Engine gaps:** GAP-WV-1..3 (WebView, not used), GAP-GK-1..5 — see Bug Tracker.

## 6. Blocked on owner

1. 🛑 **Filter engine** (`docs/FILTER-ENGINE.md`): A) Ghostery adblocker
   MPL-2.0 (recommended), B) adblock-rust MPL-2.0 via WASM, C) uBO core
   GPL-3.0+, D) AdGuard GPL-3.0-only. Nothing installed until chosen.
2. **Default search provider** (or none): today search text shows a message
   and nothing is sent.
3. **HTTPS-only interstitial:** Gecko lets the user "continue to HTTP" from
   its error page. Keep that, or block HTTP-only sites outright?
4. **Fresh-profile check of the app:** OK to clear the *debug* app's data once
   (`adb shell pm clear com.voidhorizon.browser.debug`) to verify its
   first-run host list? It holds no real browsing yet.
5. Optional by hand: tap the address bar, type a site, press the keyboard's
   Go; rotate the phone on a loaded page.

## 7. Next task

After the filter-engine choice (A recommended): build it into the Shield
extension with bundled EasyList + EasyPrivacy (no CDN calls), replacing the
pipeline-test rules for release; then the Shield panel (blocked counts per
page, Gecko tracker lists and certificate data attributed separately).

**Acceptance:** `docs/FILTER-ENGINE.md` acceptance list (fixture suite 0
LEAKs, real list syntax incl. exceptions, cosmetic hiding, 0 new hosts via
`Watch-UidSockets.ps1`, startup time + memory recorded, licence notices).

## 8. Safety notes

- Never uninstall or clear app data without a human gate; connected tests
  always with `leaveApksInstalledAfterRun=true`.
- Fixture mappings: only `adb reverse --remove tcp:8711` / `tcp:8712`.
  **None active now**; fixture server stopped.
- `dumpsys netstats` / `ps -A` output contains the owner's Wi-Fi name and
  other apps — use the byte/socket scripts, never paste raw output.
- Gecko `MOZ_LOG` files (`logs\gecko-net\`) can contain API keys in URLs —
  local only; redact `key=` before quoting.
- Verified Gecko/Gradle downloads live only in the session scratchpad.
