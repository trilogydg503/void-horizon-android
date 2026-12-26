# YouTube ad regression checks (Horizon Shield)

Goal: notice that YouTube ads get through **before** the owner sees one. Two layers.

## Layer 1 — offline rule check (every `npm test`)

`tools/shield/youtube-regression.mjs` asks the Shield engine itself (Ghostery's `match` and
`getCosmeticsFilters`) about the cases in `tools/shield/youtube-cases.json`, with YouTube
watch-page context (`https://m.youtube.com/watch?v=…`, `https://www.youtube.com/watch?v=…`) and
real request types:

- **blocked:** YouTube `pagead`, `youtubei/v1/player/ad_break`, `get_video_info?…adunit`,
  `api/stats/ads`, `ptracking`, `pcs/activeview`, `static.doubleclick.net`,
  `googleads.g.doubleclick.net`, `googleadservices.com`, the IMA SDK and uBO's mobile `ad.js`;
- **allowed:** the watch pages, player JS, `youtubei/v1/player` and `/next`, `googlevideo.com`
  video segments and `i.ytimg.com` thumbnails;
- **applied on a watch page:** the uBO scriptlets that strip `adPlacements` / `playerAds` /
  `adSlots` from the player response (`set`, `json-prune`, `json-prune-fetch-response`,
  `json-prune-xhr-response`) and EasyList's YouTube ad-slot hiding rules.

Every covered case names its list and exact rule line (uBO cases also their upstream
`file:line`), and the check proves the line is still in that list and that the engine applies
**that** rule. It runs against two rule sets:

| Set | What | Strictness |
| --- | --- | --- |
| bundled | the shipped `app/src/main/assets/shield/engine.bin` and the committed lists | a case not covered, or covered by a different rule than recorded, fails |
| cached | today's EasyList/EasyPrivacy in `test-results/youtube-canary/lists-cache` (filled by `tools/canary/Update-ListCache.ps1`), prepared exactly like an in-app update (`checkList`, `stripUntrusted`, same recipe, canaries) | lost coverage fails; a different covering rule is printed as a note |

The cached set is **NOT RUN** (reported as skipped) until the cache exists. A list update that
drops coverage fails and names the case and the rule it lost, for example
`FAIL pagead-adview: lost coverage: no longer blocked (was EasyList: ||youtube.com/pagead/)`.

The scriptlets also run offline: `tools/shield/youtube-scriptlets-offline.mjs` executes the exact
scriptlet code the engine injects in an isolated Node `vm` against
`tools/shield/fixtures/youtube-player-response.json` (sanitized, fake data, `.invalid` hosts).
The tests prove the ad fields are removed and `videoDetails`, `streamingData`,
`playabilityStatus`, `playbackTracking` and `microformat` are unchanged, and that
`json-prune-fetch-response` leaves non-`/player` responses alone.

```powershell
Set-Location tools\shield
npm test                                   # includes youtube-regression.test.mjs
node youtube-regression.mjs                # summary for bundled + cached
node youtube-regression.mjs --lists <dir>  # a candidate list folder instead of the cache
Set-Location ..\..
```

Rule freshness (Y3): `node ubo-freshness.mjs` in `tools\shield` reports how old the pinned uBO
inputs are and, when uAssets master moved (the uBO filter files' source since 2026-10-31), which
YouTube rules a refresh would add or remove; it also flags a newer Ghostery release (exit 2). After
a refresh the uBO cases' `file:line` origins move with uAssets; update them in `youtube-cases.json`.
See [`YOUTUBE-VIDEO-ADS.md`](YOUTUBE-VIDEO-ADS.md).

Known engine gap **GAP-SH-1**: uBO's stale-expiry `googlevideo.com/videoplayback` rule
(`quick-fixes.txt:95`, `$method=get`) is in our list, but Ghostery 2.20.1 drops `$method`
rules at parse time. The case is kept as `unsupported`; the check fails when a Ghostery update
starts loading it, so it can be promoted to `block`.

## Layer 2 — live canary on the phone (on demand, never in the default suite)

```powershell
.\tools\canary\Invoke-YouTubeCanary.ps1            # build + install canary, play the 5 videos
.\tools\canary\Invoke-YouTubeCanary.ps1 -SkipBuild # reuse the built canary APK
```

Run it **before a release, after filter-list updates and after each Gecko bump** (CLAUDE.md /
AGENTS.md bump routine step 6 and the release gate). About 10 minutes.

- **Videos:** `tools/canary/youtube-videos.txt` (owner-approved 2026-10-27; changes need the
  owner again). Played on `m.youtube.com`, once each for about 60 s, 10 s apart.
- **Isolation:** the `canary` build type (package `com.voidhorizon.browser.canary`, launcher
  label "VH Canary") has its own data. The script clears **only that package** before and after
  each attempt, so every run starts signed out with no history, bookmarks or exceptions. The
  owner's release and debug apps are never stopped, cleared or installed over; their PID and
  install time are recorded before and after (`isolation` in the JSON). A different package
  cannot attach to the owner's running browser.
- **Audio is King:** the probe mutes every media element before it can play and keeps it muted.
  The script refuses to start while another app plays media, stops before the next video if
  one starts, and stops if the canary ever holds audio focus. Unmuted samples are reported as an
  audio-safety problem (exit 3).
- **Observed per video:** the player's ad state (`#movie_player` `ad-showing` /
  `ad-interrupting`), visible ad elements (overlay, preview, badge, skip, companion, ad slot,
  promoted), Shield's own BLOCK log (debuggable canary only; host + path, no query), ad
  endpoints the page loaded anyway (page Resource Timing; host + path), and whether the
  video position advanced. One screenshot per video stays in `test-results` (never committed).
