# Downloads

The browser saves Gecko's original response stream after an explicit Download
confirmation. It never re-fetches the URL, copies cookies into a second client,
or bypasses Horizon Shield. On Android 10+, files go to MediaStore Download;
Android 8–9 uses the app's external Download folder without a storage permission.

## Ask where to save each file (Slice 10b, 2026-10-31)

A switch at the top of **Downloads**, **off by default** (desktop parity). Off: unchanged,
files go to Download. On:

- **Download** in the confirmation no longer starts a transfer. Android's own save-as picker
  (`ACTION_CREATE_DOCUMENT`, `CATEGORY_OPENABLE`) opens once, with the cleaned name and type
  (unknown type → `application/octet-stream`). The choice lives in `DownloadController`
  (`SaveAsGate`), so rotation neither loses nor repeats it.
- **A picked place** receives Gecko's response exactly like the Download path: progress,
  Cancel, and a cancelled or failed transfer deletes the partial document. Replacing an existing
  file opens it with `"wt"` (truncate). The status says "Saved where you chose"; the list keeps
  the picked name without Open/Delete, because the app keeps no lasting permission for that
  document ("Saved outside Download").
- **Cancel in the picker** saves nothing, closes the response and lists nothing.
- **Time limit:** 5 minutes. Then the response is closed and the download is listed as
  cancelled. While the picker is open the response is unread; GeckoView suspends the channel
  until the app reads, so it stays held (phone evidence below), not buffered without bound.
- **Late answers:** if the picker answers after the limit, or after the last private tab
  closed, the empty document it created is deleted.
- **Private tabs** follow the switch. Nothing about the choice is stored; a private download
  is never listed or journaled. Android's picker may itself reopen in the folder you used last,
  which is the system's own memory.
- No persistent folder (SAF tree) is kept; that would need an owner decision.

Phone evidence (`SaveAsDownloadsTest`, audit `verify_save_as.py`, fixture
`/download/held.bin`: 16 MiB paced over ~19 s, the server logs how each transfer ended). The
debug seam `pickerForTesting` takes the request instead of the system picker, and the test answers
with a Downloads document it created itself. A picked place gets every byte ("complete");
picker Cancel, the time limit and closing the last private tab end the transfer early
("aborted"). The time-limit test waits 25 s and the server had sent only 7.7 MB of 16 MiB,
so the unread response was held. Every phone-test run starts with the switch off and restores
the owner's choice at the end (`OwnerDownloadSettingGuard`, recovery copy in
`no_backup/vh-owner-download-setting.txt`). The real picker round trip is an owner check.

## List and controls

**Downloads**, beside Find, shows active normal downloads with Cancel, followed
by the 100 most recently finished normal transfers (name, bytes received, start
time, Saved / Failed / Cancelled). The app retains at most 20 active/queued
transfers and refuses further offers until a slot frees. Closing the list does
not cancel downloads, navigate tabs, or change media playback.

- **Open**: after a tap, prepare `ACTION_VIEW` for the exact saved MediaStore
  content URI and its MIME type, with a temporary read grant only. Android picks
  a viewer. No file opens automatically; APKs and other recognized program files
  have no Open control and are refused again by the action handler.
- **Remove entry**: forget only that record; keep the file.
- **Delete file**: name the file in a confirmation dialog first; delete only the
  exact still-owned MediaStore row, then remove its record. Cancel keeps both.
- Missing, changed or inaccessible files, a changed MediaStore database version,
  or an unavailable viewer produce a visible local message. Remove entry remains
  available. No re-download, storage-permission prompt or broad folder scan occurs.

Open/Delete file require Android 10+. On Android 8–9 the list still persists,
but files in the app's external folder have no external-viewer/delete action in
this slice. This avoids exposing `file://` URIs or requesting broad storage access.
The older-Android path has not been exercised on the owner's Pixel 9a.

## Storage and file ownership

`download/DownloadLedger` stores schema v1 at `files/profile/downloads.json`,
excluded by the existing cloud-backup and device-transfer rules. The list is
bounded to 100 records and 256 KiB. Writes run on one worker, fsync a temporary
file, and atomically replace the journal. Invalid/unreadable input is kept aside;
if that fails, saving stops. Newer schemas are left untouched and read-only.
Storage problems are shown in the panel; saved files remain unaffected.

