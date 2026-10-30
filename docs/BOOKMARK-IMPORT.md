# Bookmark HTML import — Slice 6b

Tools → Bookmarks → **Import…** opens Android’s document picker. Choose a UTF-8
Netscape bookmark HTML file (for example a browser’s bookmark export). Reading and
tokenization run off the UI thread. No bookmark changes during reading or preview.

The plain-text preview shows how many bookmarks/folders will be added and how many
duplicates, unsafe addresses, separate-network addresses and over-limit objects
will be skipped. It names new folders. **Import and save** adds the prepared set;
**Cancel**, Back, or dismissing the manager keeps existing bookmarks unchanged.
Picker/preview state is ephemeral across Activity recreation/process death; choose
the file again if interrupted. No URI grant is persisted.

## Rules and bounds

- Only HTTP(S) URLs accepted by the browser’s navigation rules are imported.
  Relative URLs, app/data/javascript schemes, `.onion` and `.i2p` inputs are
  skipped. Userinfo credentials are not retained. Nothing is submitted to search.
- This is a tokenizer, not an HTML renderer or XML parser. Scripts, styles,
  comments and raw-text sections are ignored. No script runs, entity declaration
  is expanded, bookmark opened, favicon fetched or resource downloaded.
- Attribute quoting/case, the five basic HTML escapes, `&nbsp;` and numeric entities
  are supported. Titles are bounded and control/bidi overrides removed. Folder
  names are cleaned using the existing rules.
- Nested folder paths become one level, joined with ` / ` and capped at 80 code
  points; the preview displays the resulting names. Same folder names merge ignoring
  case. Existing bookmark IDs, titles and folder assignments stay unchanged.
- Duplicate normalized addresses, including duplicates already in the store, are
  skipped. The final store is capped at 5,000 bookmarks and 200 folders; entries
  requiring a new folder after the folder limit are skipped rather than reassigned.
- Input: at most 32 MiB, strict UTF-8, Netscape doctype within the first 4 KiB;
  at most 100,000 tags, 16 KiB per tag, depth 64, and 2,000 distinct parsed folder
  labels. Unsupported/invalid/oversized input fails without changing the store.
  Reading has a 30-second cancellation/interrupt deadline; document providers
  ultimately control their file descriptors. Dismissal cancels the read job.

## Persistence and privacy

`BookmarkImport` produces a pure merge plan. `BookmarkStore.import()` rejects a
stale preview or a newer read-only schema. It serializes the complete intended
store, syncs a temporary file and atomically replaces `bookmarks.json` before
publishing the new in-memory lists. Write failure leaves the prior bookmark bytes
and lists intact. The existing schema-1 migration copy remains a separate recovery
step, retained once; it can be created even if the later import write fails.
BUG-089 stages and syncs that copy before its atomic rename. An unreadable existing
recovery copy is retained and blocks migration; it is never silently overwritten.

Parsing and file reading use a worker thread. The final durable commit uses the
existing synchronous bookmark-store writer; very large commits can briefly delay
the UI. No new dependency, host, permission, content provider or native bridge ships.
Import adds to the normal bookmark collection, also when that manager was opened
from a private tab; the preview discloses the normal-store destination.

## Verification and review fixes

JVM cases cover export round trips, nested folders, entities, unsafe markup,
separate networks, duplicates, malformed UTF-8, structural bounds, capacity and
hostile titles. Phone `BookmarkImportPhoneTest` covers cancel, confirmed persistence,
failed/stale/read-only writes, an in-process content document, and media continuity.
It never drives another app’s picker. The real picker round trip remains an owner
check. `verify_bookmark_import.py` checks one control navigation, zero imported
fixture navigations, no media reload, advancing playback and one deliberate Stop.

The Claude Code review found BUG-087 (fixture-name cleanup can remove owner entries)
and BUG-088 (many wrapping folder chips hide the bookmark list). The test listener
now sets aside both owner bookmark files using a recoverable, SHA-256-checked copy,
then restores exact bytes/absence after stopping further writes. Synthetic guard
tests cover collision, interruption and corruption; the owner’s profile is never
used for those fault injections. Folder chips now occupy one horizontal scrolling
row. See Bug Tracker and HANDOFF for current evidence and commits.
BUG-089 additionally makes migration recovery copies staged/verified and refuses
an unreadable existing copy without replacing the current bookmarks.
The androidTest-only `ProfileSafeRunner` performs isolation before invoking JUnit;
failure finishes instrumentation without starting any test, instead of relying on
a run-listener exception to stop execution. No runner/provider ships in release.
`tools/release/check_bookmark_guard_refusal.py --install --output logs/guard-NEW`
checks the refusal path using a separate synthetic cache directory; it does not
corrupt an owner recovery file. Five protected files/absence are compared around it.
It then runs a no-Activity lifecycle test with bookmark-only cleanup and verifies
the recovery copy is removed. BUG-090 updates the legacy staged fixture wrappers
to the registered runner and this narrow cleanup listener.

**2026-10-30 verified in debug:** full Pixel 9a run 215/215, 23/23 server audits,
restart 1/1 + audit; separate lifecycle 1/1 and pre-JUnit refusal PASS. Protected
profile unchanged. JVM 119/119, host 162/162, Shield checks, lint/build and merged
release audit PASS. Implementation `7e39958`; helper integration `8520d31`.

Run from the project root:

```powershell
.\gradlew.bat lintDebug testDebugUnitTest assembleDebug
python -m unittest discover -s tools\release -p "test_*.py"
python tools\release\run_phone_suite.py --output logs\phone-NEW
```

Personal release 0.1.6 has not been rebuilt for this slice. No release acceptance
or owner-confirmed sensory result is implied by these debug/fixture checks.
