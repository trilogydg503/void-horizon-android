# YouTube video ads — setting, refusal canary and rule freshness (Y1–Y3)

Started 2026-10-31 after reviewing the desktop edition's BUG-128. Owner decisions 2026-10-31:
take all three slices **before Slice 10b**, and keep the new setting **on by default** on Android.

## Why: desktop BUG-128 and how much of it applies here

On desktop 0.1.8, YouTube refused playback ("ad blockers violate…") for a signed-in account
while EasyList was on. Desktop's EasyList checkbox also switched its own player-data pruning
hook. The owner's signed-in tests pointed at the pruning, though a matched control later played
fine. Desktop's fix was a separate **"Remove YouTube video ads (experimental)"** setting, **off
by default**, and a canary that reports a refusal as **FAIL "REFUSED"**.

Android is different in mechanism and evidence:

- Android has no app-written pruning hook. Since BUG-005 it ships **uBO's own YouTube rules**: a
  39-rule subset, including uBO's `json-prune`/`set` scriptlets and, on `www.youtube.com`, uBO's
  anti-detection counters. They run as MAIN-world `document_start` content scripts.
- Signed in on `m.youtube.com`, 3 of 3 videos played without ads (agent-observed, BUG-005). The
  owner confirmed it on 0.1.2 (2026-10-25). Every signed-out canary run through 2026-10-30 was
  5/5 PASS. **No refusal has been reported on Android.**
- Owner report, 2026-11-03: "So far, I haven't seen 1 single youtube ad on the Android version";
  "On Android, not one refusal play." This is the owner's everyday experience, not a measured
  run, and it does not promise that every ad on every video is blocked.
- **Owner-confirmed PASS on 0.1.8, 2026-11-03** (GeckoView 159.0.1, uAssets `36fc9f83ebcf`): "Youtube
  is working great. Not one ad or refusal, switching multiple videos." Signed-in state and which
  YouTube host were not stated.
- **Owner-confirmed PASS on daily 0.1.12, 2026-11-24** (GeckoView 161, uAssets `36fc9f83ebcf`): "Happy with
  Youtube videos. They are loading much faster now. Not getting the, Experiencing interruptions pop up.
  (Youtube's anti ad blocker lol)". "Faster" is the owner's impression and was not measured. An earlier
  "Experiencing interruptions" prompt on Android was never reported or recorded, so this note does not
  say when it last appeared.

These desktop gaps did apply:
1. The canary called a refusal screen a generic "player error", so the video counted as INCONCLUSIVE.
2. There was no way out short of "Off for this site", which also drops EasyList/EasyPrivacy on
   YouTube. Turning EasyList off (the desktop workaround) does not stop the uBO scriptlets here.
3. The uBO rules were pinned to the Ghostery mirror at the engine's release commit and changed only
   with an app build. Since 2026-10-31 the filter files come straight from uBlockOrigin/uAssets
   (still pinned, still shipped with the app; see Y3).

## Y1 — the canary reports a refusal as FAIL (test tooling)

- `app/src/canary/assets/canary-probe/probe.js` (canary build type only) adds `refusal` to each
  sample. It holds **names only**: `enforcement-element` (a visible
  `ytm-`/`ytd-`/`yt-enforcement-message-view-model`) and `ad-blocker-text`. The second means the
  refusal wording (`ad blockers violate` / `are not allowed` / `allow YouTube ads`) appears in a
  visible error, enforcement, dialog or player container. Page text never leaves the probe.
- `tools/canary/canary_report.py` turns any known signal into **FAIL**, listed first as
  `REFUSED: YouTube ad-blocker refusal` with its signals. Unknown or malformed values are ignored.
  A plain error screen without a refusal stays INCONCLUSIVE.
- The mobile element name is not confirmed on a real refusal, so the text match is the backstop.
  A real refusal cannot be produced on demand. The unit tests use made-up samples, and live runs
  show only that there are no false refusals.
- The canary app logs only whitelisted sample keys (`VariantHooks.sanitize`). The first live run
  showed that `refusal` was being dropped there. `youtube-refusal-canary-relay.py` passes the two
  known names through, and `RelayTests` keeps the probe, app and report naming the same signals.
- Patches: `tools/patches/youtube-refusal-canary.py`, `youtube-refusal-canary-relay.py`; tests:
  `tools/canary/test_canary_refusal.py`.

## Y2 — "Remove YouTube video ads", its own Shield setting (on by default)

Shield panel → **YouTube** → **Remove YouTube video ads**.

| State | What happens |
| --- | --- |
| **On** (default) | As before: uBO's YouTube scriptlets remove video-ad entries from YouTube's player data before the page reads it |
| **Off** | No MAIN-world scriptlets are registered. YouTube video ads may play. EasyList, EasyPrivacy and uBO's YouTube **network and cosmetic** rules still apply |

- **Scope:** the registered scriptlet hosts are exactly YouTube's (plus `localhost` for the debug
  fixture). `youtube-ads.test.mjs` fails if a release recipe ever registers another host, so the
  switch cannot quietly cover other sites.
