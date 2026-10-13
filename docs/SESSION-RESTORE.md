# Normal session restore

The app saves the order, address, title and selected index of normal tabs in
`files/profile/session.json` (schema version 1). App backup and transfer rules
exclude this file with the rest of the profile. There is no new dependency,
network service or engine update in this slice.

`TabManager` reconstructs sessions already bound to Shield, then loads only the
selected page through the existing READY/explicit-choice gate. Other saved pages
keep their address/title and do not navigate until selected. Switching to a page
already loaded in the current process does not reload it. Closing a selected tab
activates its replacement if that page is still waiting to restore.

This is address restore: history, forms, scroll position, fullscreen, page
permissions and media state are not serialized. Nothing calls a media play API
on restore. Gecko's current default autoplay policy remains unchanged. The
phone fixture attempts audible and muted autoplay and reports both paused;
site-specific autoplay behavior is not a universal guarantee. Private sessions
are filtered from save snapshots; private-tab UI/isolation is still a later slice.

The store accepts at most 32 tabs and 1 MiB of UTF-8 JSON, and requires valid
selection and ordinary validated web addresses (blank tabs are allowed). Page
titles become bounded single-line text. It never treats saved text as search.
Unexpected private records and unsafe/damaged files are renamed aside for
recovery. If that rename fails, saving is disabled to protect the original.
Newer schemas are left untouched and do not restore automatically. All these
conditions have a visible browser notice.

One worker coalesces writes and fsyncs the staged file before atomic replacement
in the same directory. Navigation/title/tab changes and Activity backgrounding
queue snapshots without waiting on disk on the UI thread. A sudden kill/power
loss may retain the last completed snapshot. Failed writes leave that snapshot
intact; successful later writes clear the error. No profile or cookies are wiped.

## Verification

2026-10-12, Pixel 9a, Android 17 / SDK 37 (37.2), GeckoView
158.0.20261007201254, debug 0.1.0, Shield 0.4.1. JBR 25.0.3, Gradle 9.6.1,
AGP 9.4.1, Kotlin 2.4.21, Compose BOM 2026.09.00.

- Automated PASS: `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug
  :app:assembleDebugAndroidTest --console=plain`; 32 unit tests, lint
  0 errors / 7 warnings / 2 hints. No new lint findings.
- Device PASS (agent-observed): `SessionStoreTest`, 3/3: coalescing/order/selection,
  clean titles, corrupt/unsafe/private records kept, newer schema protected,
  failed write preserves last good file and later save recovers.
- Device PASS (agent-observed): regular `SessionRestoreTest` behavior checks:
  selected/lazy background load, no reload on tab switching, audible/muted
  autoplay paused, BUG-019 blank-tab download not persisted as a page,
  BUG-022 selected/background initial about:blank preserves saved address/title.
- Device PASS (agent-observed): full connected suite 48/48 (46 ordinary checks
  and two guarded process-death methods; dedicated phase runs exercise those
  methods separately). Panel/scriptlet/tabs/downloads/session server audits all
  PASS. Existing media switching/stop and fullscreen checks still PASS.
- Earlier failures retained: first full run 45/46 (popup tap not observed;
  isolated rerun passed, then painted-button readiness added as BUG-020);
  second 46/47 (initial selected about:blank erased saved address, BUG-022).
  Final 48/48 after fixes. BUG-021 validator regression failed before its fix;
  malformed/encoded bookmark records are now rejected, valid records retained.
- Device PASS (agent-observed): `Test-SessionRestore.ps1` invokes preparation
  and verification separately. Three tabs open, middle selected → Home → targeted
  `am kill` → main PID absent → fresh instrumentation/activity. Same order and
  selection; selected page arrives once, first background page arrives only
  after selection, third page never arrives; no media player or playback service.
  Both cold pages retain Shield: 0 `/ads/` or `/track/` arrivals, allowed content
  arrived. The harness restores its original saved tabs afterward.
- Device PASS (agent-observed): `Watch-UidSockets.ps1 -Package
  com.voidhorizon.browser.debug -Launch -Seconds 30`: one approved Mozilla
  endpoint, 0 unapproved. No fresh-profile wipe. Final debug APK:
  211,116,336 bytes (measured total unchanged).
- NOT RUN: owner-confirmed everyday restore behavior, real private UI/storage
  isolation, form/history restoration (outside this slice), power-loss durability.

Commits: `54ca204` (restore + BUG-019/022), `4cf0d9e` (BUG-021),
`f1df08a` (BUG-020 test readiness). Session end: own fixture tab closed through
the switcher; one blank tab saved, no playback service, screenshots inspected
in local `logs/restore-final-*.png`; project reverse mappings removed.

With the loopback fixture servers running and ports 8711/8712 mapped to the
selected USB phone, install debug and test APKs over the existing installation
using connected tests with `leaveApksInstalledAfterRun=true`. Then:

```powershell
$env:ANDROID_SERIAL = "<selected serial from adb devices -l>"
.\tools\fixtures\Test-SessionRestore.ps1
```

The harness requires the phone unlocked. Its cache backup
`cache/vh-restore-original.json` exists only while the test runs. A leftover
backup blocks a subsequent run; recover it before retrying. It uses targeted
`am kill` for the actual process-death assertion. `am force-stop` is used only
during final saved-file recovery, after test playback has stopped. It never
uninstalls, clears data, touches cookies, changes phone settings or removes
other projects' reverse mappings.

Regular server audit:

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\restore-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.SessionRestoreTest"
python tools\fixtures\verify_session_restore.py --since-file logs\restore-start.txt
```

Process-death methods are guarded in the regular suite and run only with the
harness's explicit phase argument. Do not enable that argument for the full suite.
Keep all raw logs/XML/screenshots local; they may contain device identifiers or
normal browsing state. Fixture mappings are 8711/8712 (8713 for the full suite).