- **Rules:** the canary uses the release Shield rules (main assets) and the in-app updater:
  a fresh profile starts on the bundled lists and fetches the current ones from `easylist.to`;
  the active versions are logged and recorded. Layer 1 also runs on today's lists first.

| Verdict | Meaning |
| --- | --- |
| PASS | the video played (≥ 15 s of content position) and no ad was observed **in this run** |
| FAIL | an ad was observed; the JSON says how (player ad state, visible ad element, or an ad request Shield did not block). Also **`REFUSED: YouTube ad-blocker refusal`**: the probe saw YouTube's enforcement element or its refusal wording (Y1, desktop BUG-128; signal names only, never page text) |
| INCONCLUSIVE | consent page, bot check, unavailable/error screen without a refusal, player did not start, no probe samples. Never counted as PASS |

A fresh canary profile has **Remove YouTube video ads** on (the default, Y2), which is the
configuration the canary measures. The app logs it in the `Shield active … youtubeAds=` line of
the run's log. A refusal FAIL goes to Bug Tracker like any other FAIL. Its first workaround is
the setting, not a weaker Shield ([`YOUTUBE-VIDEO-ADS.md`](YOUTUBE-VIDEO-ADS.md)). The canary
runs signed out, so it cannot rule out a refusal for a signed-in account.

Overall: FAIL if any video failed, PASS only if every video passed, otherwise INCONCLUSIVE.
**A PASS means "no ad seen in N plays", never "all ads blocked".**

On FAIL the script refreshes the list cache and reruns the failed videos once in a fresh
profile (which fetches the current lists); both attempts are kept. A FAIL that stays goes to
`Bug Tracker.md` as a filter gap / upstream issue (an app bug only if the evidence points at
our code), with redacted evidence and the screenshot. Never weaken Shield or add a broad
exception to make the canary pass.

**Test-only code:** the probe (`app/src/canary/assets/canary-probe/`) and its installer
(`app/src/canary/java/.../variant/VariantHooks.kt`) exist only in the canary build type; debug
and release compile a no-op `VariantHooks`. The probe reads the page and never registers a
`webRequest` listener; Horizon Shield stays the only request policy owner. Proof for a build:

```powershell
python tools\canary\check_release_clean.py app\build\outputs\apk\release\app-release-unsigned.apk
python tools\canary\check_release_clean.py app\build\outputs\apk\canary\app-canary.apk --expect-present
```

Output: `test-results/youtube-canary/<date>.json` (git-ignored: verdicts, detection details,
device, isolation proof, list versions, Layer 1 result) and one row below. Labels:
**automated** (agent-run), **manual** (the owner ran it), **owner-confirmed** (the owner watched
the run and the verdicts match what they saw), **NOT RUN**.

## Runs

The 2026-10-31 13:30 run had the Y1 probe, but the canary app still dropped its `refusal` field
(fixed by `youtube-refusal-canary-relay.py`). Its ad verdicts stand, but it could not have seen a
refusal. The 13:38 run logged `refusal: []` in all 310 samples.

2026-11-01 provenance: that row's `+dirty` reflects the personal-release documentation
draft written during the run. App/build/assets stayed committed at `00fce2c`;
release and canary APKs were built together. Owner apps remained unchanged, and
the throwaway canary profile was cleared before/after. This is agent-observed
coverage of these five plays, separate from owner sound/real-site acceptance.

Notes go above the table: the canary script appends each new row at the end of this file.

