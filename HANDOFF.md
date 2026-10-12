# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (local only; no remote, never pushed)
- **Latest implementation commit:** `57c1957` feat: Horizon Shield on the Ghostery adblocker engine with bundled EasyList + EasyPrivacy
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.
- **Phase:** 1 in progress — browser shell + real Horizon Shield delivered.

## 2. Device

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (`tegu_beta`), user build.
- **Connection at session end:** USB, authorized; USB powered; battery 80 %;
  touch mode restored (`mInTouchMode=true`).
- **Installed:** `com.voidhorizon.browser.debug` 0.1.0-debug from `57c1957`
  (its data was cleared once, with owner approval, for the fresh-profile
  traffic check), its test APK, and the two spike apps.

## 3. What changed (this milestone)

- **Owner decisions 2026-10-12:** filter engine **A — Ghostery adblocker**
  (MPL-2.0); **no search provider** for now; **keep** Gecko's HTTPS-only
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

- **Open:** none. Closed: BUG-001 … BUG-004. **Next free ID:** `BUG-005`.
- **Engine gaps:** GAP-GK-1..6 (GAP-GK-6 new) — see Bug Tracker.

## 6. Blocked on owner

1. **GAP-GK-6 — Gecko's own DNS lookups.** Keep `network.dns.native_https_query`
   on (HTTPS-record features such as Encrypted Client Hello hints; may bypass
   Android Private DNS if you use it), or turn it off (all lookups through
   Android's resolver, respecting Private DNS)? To *test* the bypass I would
   need you to switch Private DNS on temporarily (phone setting).
2. **Hand check (optional):** open two or three real sites you use (a news
   site, a recipe site) and tell me how they look — ad gaps, breakage.
3. **Next priority:** Shield panel (per-page counts, Off for this site) vs
   multiple tabs vs media/background audio (Audio is King).

## 7. Next task (default if no other priority is given)

**Shield panel + Off for this site.** A bottom sheet from the Shield strip:
blocked count for the current page (from BLOCK events, per navigation, no
duplicates), the active lists with version, Gecko's tracker lists and
certificate data attributed separately, and a scoped, reversible "Off for
this site" (registrable domain via public-suffix rules; never lookalike
hosts; never global). Acceptance: fixture page shows the right count;
"Off for this site" lets `/ads/` through only on that site and the server
log proves it; turning it back on blocks again; private sessions unaffected.

## 8. Safety notes

- Never uninstall or clear app data without a human gate (the one-time debug
  clear was approved and is done). Connected tests always with
  `leaveApksInstalledAfterRun=true`.
- `Invoke-AppCase.ps1` sends a hardware Enter → the phone leaves touch mode;
  tap the screen to restore before touch-sensitive tests.
- Fixture mappings: only `adb reverse --remove tcp:8711` / `tcp:8712`.
  **None active now**; fixture server stopped.
- `dumpsys netstats` / `ps -A` output contains the owner's Wi-Fi name and
  other apps — use the byte/socket scripts, never paste raw output.
- Gecko `MOZ_LOG` files can contain API keys in URLs — local only.
