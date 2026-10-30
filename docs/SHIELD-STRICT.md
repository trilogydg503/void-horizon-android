# Horizon Shield Strict — Slice 7b

Status 2026-10-29: **delivered in the debug app**, then in personal release 0.1.5 (see
[PERSONAL-APK.md](PERSONAL-APK.md)). Owner approval 2026-10-29: "approved, bundle Fanboy's
list for Strict". Slice 7a (**Use previous lists**) is in [FILTER-UPDATES.md](FILTER-UPDATES.md).

## What it does

- **Shield panel → Protection level:** **Balanced** (default: EasyList + EasyPrivacy +
  the uBlock YouTube rules) or **Strict** (those plus **Fanboy's Annoyance List**: social
  widgets, pop-ups, notification prompts, cookie banners). The status strip says
  **Horizon Shield is on · Strict**; the site line names the Strict lists.
- **One level for every tab**, private tabs included (one Shield engine serves all tabs).
  It can be changed only from a normal tab, and is saved with the normal Shield
  preferences (`shield-sites-v1`, key `strict`) once Shield has applied it.
- **Before the first page:** the saved level travels in `INIT`; the background picks the
  selected engine before `READY`, which gates the first navigation. With Slice 7c,
  no engine containing a disabled list is first activated.
- **Changing it** swaps the engine in one assignment, like a list update: no reload, tabs
  and media untouched. Use **Reload** to apply it to an already loaded page.
- **If Strict cannot start** (missing/damaged engine), Balanced stays active, the panel
  says so and the saved Strict choice is kept for the next start. Protection is never off.
- **Cookie banners:** Strict hides them; it never clicks, accepts or rejects consent.
- **Updates:** each level has its own plan and stored slots (`updates.v1.<channel>` and
  `….strict`). Fanboy's list is downloaded from `easylist.to` only while Strict is on;
  Balanced updates never fetch it. **Use previous lists** works within the active level.
- Fanboy's list has no scriptlets (`+js`), so Strict adds only network and element-hiding
  rules. [Slice 7c](SHIELD-LIST-SELECTION.md) adds per-list on/off switches in debug.
  Disabling Fanboy makes Strict unavailable and returns an active Strict level to Balanced.

## Bundled list

| Field | Value |
| --- | --- |
| List | Fanboy's Annoyance List, version 202610300055, commit `c30bba30…` |
| File | `tools/shield/lists/fanboy-annoyance.txt`, SHA-256 `b94fa783…5b19`, pinned in `lists/SOURCES.json` (`"mode": "strict"`) |
| Source | `https://easylist.to/easylist/fanboy-annoyance.txt` (the already-approved host) |
| Licence | GPL-3.0-or-later OR CC BY-SA 3.0 (or later), at the user's option; attribution "The EasyList authors"; listed in Licences & notices |

Refresh only this list: `.\tools\shield\update-lists.ps1 -Only fanboy-annoyance.txt`, then
`npm run build` and `npm test` in `tools\shield`.

## Engines (shipping recipe)

| Engine | Network rules | Cosmetic rules | Serialized |
| --- | ---: | ---: | ---: |
| Balanced `engine.bin` (unchanged) | 110,185 | 24,430 | 5,537,093 B |
| Strict `engine-strict.bin` | 114,395 | 69,238 | 7,644,693 B |

PC parse/load comparison before bundling (desktop's older pinned copy):
`tools/shield/measure-strict.mjs`. Phone APK size and memory for the release are in
[PERSONAL-APK.md](PERSONAL-APK.md).

## Verification

- `npm test`: Strict parity for main and debug (`engine-strict.bin` = recipe of
  EasyList + EasyPrivacy + Fanboy + uBO inputs, canaries pass); the fixture marker
  `/strict/1-popupally-pro-code.js/` is blocked by Strict only, the fixture ad by both.
- Phone `StrictModeTest`: panel → Strict blocks the marker (server log), saved, kept by
  the Strict startup chooser, back to Balanced lets it through; Strict updates fetch
  Fanboy's list and keep their own slots; Use previous lists stays within Strict; media
  keeps playing through both level changes. `verify_filter_updates.py` checks the
  `es=` markers and that Fanboy's list is fetched only by the Strict update scenario.
- Restart (two instrumentation runs, `vhStrictRestartStage=prepare|verify`): the new
  process's first `READY` used the Strict engine. Results: HANDOFF §4.

Owner-only: how Strict looks on real sites (hidden banners/widgets, breakage) — loopback
pages cannot show EasyList-family cosmetics (`$generichide` for localhost).