| Date | Build | Engine | Lists on the phone (in-app update) | Videos | PASS | FAIL | INCONCLUSIVE | Overall | Label |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-10-27 19:40 | 79c67a7+dirty | GeckoView 159.0.20261022150525 | EasyList · 202610280227; EasyPrivacy · 202610280231; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-29 13:35 | 1ee40c3 | GeckoView 159.0.20261022150525 | EasyList · 202610292024; EasyPrivacy · 202610292024; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-29 19:49 | 25eccf3 | GeckoView 159.0.20261022150525 | EasyList · 202610300237; EasyPrivacy · 202610300232; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-30 12:05 | e4fb8c8 | GeckoView 159.0.20261022150525 | EasyList · 202610301856; EasyPrivacy · 202610301843; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-31 13:30 | 857c4fe+dirty | GeckoView 159.0.20261022150525 | EasyList · 202610312013; EasyPrivacy · 202610312020; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-31 13:38 | 857c4fe+dirty | GeckoView 159.0.20261022150525 | EasyList · 202610312023; EasyPrivacy · 202610312020; uBlock filters (YouTube subset) · v2.20.1 · c18718adc33e (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-10-31 15:21 | ead7d80+dirty | GeckoView 159.0.20261022150525 | EasyList · 202610312205; EasyPrivacy · 202610312205; uBlock filters (YouTube subset) · uAssets 54f9fa9ce2a5 · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-01 07:11 | 00fce2c+dirty | GeckoView 159.0.20261022150525 | EasyList · 202611011455; EasyPrivacy · 202611011455; uBlock filters (YouTube subset) · uAssets 54f9fa9ce2a5 · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-03 09:31 | 8ea5a9e | GeckoView 159.0.20261102144711 | EasyList · 202611031709; EasyPrivacy · 202611031709; uBlock filters (YouTube subset) · uAssets 54f9fa9ce2a5 · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-03 10:01 | 325f1f0 | GeckoView 159.0.20261102144711 | EasyList · 202611031743; EasyPrivacy · 202611031743; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-04 20:00 | 9bcd6e1 | GeckoView 159.0.20261102144711 | EasyList · 202611050344; EasyPrivacy · 202611050344; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-10 09:39 | f7b81a7+dirty | GeckoView 160.0.20261104181552 | EasyList · 202611101726; EasyPrivacy · 202611101726; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-10 09:53 | d7a57dc | GeckoView 160.0.20261104181552 | EasyList · 202611101734; EasyPrivacy · 202611101734; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-19 19:33 | c5df328+dirty | GeckoView 160.0.20261116130455 | EasyList · 202611200319; EasyPrivacy · 202611200315; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-19 19:43 | 42a8d79+dirty | GeckoView 160.0.20261116130455 | EasyList · 202611200328; EasyPrivacy · 202611200335; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-24 09:28 | 3ca1d48+dirty | GeckoView 161.0.20261118180411 | EasyList · 202611241708; EasyPrivacy · 202611241708; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-24 09:38 | 2f92850 | GeckoView 161.0.20261118180411 | EasyList · 202611241728; EasyPrivacy · 202611241725; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-11-26 17:52 | 9d7ba2c | GeckoView 161.0.20261118180411 | EasyList · 202611270141; EasyPrivacy · 202611270137; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-01 10:30 | e388435 | GeckoView 161.0.20261118180411 | EasyList · 202612011647; EasyPrivacy · 202612011647; uBlock filters · 202612011624; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: none logged) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-01 12:38 | ab90d45+dirty | GeckoView 161.0.20261118180411 | EasyList · 202612011647; EasyPrivacy · 202612011647; uBlock filters · 202612011624; uBlock filters (YouTube subset) · uAssets 36fc9f83ebcf · resources v2.20.1 (in-app update: none logged) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-01 19:03 | 020ac57+dirty | GeckoView 161.0.20261118180411 | EasyList · 202612011647; EasyPrivacy · 202612011647; uBlock filters · 202612011624; uBlock filters (YouTube subset) · uAssets 00e7663ed6f1 · resources v2.20.3 (in-app update: none logged) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-02 10:16 | ccc3e3b+dirty | GeckoView 161.0.20261130185826 | EasyList · 202612011647; EasyPrivacy · 202612011647; uBlock filters · 202612011624; uBlock filters (YouTube subset) · uAssets 00e7663ed6f1 · resources v2.20.3 (in-app update: none logged) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-05 11:16 | 77e3a48 | GeckoView 161.0.20261130185826 | EasyList · 202612051902; EasyPrivacy · 202612051902; uBlock filters · 202612051653; uBlock filters (YouTube subset) · uAssets 00e7663ed6f1 · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-07 11:27 | c974793+dirty | GeckoView 161.0.20261130185826 | EasyList · 202612071910; EasyPrivacy · 202612071910; uBlock filters · 202612071532; uBlock filters (YouTube subset) · uAssets a8a93908669f · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-08 11:39 | 971622f | GeckoView 162.0.20261204170453 | EasyList · 202612081919; EasyPrivacy · 202612081926; uBlock filters · 202612081520; uBlock filters (YouTube subset) · uAssets a8a93908669f · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-15 16:32 | b96a716 | GeckoView 162.0.20261214154921 | EasyList · 202612160008; EasyPrivacy · 202612160008; uBlock filters · 202612151904; uBlock filters (YouTube subset) · uAssets a8a93908669f · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-21 17:51 | 5e2b9db | GeckoView 162.0.20261218144139 | EasyList · 202612220135; EasyPrivacy · 202612220135; uBlock filters · 202612211602; uBlock filters (YouTube subset) · uAssets a8a93908669f · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
| 2026-12-25 20:24 | 9d831a6 | GeckoView 162.0.20261218144139 | EasyList · 202612260404; EasyPrivacy · 202612260404; uBlock filters · 202612252202; uBlock filters (YouTube subset) · uAssets a8a93908669f · resources v2.20.3 (in-app update: updated) | 5 | 5 | 0 | 0 | PASS | automated |
