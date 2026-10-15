# Private tabs

Open the tab switcher and tap **New private tab**. The browser and switcher mark
private tabs explicitly. **New tab** creates a normal tab. Pages opened by a private
page stay private, including popups; opening a bookmark or history entry in a new
tab follows the current tab's mode. Adding/removing bookmarks from a private page
is disabled in this slice.

Each private tab uses GeckoView's native `usePrivateMode(true)` from creation,
including recovery after an engine failure. Shield binds before the session opens;
its runtime-wide filter and the first-navigation readiness gate apply. Normal site
exceptions do not exempt private browsing; private site-mode changes remain unavailable.

**HTTP exceptions (2026-10-15, BUG-050):** the normal-tab HTTP action is not
available in private tabs. Gecko deliberately shares that engine permission across
private/container contexts. The built-in request listener therefore upgrades every
ordinary private `http://` request to `https://` and cancels `ws://`, independently
of filter readiness and site-Off choices; native navigation refuses private `http://`
whenever Shield is not active (BUG-052: `http://` links to HTTPS sites still open).
Secure HTTPS/WSS and existing loopback fixtures are unaffected.
Transport denials are not ad-filter counters, and no private request details are
logged. Private cookies/storage still use the existing native private mode; no
normal data is cleared. See [`HTTP-EXCEPTIONS.md`](HTTP-EXCEPTIONS.md).

Private tabs share a temporary private cookie/site-storage context, separate from
normal browsing. Closing the last private tab ends that context. No normal cookies
or storage are cleared. Addresses, titles and private selection are excluded from
`session.json` and History. Closing the last normal tab while private tabs remain
saves a blank normal session so a closed normal page cannot return on restart.
Private tabs never restore after process death.

While any private tab is open, the app sets its own `FLAG_SECURE`: screenshots,
screen recording and task previews are hidden, even when viewing a normal tab.
Closing the last private tab removes that flag. Accessibility remains available.
Gecko DNS/HTTP file logging is disabled in debug and release builds; prior
project-generated `files/gecko/net.log*` files are removed on engine startup.
Self-traffic checks use per-UID socket sampling instead. Shield never logs private
blocked URLs or saves private exception choices.

Private media keeps the existing engine playback architecture and controls, but
the Android media card uses **Playing in a private tab**, with no page title/artist.
Closing its tab releases media controls, notification, service and session. Late
media/window callbacks from a closed/replaced session cannot reopen it. Recovery
closes the replaced session (BUG-030); recovery of the sole private tab therefore
starts a new private storage context. Other still-open private tabs retain theirs.

This is local privacy, not anonymity. Sites, the network and submitted searches
still receive requests. Downloads explicitly saved by the user remain in Download;
closing a private tab does not delete them. Their names show only in private tabs,
and closing the last private tab forgets them and declines an unanswered private
download prompt (BUG-047; `PrivateDownloadsTest`). Backgrounding retains live private
tabs until closed or the process exits. No new permissions, dependencies, engine
prefs or external endpoints were added.

## Verification

Use the installed SDK's adb, select one authorized USB phone, and keep it unlocked.
Start `shield_fixture_server.py` (loopback 8711/8712) and `shield_panel_server.py`
(8713); map only those three ports as described in README.

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 logs\private-full-start.txt
.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" --console=plain
python tools\fixtures\verify_private_tabs.py --since-file logs\private-full-start.txt
.\tools\fixtures\Test-PrivateTabs.ps1
```

Check each exit status before dependent commands. Connected tests preserve the
owner's saved normal tabs through the existing single run listener. The process-death
harness opens its own private fixture through focused browser controls, backgrounds
the real non-instrumented app, targets only it with `am kill`, checks the main PID
is gone, and verifies restart with `PrivateTabsTest#verifyPrivateProcessDeath`.
It never clears data, uninstalls, changes settings, or logs real cookies. The
server logs only the exact synthetic test cookie; the auditor checks that cookie
against the page's localStorage report, zero blocked arrivals and allowed controls.

Results (2026-10-13, Pixel 9a / Android 17 SDK 37 / GeckoView 158.0.20261007201254):

- **automated PASS:** lint 0 errors / 7 existing warnings / 2 hints; 44/44 units;
  debug and test APKs built. Node Shield tests 31/31. All four Python patches
  rerun as verified idempotent no-ops. Debug APK 211,127,995 bytes.
- **device PASS (agent-observed):** full suite 72/72 and all seven server audits.
  Private cookie/storage separation, normal cookie retained, shared private state,
  cleanup on last close (immediate reopen), private popup protected, no private
  History/session records, secure window flag set/cleared, no Gecko network log files,
  private media metadata generic and close releases its service/controls.
- **device PASS (agent-observed):** `Test-PrivateTabs.ps1`: private storage set in
  the real non-instrumented app; background `am kill` removes its main PID; restart
  verifier 1/1, no private tabs or media and no prior private cookie/localStorage.
  Server audit: 0 blocked arrivals, allowed controls received in both stages.
- **device PASS (agent-observed):** 30-second `Watch-UidSockets.ps1 -Launch`:
  one approved Mozilla endpoint, zero unapproved. One post-launch PSS sample:
  819,685 KB (800 MB) across six processes; this is not a private-tab memory benchmark.
- **FAIL before fix:** BUG-030 recovery retained its previous session; regression
  passes after close-before-replace. An initial test assertion used isOpen off the
  UI thread; corrected before establishing the product failure. The earlier
  prepare-method stub was removed after the full suite; final test APK contains
  71 methods, with the process-death verifier exercised separately.

Actual renderer death, rotation/split-screen private-tab use and owner-confirmed
audible private playback remain separate checks.
