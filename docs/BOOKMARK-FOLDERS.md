# Bookmark folders and HTML export (desktop-parity Slice 6a)

## What you see

Tools → **Bookmarks** opens the manager.

- **New folder** asks for a name: 1 to 80 characters. Control and invisible formatting
  characters become spaces, and spacing is collapsed. Two folders cannot share a name, ignoring
  case. At most 200 folders. There is one level of folders, as on the desktop.
- Once a folder exists, chips switch the list between **All**, **Unfiled** and each folder.
  BUG-088 (2026-10-30, debug): the chips scroll horizontally in one row, so many
  folders cannot push the bookmark list out of view.
  In All, a bookmark in a folder shows `▸ folder name` under its address.
- With a folder selected, **Rename folder** and **Delete folder** appear. Deleting asks first
  and says how many bookmarks it holds. Those bookmarks move to **Unfiled**; no bookmark is
  deleted.
- ✎ on a bookmark opens **Edit bookmark**: the title and, once folders exist, the folder
  (Unfiled or one folder).
- **Export…** opens the Android file picker with `void-horizon-bookmarks.html`. The panel then
  says how many bookmarks were exported, or that the export failed. The file is standard
  Netscape bookmark HTML, which other browsers (including the desktop VOID HORIZON) import.
  The panel notes that the file contains your bookmark addresses and titles.

## Storage

[Slice 6b](BOOKMARK-IMPORT.md) adds previewed HTML import in debug. BUG-087 also
isolates the owner’s bookmark file and migration backup during instrumentation;
fixture cleanup no longer operates on the owner’s real bookmark collection.

`files/profile/bookmarks.json` stays app-private and excluded from backup.

- **Schema 1** (flat) is still written while there are no folders. A profile that never uses
  folders keeps exactly the file it had.
- **Schema 2** adds `folders` (`id`, `name`) and an optional `folder` on each bookmark. The
  first schema-2 write copies the schema-1 file to `bookmarks-v1-backup.json` once; later
  writes never replace that copy. Writes go to a temporary file, are synced, then atomically
  replace the old one.
- On load, a damaged folder record (no id, an unclean name, a duplicate name, past the limit)
  is dropped. A bookmark naming a missing folder becomes Unfiled. Loading alone never rewrites
  the file.
- An older app that reads a schema-2 file shows the bookmarks read-only (its existing
  "newer version" rule) and never overwrites it.

## Export rules

- Unfiled bookmarks first, then one `<H3>` section per folder (empty folders included); oldest
  bookmark first in each, with `ADD_DATE` in seconds.
- Folder names, titles and addresses are HTML-escaped (`& < > " '`). Nothing in the file runs
  or loads.
- Only ordinary web addresses are written (`.onion`/`.i2p`, `javascript:` and others are
  skipped, though the store never holds them).
- The file is built from the current lists and written off the UI thread to the document you
  chose. Mode `wt` truncates an older file of the same name. Over 32 MB, the export is refused
  before the picker opens.
- No network is involved. The destination and the content are never logged.

## Not included

HTML **import** is Slice 6b. Nested folders and drag-to-reorder are not planned.

## Verification

```powershell
.\gradlew.bat lintDebug testDebugUnitTest assembleDebug
python tools\release\run_phone_suite.py --output logs\phone-NEW --class-name com.voidhorizon.browser.BookmarkFoldersTest
```

- `BookmarkExportTest` (JVM, 5): exact HTML for Unfiled + folders + an empty folder;
  hostile titles cannot break the markup; unsafe or unknown-folder records; the 32 MB limit;
  folder name rules (control/bidi characters, 80 code points).
- `BookmarkFoldersTest` (phone, 4): schema 1 → 2 migration with the kept backup (made once,
  never replaced), persistence, rename, delete → Unfiled → schema 1 again; damaged folder
  records; the export writer replaces an older, longer file and fails cleanly on a bad
  destination; the manager UI creates a folder, refuses a duplicate name, moves a bookmark,
  filters by folder and deletes the folder. The UI test uses only its own fixture bookmark and
  folder, and removes any backup it created. The phone suite checks that the owner's
  `bookmarks.json` is byte-identical afterwards.
- Owner check: tap **Export…**, save to Downloads, and import the file into another browser.
  Driving the system file picker is not automated: it is another app, and saving would write
  outside the app's storage.

Results and dates: HANDOFF §4.
