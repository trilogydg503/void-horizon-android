# Horizon Shield panel and site exceptions

Phase 1 slice, verified 2026-10-12 on Pixel 9a, Android 17 / SDK 37,
GeckoView 158.0.20261007201254. App 0.1.0-debug, built-in Shield 0.3.4.

## Behavior

- Shield details opens a scrolling bottom sheet with the observed site mode,
  request count and actual bundled EasyList/EasyPrivacy versions. Gecko's
  tracker lists, URL decoration rules and certificate revocation data are
  attributed separately. Safe Browsing remains off; no new remote sources.
- Balanced is the bundled baseline. Turn off/on is an explicit normal-site
  choice; private sessions do not inherit normal exceptions. List updates
  (FILTER-UPDATES.md), **Use previous lists** (Slice 7a) and the **Protection level**
  choice Balanced/Strict (Slice 7b, SHIELD-STRICT.md) are delivered. Nothing reloads
  automatically or touches playback.
- Site keys use `tldts-experimental` 7.4.18 (MIT, already shipped; now a pinned
  direct dependency), with private PSL suffixes enabled. `sub.example.co.uk`
  belongs to `example.co.uk`; `one.github.io` and `two.github.io` are separate.
  Lookalikes never match by substring. IDNA/trailing dots are normalized;
  IP/localhost use exact-host fallback. Unknown suffixes use the library's
  standard last-label fallback; do not represent this as a current DNS registry.
- Choices are in app-private `shield-sites-v1` preferences, excluded from
  backup with the rest of the browser. Canonical validated preferences arrive
  before Shield READY and before the first navigation. Invalid settings fail
  initialization visibly; they do not silently activate empty protection.
- Mode changes affect future request decisions and cosmetic queries. Previously
  hidden elements and loaded resources remain as they are until the user
  explicitly reloads. Gecko's separate protections remain unchanged.

## Counters and limits

The count is observed request cancellations/redirect decisions for a document,
not “ads removed”, unique URLs or a security score. A main-frame request starts
a new generation; its redirect hops stay in that generation. Repeated reports
with the same `requestId` count once. Gecko can retry a resource using a **new**
ID, which is a separate cancelled attempt and is counted. Network-new loads and
reloads reset it; same-origin SPA/fragment URL changes preserve it. Cosmetic
hiding and Gecko engine blocks are excluded.

Deduplication retains at most 4,096 IDs per document; overflow is visibly capped
as `4096+`. At most 128 page records and 512 site exceptions are held. Counts
are ephemeral and do not persist across process restart. Unassociated requests
(e.g. a worker with `tabId=-1`) keep filtering but are not attributed to a page
or bypassed through a site exception. BFCache/history restoration without a
network request and renderer-death paths need broader lifecycle verification;
only the exact session-replacement routine was exercised here. Private tabs
are not a shipped UI feature yet; the synthetic private session proves this
exception boundary, not full private storage isolation.

## Boundaries

`shield/ShieldController.kt` handles preferences, session bindings and trusted
control messages; `ui/ShieldPanel.kt` renders the sheet. The bundled background
extension owns PSL matching, exceptions and request-ID counts (`site-policy.js`).
The blocking listener is registered synchronously and awaits engine/config
initialization. UI commands include the specific tab ID, generation and site.
missing control initialization rejects after 15 seconds (BUG-013). The app's
navigation gate stays closed until retry or an explicit unprotected choice.
Stale or private commands are refused. The UI displays pending status while
its visible URL and the background snapshot disagree.

The Gecko-only `nativeMessagingFromContent` permission enables a **read-only**
top-frame BIND message. The delegate validates extension ID, environment,
actual GeckoSession, top-level frame, URL and private setting. It cannot set
policy or invoke native functionality. A fresh background snapshot after BIND
handles early private count events without storing unbound private URLs.
Normal controls travel only through the validated bundled-background port.
There is no page event bridge, arbitrary native command or web-accessible
message endpoint. Private snapshots are dropped after unbinding, and private
BLOCK URLs are not logged. Temporary diagnostic metadata was removed.

Primary references: [GeckoView messaging permissions and session senders](https://firefox-source-docs.mozilla.org/mobile/android/geckoview/consumer/web-extensions.html),
[request events and repeated request IDs](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/webRequest/onBeforeRequest),
[browser-owned tab URL updates](https://developer.mozilla.org/en-US/docs/Mozilla/Add-ons/WebExtensions/API/tabs/onUpdated),
[PSL library and private suffix option](https://github.com/remusao/tldts).

## Verification

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1`, JBR Java, wrapper | automated PASS: Gecko current; JDK 25.0.3; Gradle 9.6.1, unchanged pinned toolchain |
| `gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS: units 17/17, lint 0 errors (7 warnings, 2 hints), debug APK 211,038,410 bytes |
| `npm test` in `tools/shield` | automated PASS: 11 filter tests + 5 policy tests (PSL, private/lookalike boundaries, stale generations, bounded counts, SPA) |
| Rebuild all six Shield assets; compare SHA-256 | automated PASS: identical, engine.bin and list metadata unchanged |
| `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed): 18/18 normal startup/regression checks |
| Same command with `-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ShieldStartupFailureTest -Pandroid.testInstrumentationRunnerArguments.vhControlFault=true` | device PASS (agent-observed): isolated fault 1/1; 0 fixture arrivals before choice, all three targets plus allowed image after choice |
| `verify_shield_panel.py --since-file logs/panel-final-start.txt` | device PASS (agent-observed): all six cases below; allowed image arrived in every case |
| Normal On / other IP site / On restored / private / SPA | 0 ad/track arrivals for each; three target types attempted, real cancellations observed |
| Normal Off | All 3 target types reached the server; allowed image arrived |
| Manual On → Off → restart → On | device PASS (agent-observed): 0/3/0 target arrivals; hidden/visible/hidden cosmetic reports; saved Off honored on first page after restart |
| Panel screenshot at current phone font scale | device PASS (agent-observed): controls/list versions readable, sheet scrolls; `logs/shield-panel.png` local only |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed): one approved Mozilla endpoint, 0 unapproved; no profile wipe/fresh-profile rerun |
| User-started audible media while changing Shield | NOT RUN: no sound/playback claim; no automatic reload implemented |
| Full private storage isolation, BFCache/renderer death | NOT RUN in this slice |

Reproduce via README with loopback ports 8711/8712/8713 and targeted reverse
mappings. `shield_panel_server.py` adds a genuine localhost-vs-IP site case;
the original third-party server log is the prevention evidence. Final audit is
time-bounded to avoid mixing failed/earlier runs. Owner profile data is retained.

Failures retained: missing content permission (BUG-010) initially caused all
three panel tests to time out; fixed with validated permission and version bump.
Early private binding/count ordering was hardened (BUG-011). Test-only fixed
count=3 assumptions were corrected after observing separate request-ID retries;
UI assertions now check observed counts, not invented unique-resource totals.
Session replacement and PSL flag misuse were fixed (BUG-008/009), then the SPA
URL mismatch (BUG-012). The final full suite passed after these corrections.
