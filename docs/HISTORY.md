# History

Local history of normal browsing (Phase 2). No new dependency, permission,
engine pref or network traffic.

## What is recorded

GeckoView reports visits through `GeckoSession.HistoryDelegate.onVisited(url,
lastVisitedURL, flags)`. `BrowserTab` forwards a visit to `HistoryStore` only
when it comes from the tab's current, open, **non-private** session and
`HistoryRules.recordable(flags)` holds:

| Engine report | Recorded |
| --- | --- |
| `VISIT_TOP_LEVEL` (incl. temporary/permanent redirect *targets*) | yes |
| no `VISIT_TOP_LEVEL` (iframes/subframes) | no |
| `VISIT_REDIRECT_SOURCE`, `VISIT_REDIRECT_SOURCE_PERMANENT` (a hop that led elsewhere) | no |
| `VISIT_UNRECOVERABLE_ERROR` | no |
| failed loads (BUG-015 notice), downloads | never reported as visits |
| same-document URL changes (`history.pushState`) | yes (Gecko reports them) |

The address must pass the bookmark address rule (ordinary http/https, no
`.onion`/`.i2p`, bounded). The title comes later from `onTitleChange` and only
names an entry that already exists; a blank title never erases one. Titles are
one line, without control or bidi override/isolate characters, at most 300
characters. `getVisited` is not implemented, so pages cannot probe history
through `:visited` styling.

Session restore reloads the selected tab on launch; that real load counts as a
visit (it moves the entry to the top). Background restored tabs load, and are
recorded, only when selected.

## Storage

`files/profile/history.json`, schema version 1, excluded from cloud backup and
device transfer with the rest of the app data. One entry per address (repeat
visits update its time and count), newest first, at most 5,000 entries and
4 MiB; the oldest entries are dropped first. One worker coalesces writes,
fsyncs the staged file and replaces it atomically; the UI never waits for disk.

Loading refuses hostile records one by one (bad/separate-network/app-scheme
addresses, missing or oversized ids, negative times; future times are clamped
to now; visit counts bounded) and keeps the newest record per address. A file
that cannot be parsed, or is over 4 MiB, is renamed aside
(`history-unreadable-<uuid>.json`) and history starts fresh; if it cannot be
renamed, history stays off. A file from a newer schema is left untouched and
nothing is recorded. **Clear history** (confirmed) empties the list, rewrites
the file and deletes kept-aside copies. Deleting an entry removes only that
entry.

The file is read on the main thread when the app first starts (bounded at
4 MiB, as bookmarks and session restore do).

## Tests

- `HistoryRulesTest` (JVM): visit flags, address rule, title cleaning,
  move-to-top/count, count and size bounds, newest-per-address on load.
- `HistoryStoreTest` (phone, private cache directory): persistence, title rules,
  delete-one, hostile records, 5,100-entry file loads bounded, damaged and
  oversized files kept aside then purged by Clear, newer schema untouched.
- `HistoryTest` (phone, real app): page, allowed redirect (hop not recorded),
  iframe not recorded, hostile title cleaned, refused connection and download
  not recorded, written to disk; `pushState` recorded; panel search,
  delete-only-the-chosen-entry, Clear → Cancel keeps everything, open, open in
  new tab. Fixture: `tools/fixtures/history_fixtures.py` (`/history/` on 8711).
- `HistoryClearTest` (phone): confirmed Clear through the real panel on a
  throwaway store; never on the owner's history.
- Tests run in the owner's real profile. `FixtureHistoryCleanup` (a test-run
  listener registered in `app/build.gradle.kts`) removes, at the end of every
  run, only entries visited during that run on test-only addresses (localhost,
  127.0.0.1, a.example.com, the search test's fixed DuckDuckGo query). A run
  killed midway can leave fixture entries; delete them in the panel.

## Verification (2026-10-13)

Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, debug 0.1.0.

- automated PASS: lint 0 errors (7 known warnings), 38 unit tests, debug and
  test APK builds; patch scripts `history.py`, `history-clear-plural.py` run
  and rerun ("Already applied").
- device PASS (agent-observed): full `connectedDebugAndroidTest` 59/59; panel,
  scriptlet, tabs, downloads and session-restore server audits PASS; owner's
  history file had 0 fixture entries after each run.
- FAIL then PASS: the first `HistoryTest` run right after installing the new
  APK failed once in the panel test at its first UI query ("No compose
  hierarchies found"; phone unlocked and awake). The test passed alone and in
  three further class runs, and in the full suite. Cause not established.
- device PASS (agent-observed): fixture page visited by hand → Home → `am kill`
  → reopen → History lists it (`logs/history-after-kill.png`, local); ✕ deleted
  only the chosen entry; empty state with Clear disabled
  (`logs/history-empty.png`).
- device PASS (agent-observed): `Watch-UidSockets.ps1 -Seconds 30`: 1 approved
  Mozilla endpoint, 0 unapproved.
- owner-confirmed: PENDING — everyday use.

**Known gap — BUG-024 (Investigating):** in one app session a YouTube watch-page
visit (and probably an example.com visit) was not recorded; in later sessions
every HTTPS visit tried was recorded, across site/process switches. Cause not
established; see Bug Tracker.
