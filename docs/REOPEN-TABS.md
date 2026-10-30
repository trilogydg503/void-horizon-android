# Reopen closed tabs — Slice 4

The tab switcher has **Undo close · reopen last tab**, and **Recently closed**
for choosing an older address. **Clear recently closed** empties that list.
Both controls live in the scrollable tab sheet, including in short windows.

Only the last 25 normal web addresses are retained, newest first, including
duplicates. Empty/generated/local-scheme, separate-network and credential-bearing
addresses are excluded. Private closes add nothing; the normal list cannot be
viewed or consumed from a private tab.

Entries contain only URLs and live only in this process. Restarting the process
loses the list. Existing normal session restoration is separate: an address
explicitly reopened becomes an ordinary open normal tab and may be session-saved.
Clearing browsing History and clearing this undo list are separate controls.

Reopen creates a fresh normal Gecko session and loads its URL through the usual
Shield readiness gate. It does not restore navigation stacks, POST requests,
forms, scroll position, permissions or playback. User-started playback in other
tabs continues. At the tab limit the action is disabled and its entry is kept.

Implementation: `ClosedTabRules`, `TabManager`, `TabsPanel`; patch scripts
`slice4-reopen-tabs.py` (including the scrollable sheet). No new dependency,
permission, endpoint or profile schema. Tests clear their process-local undo
entries before the profile guard completes, so fixture addresses do not remain.

Verification uses `ReopenTabsTest`, the existing 8711/8712 Shield fixture and
8724 context fixture (`reopen_fixtures.py`). `verify_reopen_tabs.py` requires two
protected cold document loads, no blocked arrivals and the media/form sequence
`blocked initial → playing changed → blocked initial`. Results are in HANDOFF.
