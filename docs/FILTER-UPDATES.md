# Horizon Shield — in-app filter list updates

Delivered 2026-10-14 (Shield 0.5.0). Owner decision the same day: `easylist.to`
is an approved host; checks run **automatically while the app is open** when the
lists are older than their update period, plus **Check for updates** in the
Shield panel; **Automatic updates** (default on) can be switched off.

## What is updated

Slice 7c (debug app): [per-list controls](SHIELD-LIST-SELECTION.md) restrict both
the active engine and its downloads to enabled lists. Each enabled combination
and level has its own update/rollback slots. The uBO subset always stays included.

| List | Source | Updated in the app |
| --- | --- | --- |
| EasyList | `https://easylist.to/easylist/easylist.txt` | yes |
| EasyPrivacy | `https://easylist.to/easylist/easyprivacy.txt` | yes |
| Fanboy's Annoyance List (Strict only, 2026-10-29) | `https://easylist.to/easylist/fanboy-annoyance.txt` | yes, only while Strict is on ([SHIELD-STRICT.md](SHIELD-STRICT.md)) |
| uBlock filters (Balanced and Strict, 2026-12-01, Shield 0.6.0) | `https://ublockorigin.github.io/uAssets/filters/filters.min.txt` | yes; always part of the set (no switch yet) |
| uBlock filters (YouTube subset) + uBO resources | pinned in the build (`tools/shield/update-ubo.ps1`) | no — ships with each app build |
| Debug fixture rules | `tools/shield/lists/debug-fixture-test.txt` | no — debug builds only |

The sources come only from the bundled `engine-info.json` (`update.sources`);
nothing a page or a list says can add a URL. Debug builds also list a
test-only channel (`update.fixtureSources`, `http://localhost:8714/…`).
Release builds have none, and the background refuses that channel there.

## Network behaviour (what the owner approved)

- One host, `easylist.to` (Cloudflare CDN), HTTPS. Measured 2026-10-14: no
  redirects, gzip about 0.76 MB + 0.45 MB. The fetch runs in the Shield
  background through Gecko's network stack with `credentials: "omit"`,
  `referrerPolicy: "no-referrer"`, `cache: "no-store"` and `redirect: "error"`.
  The fixture server confirms no Cookie or Referer header (32 requests).
  The server sees the IP address and Gecko's normal User-Agent.
- **When:** at Shield startup and whenever the app comes to the foreground, if
  `now − max(last completed check, oldest list version time) ≥ period`. The
  period comes from the lists' `! Expires:` header (EasyList: 4 days), clamped
  to 1–7 days. Failed automatic checks back off 15 min → 1 h → 6 h → daily.
  A check completed before the app's last update does not count (BUG-104): a new rule set rejects
  the stored download and falls back to the bundled lists, so the first launch checks if the active
  lists are at least one period old. **Use previous lists** chosen since that update keeps the
  normal schedule, so the choice holds.
  There are no background jobs, wake locks or foreground services; nothing
  runs while the app is closed. Instrumented test runs suspend automatic checks.
- Second host since 2026-12-01 (owner request, desktop BUG-143 parity): `ublockorigin.github.io`
  (GitHub Pages) for uBlock filters, with the same fetch settings, bounds and schedule.
- Typical cost: one check per 4 days of use; every enabled list is downloaded in full
  each time (no conditional request yet; see Limits).

## Pipeline (extension: `tools/shield/src/updates.js`, `update-worker.js`, `list-update.js`)

1. **Download** each list (background script). Bounded to 8 MiB per list,
   checked against the declared length and while streaming, and 60 s in total.
   Only HTTP 200 is accepted.