The journal stores no source URL, site, cookies or private-download metadata.
It records only terminal transfers; an active transfer interrupted by process
death is not resumed or restored into the list. Private transfers keep the
existing transient confirmation/status card, and their explicitly saved files
remain on disk. Earlier downloads are not retroactively indexed.

Private download names belong to the private session (BUG-047): the status card
shows a private transfer only while a private tab is selected, and a normal one
only in normal tabs. When the last private tab closes, a pending private offer
is declined (nothing saved), finished private items are forgotten, and a still
running private transfer continues — its Cancel control appears in any private
tab until it ends — and is then forgotten. The saved file stays in Download.

`download/DownloadFiles` reconstructs a MediaStore URI from a validated numeric
ID, never a URI supplied in the journal or by a page. Every file action queries
that single row and checks package ownership, actual name, byte size, creation
time, pending state and MediaStore database version. Opening also checks the
current name/MIME for program types. A stale/reassigned ID cannot silently act
on a different file under these checks. Queries/actions run off the UI thread.
No new dependency, permission, service, network source or endpoint is introduced.

The most recent transient status card's Dismiss button hides that card; it does
not remove the journal record. Trimming old journal records never deletes files.

## Verification

2026-10-14, Pixel 9a / Android 17 SDK 37, GeckoView
158.0.20261007201254, JBR 25.0.3, Gradle 9.6.1:

- **automated PASS**: baseline and implementation `:app:lintDebug
  :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
  --console=plain`; 57 JVM units; 0 lint errors, 7 existing warnings and 2 hints.
- First `DownloadManagerTest` phone run: **FAIL**, 6/7. Cancellation exposed
  BUG-040 (duplicate lazy-list key during active-to-completed transition), fixed
  with immutable section snapshots and distinct lifecycle keys. See Bug Tracker.
- **device PASS (agent-observed)**: focused corrected run 7/7; full suite 106/106,
  then final 108/108 including the full-journal guard and failed-stream regressions.
  All 12 server audits PASS after both full runs; the eight manager download cases
  each arrived exactly once. Saved-session and download-journal hashes unchanged;
  recoverable guard backup removed after the run. Local evidence:
  `logs/manager-focused2/`, `logs/manager-full1/`, `logs/manager-final/`.
- The normal list screenshot was pulled and inspected: name, size, time and all
  three file controls are readable on the phone's current font scale.
- External viewer/chooser UI is **NOT RUN** by the agent: tests inspect the
  prepared `ACTION_VIEW` callback without interacting with another app. The owner
  can optionally check Open with an ordinary text/image/PDF download.

Fixture servers and targeted mappings 8711–8715 must be active for the full suite.
With one selected authorized phone and `ANDROID_SERIAL` set:

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\downloads-list-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.DownloadManagerTest"
python tools\fixtures\verify_download_manager.py --since-file logs\downloads-list-start.txt
```

Stop on a failing exit status. Test cleanup tracks exact newly created item IDs
and their returned URIs (BUG-039); it never deletes filename-prefix matches.
BUG-038 retains active transfers when trimming completed transient cards. The
manager tests cover those regressions, journal recovery/bounds/newer schemas,
  reload, private exclusion, executable blocking, stale/missing file identity,
Remove preserving bytes, confirmed Delete, and Cancel retaining its outcome.

The one run listener also snapshots the owner's exact download journal before
tests (BUG-041). At run end it stops/drains writes and restores the original bytes,
including an originally absent file. This prevents fixture downloads from evicting
older owner records at the 100-record cap. An interrupted run's snapshot remains
in `no_backup/vh-owner-downloads.bin` for the next completed run to recover (moved out of
the purgeable cache by BUG-091).

Background-safe/resumable transfers remain a later slice: keep the app open
for long downloads. This slice adds no foreground download service.

Primary references checked for this slice:
[MediaStore storage and ownership](https://developer.android.com/training/data-storage/shared/media),
[media columns](https://developer.android.com/reference/android/provider/MediaStore.MediaColumns),
[ACTION_VIEW](https://developer.android.com/reference/android/content/Intent#ACTION_VIEW).