- **Flow:** saved in `shield-sites-v1` (`youtubeAds`; absent means on). It travels in **INIT
  before READY**, so the first navigation already has the right registrations. A panel change
  sends `YOUTUBE_ADS`. Shield re-registers (or unregisters) first, then answers
  `YOUTUBE_ADS_RESULT`. The app saves the value only when the result is `applied`. Shield shares
  the list updater's one-at-a-time guard: during an update, a level change or another switch it
  answers `busy`. A failed registration keeps the previous registrations and the previous value.
- **No reload, no media change:** open pages keep what already ran. The next YouTube page load
  follows the setting. Use Reload to apply it to the current page.
- **Private tabs** follow the saved setting and show the switch read-only, like the list choices.
- **Signed-in refusal:** if YouTube refuses playback, turn the setting off and reload. That is the
  documented, scoped way out. It never turns Shield off for the site.
- Not changed: "Off for this site" still turns all of Shield off for that site, scriptlets included.
- Patches: `tools/patches/youtube-video-ads-setting.py` (Shield background, controller, updater,
  panel, strings) and `tools/patches/youtube-video-ads-tests.py` (BUG-085 run guard keeps the
  owner's `youtubeAds` key, 27th phone-suite audit).
- Tests: `YouTubeVideoAdsTest` (panel default/off/private read-only; Off in normal and private
  tabs and after a Shield background restart from the saved INIT; switching during user-started
  playback). `YouTubeAdsSettingTest` covers report decoding and the guard, including recovery
  copies from before this key. Audit: `tools/fixtures/verify_youtube_video_ads.py`. Node:
  `youtube-ads.test.mjs`.

## Y3 — how fresh are the uBO YouTube rules?

```powershell
Set-Location tools\shield
node ubo-freshness.mjs            # exit 0 up to date, 2 uAssets moved or newer Ghostery release, 1 error
node ubo-freshness.mjs --offline  # pinned commits, age and rule count only
Set-Location ..\..
```

It reads the pinned engine version, `lists/ubo/SOURCES.json` and the committed subset, then:

- **uAssets (the filter files):** `git ls-remote` for `uBlockOrigin/uAssets` master. When master
  moved, it reads the filter files at that commit from `raw.githubusercontent.com` (the host
  `update-ubo.ps1` uses; 5 MiB, 60 s, UTF-8, list header), runs the YouTube selection and argument
  conversion, and prints the rules a refresh would add or remove, any new `!#include`, and any
  scriptlet the pinned resources lack (that needs a Ghostery bump first).
- **Ghostery (the scriptlet resources):** `registry.npmjs.org` for the latest
  `@ghostery/adblocker` (npm is already used by `npm ci`), and whether that release's
  `resources.json` differs from ours.

It writes nothing; the app never runs it.

**Source, owner decision 2026-10-31:** the filter files come **directly from
`uBlockOrigin/uAssets`** at a pinned commit (`update-ubo.ps1 -FiltersCommit`), so YouTube fixes no
longer wait for a Ghostery release. `resources.json` stays Ghostery's conversion at the engine's
release, because that is the format the engine reads. uAssets writes scriptlet arguments in uBO's
own syntax, so the build re-encodes them the way Ghostery's mirror does
([`FILTER-ENGINE.md`](FILTER-ENGINE.md), "Argument conversion"). Rules that need HTML filtering
(`replace=`, `##^`) are left out.

First refresh, 2026-10-31: uAssets `54f9fa9ce2a5`, **49 YouTube rules** (was 39 from the mirror's
2026-10-12 snapshot). New: uBO's current `trusted-edit-inbound-object` player-request rules and
`trusted-replace-xhr-response` / `trusted-rpfr` fallbacks (www and tv), `json-edit-fetch-response`
on m.youtube.com, two notification-toast hiding rules. Dropped upstream: the older
`trusted-json-edit-xhr-request`, `trusted-prevent-dom-bypass` and two `EXPERIMENT_FLAGS` rules.
Left out here: two `get_watch` `replace=` rules. Ghostery **2.20.3** exists, with unchanged
scriptlet resources; an engine bump is separate dependency work.

Second refresh, 2026-11-03 (owner: "yes to all"): uAssets `36fc9f83ebcf`, still **49 YouTube
rules**, +5/-5, all on `www.youtube.com`, none on `m.youtube.com`. The four
`trusted-edit-inbound-object` attestation rules swap uBO's `instream` client marker for `inline`
and add `yaf4`; the `rpnt` rule reorders the markers it tries. No new scriptlet was needed. The
owner reported no ads or refusals before this refresh, so it is upstream maintenance, not a fix
for a seen failure.

Run it at session start alongside `Get-GeckoRelease.ps1`, and before release builds.

## Owner checks (human gate)

On the phone, signed in, on the app that has this build:
1. Shield panel → YouTube: **Remove YouTube video ads** is on. Play a usual video and note
   whether content plays, an ad plays, or YouTube refuses.
2. Turn it **off**, reload, play again (ads may appear).
3. Turn it **on** again, reload, play again. Leave it on.

This repeats desktop's 12:08/12:11 on/off comparison on Android. It is an owner check; the
automated suite runs on fixtures and the canary runs signed out.

**Result, 2026-10-31 (build e768bbe): owner-confirmed PASS.** With the switch on, and again
with it off, the owner saw no ad and no refusal across several reloads. "No ad with it off"
only means EasyList/EasyPrivacy and the uBO network/cosmetic rules were enough for those
plays. It does not prove the scriptlets are unnecessary. The setting stays on by default.
