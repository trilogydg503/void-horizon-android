# Horizon Shield Strict — Slice 7b preparation (owner gate)

Status 2026-10-29: **prepared, not implemented.** Strict needs a new bundled filter list.
CLAUDE.md/AGENTS.md require an owner licence/new-source decision before bundling one.
Slice 7a (**Use previous lists**, [FILTER-UPDATES.md](FILTER-UPDATES.md)) needed no
new source and is delivered.

## What desktop does (read-only reference, `C:\Void Horizon`)

- **Balanced** (default): EasyList + EasyPrivacy. **Strict**: those plus **Fanboy's
  Annoyance List** (social widgets, pop-ups, notification prompts, cookie banners).
- Both engines are prebuilt at startup; the mode is per profile; private windows use the
  normal profile's choice as it was when they opened. Changing mode never reloads pages.
- If the optional list fails its hash check, Balanced stays active and Strict is
  disabled with the reason. Cookie-banner hiding does not reject or accept consent.
- Filter-list controls: each list can be turned off, but at least one ads/tracker list
  always stays on; turning off the annoyance list makes Strict unavailable.

## The candidate list

| Field | Value |
| --- | --- |
| List | Fanboy's Annoyance List |
| Source | `https://easylist.to/easylist/fanboy-annoyance.txt` — the **same host** already approved for EasyList/EasyPrivacy updates |
| Licence | same EasyList repository licence: GPL-3.0-or-later OR CC BY-SA 3.0 (or later), at the user's option ([licence page](https://easylist.to/pages/licence.html)); attribution "The EasyList authors" |
| Copy measured | desktop's pinned copy, version 202610101929, commit `57a1db22…`, SHA-256 `3840a64f…48ad4`, 1,723,924 bytes |
| Update period | `! Expires: 4 days`, like EasyList |

No new host, permission or dependency. The in-app notices already carry the EasyList
licence; the new list would be added to `notices.json` with its own entry.

## Measured cost (PC, Node 24, shipping recipe; `tools/shield/measure-strict.mjs`)

| Engine | Network rules | Cosmetic rules | Serialized engine | Parse (median of 3) | Load (median of 7) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Balanced (today) | 110,185 | 24,430 | 5,537,093 B | 279 ms | 4 ms |
| Strict (+ Fanboy) | 114,392 | 69,133 | 7,638,441 B | 397 ms | 6 ms |
| Difference | +4,207 | +44,703 | +2,101,348 B (+38%) | +118 ms | +2 ms |

The Balanced row reproduces the committed `engine.bin` exactly, so the recipe matches.
Not yet measured: APK size delta, phone parse/load time and extension memory. Those need
an on-device build after the decision.

Command (offline):

```powershell
Push-Location tools\shield
node measure-strict.mjs "C:\Void Horizon\assets\filters\fanboy-annoyance.txt" 3840a64f4a2808218f3854f2b0a902d28ce70977f4a586cb6988f258f7648ad4 ..\..\logs\strict-measure.json
Pop-Location
```

## Proposed Android design (if approved)

- Bundle the list unmodified with provenance and hash (like EasyList), and prebuild a
  second `engine-strict.bin`. Switching is then one engine assignment, like an update:
  no reload, media keeps playing.
- Shield panel: **Balanced** / **Strict** for the normal profile, saved; private
  sessions keep protection with the normal profile's mode. Strict states plainly that it
  can hide useful widgets or break a site, and that cookie-banner hiding is not consent.
- Updates: the same validated, size-bounded path downloads the third list only while
  Strict is on; Use previous lists covers both engines.
- Filter-list on/off controls (Slice 7c) follow desktop's rules: at least one ads/tracker
  list stays on; a list that is off is neither used nor downloaded.
- Verification: a fixture annoyance marker blocked only in Strict (server log), cosmetic
  hiding on a fixture page, mode kept across restart, private-session behaviour, media
  continuity through a mode switch, and full suite + audits.

## Owner decision needed

Approve bundling **Fanboy's Annoyance List** (from `easylist.to`, dual GPL-3.0 / CC BY-SA
like EasyList) for an opt-in Strict mode, including its in-app updates from
`easylist.to`? Alternatives: defer Strict and do only the per-list on/off controls, or
name a different list (any other host needs its own approval).