2. **Validate and parse in a Worker**, off the background event loop, so request
   decisions never wait for a parse:
   - strict UTF-8 decoding;
   - an Adblock header whose `! Title:` equals the expected list and a valid
     12-digit `! Version:`; uBlock filters has no `! Version:`, so its version is
     its `! Last modified:` time in UTC (yyyyMMddHHmm), and a list of the wrong
     format is refused as a bad header;
   - the build's list recipe (`src/list-text.js`): uBlock `!#if` blocks resolved for
     Firefox on Android, procedural `#?#` rules kept as extended rules, `##^` and
     `$replace=` dropped, scriptlet arguments percent-encoded, and uBlock filters'
     own YouTube rules left out;
   - never older than the active list (refused), and identical versions mean
     "up to date" with no parse;
   - downloaded `+js(trusted-…)` scriptlet rules are removed, except in uBlock
     filters itself (uBlock's own list, as in uBlock Origin);
   - recombined with the bundled uBO subset, resources and debug extra in the
     same order as the build (`src/engine-compose.js`, shared with `build.mjs`);
   - rule counts must be between ½× and 4× the bundled engine's;
   - pop-up rules (BUG-113, Shield 0.7.0): the same prepared texts' `$popup` rules
     are rewritten for the separate pop-up engine and stored with the update
     record (with their SHA-256); each list must keep at least half of the pop-up
     rules it had in the bundled set, and a record without them is not used;
   - each list must block **its own** canaries by itself (BUG-112): uBlock filters
     also blocks the EasyList canary, so a gutted EasyList download would otherwise
     pass the combined check;
   - the new engine must pass every canary in `tools/shield/update-canaries.json`
     (known ad/tracker URLs blocked; ordinary pages, CDNs and YouTube's player
     API allowed). The build refuses to write an engine that fails a canary too.
3. **Activate:** the background re-checks the SHA-256 and the canaries, writes
   `{current: new, previous: last-known-good}` in **one** `storage.local` write,
   registers the scriptlets for the new engine, then swaps the engine in one
   assignment. Pages, tabs and media are not touched. A storage failure means no
   swap.
4. **Startup:** use the stored update for the active channel (current, then
   previous), else the bundled engine. A record is used only when its schema,
   engine format and **composition** match the bundled build, its SHA-256
   matches, it deserializes and it passes the canaries. A composition hash
   covers the uBO subset, resources, config and debug extra, so an app update
   that changes them makes the stored update stale. When the app ships newer
   lists than the stored download, the bundled lists win. A damaged record is
   reported as a fallback ("previous" or "bundled") in the Shield panel. Storage
   that fails to answer within 5 s means the bundled engine is used.

There are never empty rules. Every failure keeps the engine that is already
active and is shown in the panel as "Last check … failed: <reason>. The current
lists stay active."

## App side (`shield/FilterUpdates.kt`, `ui/FilterListUpdates.kt`)

`FilterUpdater` decides when to check (pure `FilterUpdateRules`, unit-tested).
It keeps the setting and status in `shield-updates-v1` SharedPreferences and
sends `UPDATE` over the trusted control port only. The Shield panel shows the
lists in use, where they came from ("Bundled with this app build" or "Updated
<time> from easylist.to"), any fallback, the last check result, **Check for
updates**, **Automatic updates** and the disclosure. Test-channel results never
change the owner's schedule or saved status.

## Use previous lists (Slice 7a, 2026-10-29)

Desktop parity. The Shield panel shows **Use previous lists** whenever there is a
last-known-good set to go back to, with a note naming it ("Previous: EasyList … ·
EasyPrivacy … (downloaded earlier | bundled with this app)").

- **What it switches to:** the stored `previous` download; if there is none (only one
  download so far) or it fails the startup checks, the lists bundled with the app.
  Both stored records get the full startup checks (format, composition, SHA-256,
  deserialize, canaries) before anything changes; the swap is the same one assignment
  as an update. Pages, tabs and media are not touched or reloaded.
- **Twice returns:** the stored slots are swapped (`{current, previous}` →
  `{previous, current}`), so a second use goes back to the newer lists.
- **Kept after a restart:** choosing the bundled lists stores `{ choice: "bundled" }` in
  the `current` slot, which the startup chooser honours instead of the newer download.
- **The next update replaces the choice.** The schedule is unchanged, so the next due
  automatic check (or **Check for updates**) can install newer lists again; after a
  bundled choice, the bundled lists become that update's `previous`.
- Nothing to go back to (no usable stored download, or a damaged one already replaced by
  a fallback): no button; a refused attempt says "no usable previous lists are stored"
  and keeps the current lists.
- Same one-at-a-time guard as updates; no network request; no new permission or host.

Code: `revertPlan`/`choseBundled` (`tools/shield/src/list-update.js`, Node-tested),
`ListUpdater.revert()` and `previousChoice()` (`updates.js`), `REVERT`/`REVERT_RESULT`
on the control port (`background.js`, `BrowserEngine`), `FilterUpdater.usePrevious()`
and the panel (`FilterListUpdates.kt`). Patch: `tools/patches/slice7a-use-previous-lists.py`.
Logcat: `List revert outcome=…` (the canary keeps parsing `List update outcome=…`).
Phone tests: `FilterUpdateTest#usePreviousListsSwapsBetweenTwoDownloadsAndSurvivesRestart`,
`#usePreviousAfterOneDownloadKeepsTheBundledListsUntilTheNextUpdate`, the media test
(revert while the tone plays) and `FilterListsDecodeTest`; server audit
`verify_filter_updates.py` (`fu7*` marker runs). Results: HANDOFF §4.

## Verification (Pixel 9a, Android 17, GeckoView 158, 2026-10-14)

| Check | Result |
| --- | --- |
| `npm test` (tools/shield): 13 new update tests, including **parity**: the runtime recipe from the shipped inputs rebuilds both committed `engine.bin` files byte for byte | automated PASS — 17 + 27 |
| `npm run build` after moving to the shared recipe | automated PASS — both `engine.bin` byte-identical to before |
| `FilterUpdateRulesTest` (schedule, backoff, clock changes) | automated PASS — 6/6 |
| `FilterUpdateTest` on the phone: valid update → active, same version → "up to date", older → refused, kept across a reload; big/HTML/wrong title/invalid UTF-8/HTTP 500/redirect/slow (3 s limit)/truncated/canary-failing downloads each refused with the right reason while the previous update stays active; damaged current → previous → bundled with a visible fallback; downloaded trusted scriptlet stripped while an ordinary one runs; fixture tone keeps playing through an update; panel Check now + Automatic switch (owner's setting restored) | device PASS (agent-observed) — 6/6; full suite 77/77 |
| `python tools\fixtures\verify_filter_updates.py --since-file …` | device PASS (agent-observed) — marker images expected blocked never reached the server, others did; 32 list requests with no Cookie/Referer; media ticks kept advancing through the update, one pause (Stop) |
| Live `easylist.to` via the panel button | device PASS (agent-observed) — 12:15:13 tap → `updated` 3 s later; EasyList 202610121919 → 202610141911, EasyPrivacy → 202610141903; second check `current` |

## Limits

- Full downloads each time; conditional requests (ETag) would need the raw list
  texts stored too. That is a later optimisation.
- No signature exists for EasyList; trust is HTTPS to `easylist.to` plus the
  validation above.
- Strict (owner-approved 2026-10-29) adds Fanboy's Annoyance List from the same host,
  with its own stored slots; see [`SHIELD-STRICT.md`](SHIELD-STRICT.md). Any other list
  still needs its own licence check and owner approval for its host.
- The uBO YouTube subset is updated only with app builds.
