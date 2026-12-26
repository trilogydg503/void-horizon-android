# VOID HORIZON for Android

**Own your horizon.** An Android web browser with ad and tracker blocking built in, made for everyday browsing. It
is built with Kotlin, Jetpack Compose and GeckoView (the Firefox engine), and its blocker is called **Horizon Shield**.
The Windows edition is [void-horizon](https://github.com/trilogydg503/void-horizon).

> **Status: personal project, early version (0.1.19).** Its author uses it daily, but it has not had an outside
> security review and is not presented as a replacement for Brave, Chrome or Firefox. There is no ready-made
> download: you build it from source.

## What it does

- **Blocks ads and trackers** before the request is sent, using EasyList, EasyPrivacy and uBlock filters. **Strict**
  mode adds Fanboy's Annoyance List. You can turn blocking off for one site and back on again.
- **Removes YouTube video ads** (on by default). YouTube changes often, so this can stop working at any time.
- **Keeps audio playing** in the background and with the screen off, with media controls.
- **Private tabs** use an isolated session that is cleared when the last one closes.
- **Site permissions** such as camera, microphone and location are blocked until you allow them.
- **Everyday browsing:** tabs, bookmarks, history, session restore, find in page, downloads, a PDF viewer, sharing
  pages and videos, printing selected text, dark and light themes.
- **No account, telemetry, cloud sync or paid service.**

## What to know first

- Needs an ARM64 phone or tablet with Android 8.0 or later. Tested on a Pixel 9a and a Pixel 10 (Android 17).
- No blocker catches every ad, and some sites may need Shield turned off to work.
- It does not make you anonymous. Websites, your network and your internet provider can still see your traffic.
- Google Safe Browsing is off, so there is no phishing or malware warning service.

## Try it

You need Windows 11, Git and Android Studio. In PowerShell:

```powershell
git clone https://github.com/trilogydg503/void-horizon-android.git
cd void-horizon-android
```

Follow [Setup](#setup-windows-11-powershell-no-admin) from inside that folder, then build:

```powershell
.\gradlew.bat assembleDebug
```

## Find your way around

- [Setup](#setup-windows-11-powershell-no-admin), [build, test, install](#build-test-install) and
  [troubleshooting](#troubleshooting)
- [Privacy and network behaviour](#privacy-and-network-behaviour-current-build)
- [Installing on another phone or tablet](INSTALL.md), [architecture](docs/ARCHITECTURE.md) and the
  [Bug Tracker](Bug%20Tracker.md)
- [Public release plan](docs/PUBLIC-RELEASE.md): no APK is published yet; no Google developer verification
- [License](#license): GPL-3.0-or-later

"The owner" in these docs is the project's author. Commit IDs quoted before December 21, 2026 are from before the
history was cleaned for publishing; [docs/COMMIT-MAP.txt](docs/COMMIT-MAP.txt) lists the old and new IDs.

This edition is separate from the desktop edition and from the I2P-only Void Browser (Android): no shared
application IDs, profiles, signing keys or network settings.

## Current state — browser and release preflight

**2026-12-25 daily 0.1.20 built and signed, not installed yet** ([docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): brings the
background play, Share and date picker fixes below to the daily app, and **Licences & notices** now names the app's own
licence and source address.

**2026-12-25 background play and date picker (BUG-125, BUG-124, debug app only so far):** the next video now follows
reliably when the app is in the background (owner-confirmed), and the date picker's last week can be reached with the
phone sideways. Not in daily 0.1.19.

**2026-12-25 Share buttons on pages work (BUG-123, debug app only so far):** tapping **Share** on YouTube, or on any page
that uses the browser's share function, now opens Android's share sheet with that page's link. Before, nothing
happened. Not in daily 0.1.19. Details: [`docs/PAGE-PROMPTS.md`](docs/PAGE-PROMPTS.md).

**2026-12-25 several phones at once (BUG-122, tools only):** the device tools pick their phone by model, so both phones
can stay plugged in. Debug and canary tools only use the test phone. See [Build, test, install](#build-test-install).

**2026-12-21 GeckoView 162.0.2 and daily 0.1.19** (installed over 0.1.18 on the Pixel 9a and the Pixel 10, profiles
kept; **owner-confirmed PASS** on the 9a; [docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): the engine is now GeckoView **162.0.20261218144139**
(Firefox 162.0.2, a stability release, no security advisory listed for it). Its Android audio backend changed; the
audio check in the debug app is **owner-confirmed PASS**. Phone suite 293/293 with 33/33 audits, YouTube canary 5/5, fresh-profile self-traffic 0
unapproved. Horizon Shield stays 0.7.2.

**2026-12-16 daily 0.1.18 on a second phone:** first install on a Pixel 10 (Android 17) from the same signed APK
(hash matches; cold start, `Shield active`, no crash). Daily 0.1.18 is **owner-confirmed PASS** on both the Pixel
10 and the Pixel 9a ("all working well"). New [`INSTALL.md`](INSTALL.md) for future devices.

**2026-12-15 GeckoView 162.0.1 and daily 0.1.18** (installed over 0.1.17, profile kept;
[docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): the engine is now GeckoView **162.0.20261214154921** (Firefox
162.0.1, security advisory MFSA 2026-142, impact High: one layout memory-safety fix). Dependencies and GeckoView API
unchanged, engine prefs 26/26 at `FIREFOX_162_0_1_BUILD1`; no new engine network source. Phone suite 293/293 with
33/33 audits, YouTube canary 5/5, fresh-profile self-traffic 0 unapproved. Horizon Shield stays 0.7.2.

**2026-12-08 GeckoView 162.0 and daily 0.1.17** (installed over 0.1.16, profile kept;
[docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): the engine is now GeckoView **162.0.20261204170453** (Firefox 162,
security advisory MFSA 2026-136: 61 high, 0 critical). Dependencies unchanged, engine prefs 26/26 at
`FIREFOX-ANDROID_162_0_BUILD2`; no GeckoView API the app uses changed. The daily app also gets Horizon Shield 0.7.2
(uBlock filters refresh below). The offline notices cite GeckoView's exact source revision (BUG-118). Phone suite
293/293 with 33/33 audits, YouTube canary 5/5, fresh-profile self-traffic 0 unapproved.

**2026-12-07 Horizon Shield 0.7.2 — uBlock filters refresh (in `main` and daily 0.1.17):** uBlock
filters now at uAssets `a8a93908669f`. YouTube rules unchanged (49, only line numbers moved) and the compiled
Shield engines are byte-identical, so blocking is the same; the version bump makes the phone take the new
provenance. Phone suite 293/293 with 33/33 audits, YouTube canary 5/5. Reached the daily app with the GeckoView 162
rebuild, 0.1.17 (owner decision).
BUG-115 is filed upstream as Mozilla Bug 2102464.

**2026-12-05 daily 0.1.16** (installed over 0.1.15, profile kept; [docs/PERSONAL-APK.md](docs/PERSONAL-APK.md))
adds Print for selected text below. Phone suite 293/293 with 33/33 audits, YouTube canary 5/5, fresh-profile
self-traffic 0 unapproved. In `main`. Owner-confirmed on the daily app 2026-12-07 (tabs and bookmarks, Print
from normal and private tabs, usual sites, background playback).

**2026-12-05 Print selected text (in `main` and daily 0.1.16):** long-press text to
select it; the selection toolbar now reads **Copy · Select all · Print**. Print opens Android's print
dialog with just the selected text (a printer or **Save as PDF**). Works in private tabs too (owner
decision); never for password fields. Owner-confirmed in the debug app ("Print and save to .PDF and
reading it works well!"). Details: [`docs/PRINT-SELECTION.md`](docs/PRINT-SELECTION.md).

**2026-12-02 GeckoView 161.0.1 and daily 0.1.15** (installed over 0.1.14, profile kept;
[docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): the engine is now GeckoView **161.0.20261130185826** (161.0.1, a
small fix release with no security advisory of its own; dependencies and engine prefs unchanged, 26/26 at
`FIREFOX_161_0_1_BUILD1`). The daily app adds Horizon Shield 0.7.1 and the private-window fixes below
(BUG-114/115/116, owner-confirmed in the debug app). Phone suite 288/288 with 33/33 audits, YouTube canary 5/5,
fresh-profile self-traffic 0 unapproved.

**2026-12-01 daily 0.1.14** (installed over 0.1.13, profile kept; [docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)) adds
router pages, Paste and go, Appearance, and Horizon Shield 0.6.0 and 0.7.0 below.

**2026-12-01 Horizon Shield 0.7.1 and private window refusals (in `main` and daily 0.1.15):**
Ghostery adblocker 2.20.3 and uBlock filters at uAssets `00e7663ed6f1` (YouTube rules unchanged, only their
lines moved). In a private tab, a page's window to an app link (`intent:` …) or `.onion`/`.i2p` is no longer
refused outright (that kept private data alive, BUG-115, an engine bug; filed upstream as Mozilla
[Bug 2102464](https://bugzilla.mozilla.org/show_bug.cgi?id=2102464), text in
[docs/UPSTREAM-BUG-115.md](docs/UPSTREAM-BUG-115.md)): a hidden throwaway private window takes it, loads nothing
and closes, and the page shows the usual notice. A blank pop-up (`window.open('')`) now opens (BUG-114); if the
page sends it to a pop-up ad, Shield refuses it and the empty tab closes (BUG-116 made sure the right tab list
closes it). Normal tabs behave as before. Remaining gaps: before Shield has started, a private `.onion`/`.i2p`
window is still refused (keeping the name off the network wins); same for a private `ws:` window and the private
tab limit.

**2026-12-01 Horizon Shield 0.7.0 — pop-up rules (in `main` and daily 0.1.14; BUG-113):** EasyList's
and uBlock filters' `$popup` rules (about 2,900) now work, as on desktop (BUG-141). When a page opens a window
(`window.open`, a `target=_blank` link) to a listed pop-up ad server, it is refused before a tab appears. A pop-up
that redirects to one is closed. Ordinary pop-ups and new-tab links still open; **Off for this site** lets that
site's pop-ups through; private tabs keep the rules, but there a refused pop-up shows briefly as a tab before
Shield closes it (an engine bug, BUG-115, means refusing a private tab's window outright would keep its private
data until the app restarts). Gaps in 0.7.0 that 0.7.1 above closes: blank pop-ups never opened (BUG-114); a
private page's pop-up to an app link, `.onion`/`.i2p` or a blank address still hit BUG-115.

**2026-12-01 Horizon Shield 0.6.0 — uBlock filters (debug app; branch `claude/theme-and-shield`):** the
desktop's newer Shield (desktop BUG-143) on Android. **uBlock filters** (uBlockOrigin/uAssets, GPL-3.0) is now
in Balanced and Strict next to EasyList/EasyPrivacy (and Fanboy's in Strict). It updates in the app from
`https://ublockorigin.github.io/uAssets/filters/filters.min.txt` like the other lists (new host,
owner-approved 2026-12-01). Its scriptlets now run on **any site** a rule names, not only YouTube, before the page's own
scripts; they follow **Off for this site** and work in private tabs. Procedural hiding (`#?#`, such as
`:has-text()`) is applied instead of dropped. YouTube stays governed by the reviewed YouTube subset and
**Remove YouTube video ads**: uBlock filters' own YouTube rules are left out. Each list must block its own
check requests by itself before an update is applied. The APK grows by about 11 MB (engines ~29 → ~40 MB).
Not yet: `$popup` rules (desktop BUG-141). The daily app 0.1.13 gets it with the next rebuild.

**2026-12-01 Appearance (debug app; branch `claude/theme-and-shield`):** **Appearance** in the top bar
chooses **Dark** (default), **Light** or **System default**. The app's colours and websites' own
light/dark styles switch at once, without reloading pages; System default follows the phone.
Owner-confirmed in the debug app.

**2026-12-01 Paste and go (debug app; branch `claude/router-lan-access`):** long-press the address bar
and choose **Paste and go** to open a copied link, or search for copied text, in one step, as on
desktop. Owner-confirmed in the debug app. The daily app 0.1.13 gets it with the next rebuild.

**2026-12-01 BUG-110 — router and local-network pages (debug app; branch `claude/router-lan-access`):**
Android 17 blocks an app from devices on the local network (routers, NAS, printers) until you allow
**Nearby devices**. VOID HORIZON never asked, so `192.168.88.1` ended with "engine error 195". Now that
failure explains it and offers **Allow**, which opens Android's prompt and retries. Nothing asks at
startup. Like desktop BUG-136, a local address that refuses HTTPS offers **Open over HTTP** (normal tabs).
Owner-confirmed on the home router login page. The daily app 0.1.13 gets it with the next rebuild.

**2026-11-26 daily app 0.1.13/14:** adds **inline address completion** as in Brave (typing `yo` fills in
`youtube.com`; owner-confirmed with Gboard) and BUG-109 (mobile `m.` sites are suggested and completed).
Engine (GeckoView 161) and filter rules unchanged. Phone suite 271/271 with 31/31 audits and restart 1/1;
fresh-profile self-traffic 0 unapproved; YouTube canary 5/5 on the release source. Installed over 0.1.12
with the same key, profile kept. Details: [`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md).

**2026-11-24 GeckoView 161 and daily app 0.1.12/13:** the engine is now GeckoView
**161.0.20261118180411** (Firefox 161, MFSA 2026-131, impact High: 59 high-impact fixes). No API or
dependency change; 26/26 engine prefs at `FIREFOX_161_0_BUILD1`. Gecko dropped its separate socket process
and ships ANGLE graphics libraries that stay off on Android; HTTP Compression Dictionaries are now on in the
engine. Phone suite 268/268 with 30/30 audits and restart 1/1; fresh-profile self-traffic 0 unapproved;
YouTube canary 5/5 on the bump and 5/5 on the release source. The daily app was installed over 0.1.11 with
the same key and the profile kept. Shield rules unchanged. Details: `docs/PERSONAL-APK.md`.

**2026-11-19 BUG-108 closed — killed phone runs recover by themselves:** if a phone run dies midway
(cable, PC memory), the next normal run refuses and names the recovery files it found. Run once with
`--recover`, then run normally:

```powershell
python tools\release\run_phone_suite.py --output logs\recover-NEW --recover
python tools\release\run_phone_suite.py --output logs\phone-NEW
```

Recovery runs one class that doesn't touch the profile (`HistoryStoreTest`). The test guards put the debug
app's tabs, bookmarks and downloads back and remove the killed run's test-only history visits. The summary
says `RECOVERED`. If the bookmark copy differs from the current bookmarks, the runner still asks you to choose
with `tools\release\resolve_bookmark_guard.py`. Full suite 268/268, 30/30 audits, restart 1/1.

**2026-11-19 GeckoView 160.0.1 and daily app 0.1.11/12:** the engine is now GeckoView
**160.0.20261116130455** (Firefox 160.0.1, MFSA 2026-130, impact High: a WebGL fix for Mali GPUs such
as the Pixel 9a's and a media-playback use-after-free). No API, dependency or pref change; 26/26 engine
prefs at `FIREFOX_160_0_1_BUILD1`. Phone suite 265/265 with 30/30 audits and restart 1/1; fresh-profile
self-traffic 0 unapproved; YouTube canary 5/5 on the bump and 5/5 on the release source. The daily app
was installed over 0.1.10 with the same key and the profile kept. New BUG-108 (test tooling): an
interrupted phone run leaves fixture visits in the debug history that fail the next run, until they
are cleaned up (see `Bug Tracker.md`). Details: `docs/PERSONAL-APK.md`.

**2026-11-10 debug app renamed:** the debug build is called **Void Horizon Debug** on the phone,
so it can't be confused with the daily **VOID HORIZON**. The name comes from
`app/src/debug/res/values/strings.xml`. It is also the debug app's New Tab heading and the fallback
text on its media notification. Release and canary are unchanged.

**2026-11-10 GeckoView 160 in debug:** the engine is now GeckoView **160.0.20261104181552** (Firefox
160, MFSA 2026-125, impact High). All 26 engine prefs were found; the captive-portal pref moved to
`StaticPrefList.yaml` and is still off. Phone suite 265/265 with 30/30 audits and restart 1/1;
fresh-profile self-traffic shows 0 unapproved endpoints; YouTube canary 5/5 PASS.

**2026-11-10 daily app updated to 0.1.10/11:** carries GeckoView 160; same rules and key as 0.1.9.
Installed over 0.1.9 with the profile kept; canary 5/5 on the release source; basic launch with
Shield Strict. Details: `docs/PERSONAL-APK.md`.

**2026-11-05 app roles and release UI smoke:** the owner now uses the **release app as their real
daily browser and the debug app for testing**. On the daily app, **Check for updates** installed
EasyList, EasyPrivacy and Fanboy's Annoyance List dated `202611051429`. BUG-077 is closed: the release
UI smoke works from any current tab, opening and closing only its own New Tab:

```powershell
python tools\release\release_ui_smoke.py --adb <resolved-adb> --no-fixture-tab --output logs\ui-new.json
```

Omit `--no-fixture-tab` straight after `release_acceptance.py`; `--package` also accepts the debug app.
Device PASS in portrait on the final code, landscape host-tested. Details: `Bug Tracker.md`.

**2026-11-04 daily app updated to 0.1.9/10:** carries BUG-104, BUG-105, BUG-106 and BUG-107 on the
same engine and rules as 0.1.8. Debug phone suite 265/265 with 30/30 audits and restart 1/1;
YouTube canary 5/5 PASS on the release source (no ad seen in these plays, not a promise for every
video). Installed over 0.1.8 with the same key and profile. Details: `docs/PERSONAL-APK.md`.

**2026-11-03 daily app updated to 0.1.8/9:** engine **159.0.20261102144711**, the Firefox
159.0.1 security release (MFSA 2026-123, high impact), 26/26 engine prefs at its source tag, plus
the uAssets `36fc9f83ebcf` YouTube rules (still 49, +5/-5, all on `www.youtube.com`). Debug phone
suite 258/258 with 30/30 audits; fresh-profile self-traffic 0 unapproved endpoints (measured on
159.0.1 before the rule refresh); YouTube canary 5/5 PASS on the release source (no ad seen in
these plays, not a promise for every video). Installed over 0.1.7 with the same key and profile.
Details: `docs/PERSONAL-APK.md`.

Owner-confirmed on 0.1.8: YouTube with no ad or refusal while switching several videos.

**2026-11-04 BUG-105 and BUG-106 (in daily 0.1.9, owner-confirmed on debug, and on daily 0.1.9 with the screen off on 2026-11-05):** the media service now
survives a hidden video's natural end for up to 45 s, because Android otherwise freezes the app
and refuses to restart the service. The waiting page's timers also keep running, so YouTube's
next video played about 12 s after the end on a locked phone (owner: "on par with Brave"), and
also played fast on battery. Details: `docs/YOUTUBE-BACKGROUND.md`.

**2026-11-04 BUG-105 candidate:** background media support now refreshes YouTube's
separate inactivity guard once when an observed playing video naturally ends while
hidden. The site retains its autoplay/Cancel decisions. This targets the reported
next-video countdown stall; live owner verification and a daily-app rebuild remain
pending. Candidate `3ef9776`: eight focused phone tests, server-observed controls
audit and a host-driven idle handoff PASS; protected profile hashes unchanged.
See [background handoff details](docs/YOUTUBE-BACKGROUND.md).

**BUG-104 fixed in the debug build (`913c484`), not yet in the daily app:** an app update that changes
the uBlock rules discards the stored list download. The older bundled lists used to stay active until
the next scheduled check, up to 4 days after the last one. The first launch after an update now checks
if the active lists are old, and **Use previous lists** chosen after the update still holds. It takes
effect from the next rebuild.

**2026-11-01 daily app updated to 0.1.7/8:** completed work through Slice 12 is now
installed over 0.1.6 with the same key and profile retained. Release build, APK/R8
preflight and clean-probe checks PASS; isolated YouTube canary **5/5 PASS**. Installed
APK matches the candidate hash. Basic launch: saved Strict Shield active, lists updated,
media idle. No page input or owner-profile fixture acceptance was run. Details and APK
hash: [Personal APK](docs/PERSONAL-APK.md). No agreed Slice 13; next recorded task was
**BUG-077 release UI-smoke tooling** (closed 2026-11-05).

**2026-11-01 Slice 12 — page text & zoom (complete in debug):**
Tools → **Page text & zoom** offers Follow Android (default), fixed 75–200% text
sizes and optional zoom on pages that disable it. Reset restores the defaults.
One local setting applies to normal and private tabs. Browser controls still follow
Android. Settings never reload pages or interrupt playback; reload a page yourself
if needed. [Behavior and verification](docs/PAGE-DISPLAY.md).
Focused phone **3/3 preference recovery**, **4/4 display actions + server audit PASS**;
protected profile unchanged. Final Pixel **258/258 tests, 30/30 audits, restart 1/1 +
audit PASS**. Local lint/build, 146 JVM, 190 host, Shield 17 + 91, merged-release input
audit and 26/26 engine prefs PASS. Implementation `e77904c`; accessibility test fixes
`15556e9`. BUG-098–102 Verified/Closed; BUG-077 remains open. The later **0.1.7** daily
update above includes this work; TalkBack, visual preference and audible acceptance remain manual.
The first full run was 256/258; its two accessibility-fixture failures are preserved
separately, followed by 8/8 focused + audit and the final complete PASS.

**2026-10-31 Slice 11 — PDF in a tab (complete in debug):** owner chose
direct inline opening with GeckoView's bundled PDF.js viewer and its Download action.
No extra renderer, backend, permission or endpoint. Engine-confirmed PDF status explains
that document contents are not inspected by Shield (BUG-095); PDF requests remain subject
to the existing network/transport policy. [Details and verification](docs/PDF-TABS.md).
Explicit attachment headers keep download confirmation (BUG-097). Focused PDF actions
**6/6 + server audit PASS**. Full Pixel gate **251/251 tests, 29/29 audits,
restart 1/1 + audit PASS**; protected profile unchanged. Implementation `df7a8de`.
Automated PASS: lint, 143 JVM, 184 host, Shield 17 + 91, debug build and merged-release
input audit. Real-document/sensory checks remain manual; personal release 0.1.6 unchanged.
Slice 12 is now complete in debug (entry above).

**2026-10-31 BUG-094 (test tooling):** the YouTube-controls fixture waits for a successful
server response before a test can close its playing tab. Local playback alone no longer
counts as acknowledged server evidence. Focused phone **2/2 + audit PASS**, host **2/2**;
full **251/251 + 29/29 audits + restart PASS**, including YouTube controls. Verified/Closed
in `e7bafa6`. No browser/media change in this fix.

**2026-10-31 BUG-096 (release-check tooling):** preflight now recognizes Slice 10a's
reviewed Copy image FileProvider and validates its exact authority, nonexported state,
URI-grant metadata and `copied-images/` cache subtree. Unknown/broader providers or
paths remain refused. Merged-release audit and **184 host tests PASS**; no release APK
was generated or signed.

**2026-10-31 late evening — Slice 10b, Ask where to save each file (debug app):** a switch in
Downloads, off by default. When on, each download opens Android's save-as picker; Cancel saves
nothing, and there is a 5-minute limit. Private tabs follow it.

**2026-10-31 late evening — uBO YouTube rules from uAssets (debug app):** the uBlock YouTube
rules now come directly from uBlockOrigin/uAssets at a pinned commit (49 rules) instead of
waiting for a Ghostery release; the scriptlet code is unchanged. Your on/off check of
**Remove YouTube video ads** is recorded as owner-confirmed PASS.

**2026-10-31 YouTube Y1–Y3 (debug app; follow-up to desktop BUG-128):** the Shield panel has a
**Remove YouTube video ads** switch, **on by default**. Off stops only uBO's YouTube page scripts,
which may let video ads play; use it if YouTube refuses to play while you are signed in. It never
reloads the page or stops playback, and private tabs follow it. The YouTube canary now reports
YouTube's ad-blocker refusal as **FAIL "REFUSED"**. `node tools\shield\ubo-freshness.mjs` shows
how old the uBO YouTube rules are and what a newer Ghostery release would change. Details:
[`docs/YOUTUBE-VIDEO-ADS.md`](docs/YOUTUBE-VIDEO-ADS.md).
- **Device PASS:** full **238/238**, **27/27** server audits, restart **1/1 + audit**, protected
  profile unchanged.
- **Canary:** **5/5 PASS** (no ad seen in 5 plays).
- **Owner-confirmed PASS:** signed-in on/off check (see the later uAssets entry above).

Personal release 0.1.6 is unchanged. The later Slice 10b and Slice 11 entries supersede this next-step note.

**2026-10-31 Slice 10a — Download image / Copy image (debug app; owner decisions):**
long-press a picture for **Download image** (an ordinary download: same confirmation,
Download folder and list) or **Copy image** (the picture itself on the clipboard; PNG, JPEG,
GIF or WebP up to 10 MB). GeckoView has no save-image call, so the app fetches the picture
again. **Horizon Shield decides that fetch first** (`CHECK`), exactly as the page's own image
request: Off for this site, private HTTPS rules, Balanced/Strict lists, and every redirect hop
again (at most 5). The fetch is anonymous, with **no cookies and no Referer**, and never
downgrades to plain HTTP. Private tabs offer both. A private copy is marked sensitive and
deleted when the last private tab closes. Details: [`docs/IMAGE-ACTIONS.md`](docs/IMAGE-ACTIONS.md).
Focused **device PASS: 4/4** (real long-presses) with a server audit **19/19**: each app fetch
arrived once without cookie or Referer, and blocked targets never arrived. Protected profile
unchanged. Automated PASS: **131 JVM**, **171 host**, Shield **17 + 74**, lint 0 errors.
Full **device PASS: 231/231** phone tests, **26/26** server audits, restart **1/1 + audit**. Next: Slice 10b, optional *Ask where to save
each file*. Personal release **0.1.6 unchanged**.

**2026-10-31 BUG-092 follow-up (debug test tooling):** geometry fixtures now pin
font weight as well as scale and test both regular/bold text at 280dp/2x. Lazy
tab rows are scrolled into view before selected-state assertions. Every test
closes leftover private tabs, preventing an early failure from changing later
tests' browsing mode; a contained failing-JUnit regression checks this path.
The original geometry tests also pass with Bold text enabled before these changes,
so the historical width failures are not established as a browser-layout defect.
Focused phone checks **8/8 + 1/1 PASS**, protected profile unchanged.
No phone settings or personal release changed. See [accessibility](docs/ACCESSIBILITY.md).
First full run: **226/227**, sole failure logged as BUG-093 (HTTP test reading redirect
state before its target was awaited). The corrected test keeps exact HTTPS URL/error
checks and passes **4/4 + HTTP server audit**.
**Final device PASS (Bold text on): 227/227**, **25/25 server audits**, restart
**1/1 + audit**; protected profile files unchanged across the session. BUG-092/093
Verified/Closed; BUG-077 remains release UI-smoke tooling. Automated PASS: **124 JVM**,
**169 host**, Shield **17 + 66**, lint/debug build. Personal release **0.1.6 unchanged**.

**2026-10-30 Slice 6b — bookmark HTML import (debug):** Bookmarks → **Import…**
reads bounded UTF-8 Netscape bookmark HTML locally, previews additions/skips and
saves only after **Import and save**. Duplicates preserve existing bookmarks;
nested folders flatten to one level. Unsafe and separate-network URLs are skipped;
no imported address is opened or downloaded. Cancel keeps the store unchanged.
The review also fixes BUG-087 (owner bookmark isolation in tests), BUG-088
(many folders hiding the list), and BUG-089 (migration recovery-copy integrity).
Details: [BOOKMARK-IMPORT.md](docs/BOOKMARK-IMPORT.md).
**Device PASS:** 215/215 phone tests, 23/23 server audits, restart 1/1 + audit;
protected profile unchanged. Separate bookmark guard lifecycle 1/1 PASS and refusal
before JUnit verified. Automated PASS: 119 JVM, 162 host, Shield, lint/debug build
and merged-release checks. BUG-087–090 are Verified/Closed (090 corrects legacy
test-wrapper runner integration). The real system picker round trip remains an
owner check.
Personal release **0.1.6 is unchanged**; these changes are in debug.

**2026-10-29 Slice 7c — per-list controls (debug app):** Shield panel → Enabled filter
lists lets you switch EasyList, EasyPrivacy and Fanboy’s Annoyance List on/off. At
least one ads/tracker list stays on. Disabled lists are neither used nor downloaded;
turning off Fanboy returns Strict to Balanced. Selection is saved, applies to all
tabs, and can be changed from normal tabs only. Switching never reloads a page or
stops media. Details and verification: [list selection](docs/SHIELD-LIST-SELECTION.md).
BUG-084 also verifies each bundled engine’s digest before startup/rollback.
The personal release 0.1.5 has not been rebuilt for this slice.
**Device PASS (2026-10-30):** 201/201 phone tests, 21/21 server audits and restart
1/1 + audit; protected profile files and original filter choices restored.
Automated PASS: 92 JVM tests, 155 host tests, Shield checks, lint/debug build and
all six merged-release recipes. BUG-084/085/086 are Verified/Closed. Details:
[`HANDOFF.md`](HANDOFF.md).

**2026-10-30 Slice 8 — request inspector (debug app):** Shield panel → **Open request
inspector** lists Horizon Shield's decision (Blocked, Replaced, Allowed, Off for this site,
private-tab HTTPS upgrade/block) for each request the current tab makes while it is open:
newest first, up to 200, with type, first-/third-party and only the scheme plus site (no
path, query, port or subdomain). Opening never reloads; **Reload page** shows a load from
the start. Pause, Clear and Close; switching or closing the tab clears it. In memory only,
private tabs included. Allowed means Shield let it through, not that the server answered; no
rule attribution, cosmetics or tab-less requests. Details:
[`docs/REQUEST-INSPECTOR.md`](docs/REQUEST-INSPECTOR.md).
**Device PASS (2026-10-30):** 225/225 phone tests, 25/25 server audits, restart 1/1 + audit;
protected profile unchanged. Automated PASS: 124 JVM, 169 host, Shield 66, lint 0 errors.

**2026-10-30 Slice 9 — third-party cookies (debug app; owner decisions):** embedded content
from other sites keeps Gecko's cookie isolation by default (a separate cookie jar per site
you visit), now set explicitly. Shield panel → **Block all third-party cookies** (off by
default) refuses them entirely, for normal and private tabs, for pages loaded after the
change. It can break embedded sign-ins, comments, captchas and some payment checks.
Details: [`docs/THIRD-PARTY-COOKIES.md`](docs/THIRD-PARTY-COOKIES.md).

**2026-10-29 Slice 7a — Use previous lists (debug app):** Shield panel → Filter lists has
**Use previous lists** when a last-known-good set exists. It switches to the earlier
download (or, after only one download, the lists bundled with the app) without reloading
pages, keeps that choice after a restart, and a second tap goes back. The next update
check can install newer lists again. No new list, host or permission. Details:
[`docs/FILTER-UPDATES.md`](docs/FILTER-UPDATES.md).

**2026-10-29 Slice 7b — Horizon Shield Strict (owner-approved):** Shield panel →
**Protection level**: Balanced (default) or **Strict**, which adds the bundled
**Fanboy's Annoyance List** (social widgets, pop-ups, notification prompts, cookie
banners; hiding is not consent). One level for every tab, private included; saved and
applied before the first page after a restart; switching never reloads pages or stops
media. Fanboy's list updates from `easylist.to` only while Strict is on. Details:
[`docs/SHIELD-STRICT.md`](docs/SHIELD-STRICT.md). Also fixed: BUG-082/083 (Shield status
and site controls vanishing after many failed tabs or a Shield restart). Personal release
**0.1.5** carries all of this and is installed ([`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md)).

**2026-10-29 Slice 4 — reopen closed tabs:** the tab switcher
offers Undo close and Recently closed. Up to 25 normal URLs remain in memory for this
process; private tabs contribute nothing and cannot access the list. Reopen makes a new
protected normal tab without forms, POST bodies, history stacks or media state.
See [REOPEN-TABS.md](docs/REOPEN-TABS.md). Device PASS: **184/184** phone tests,
**20/20** audits and restart **1/1 + audit**, protected profile unchanged. Available in debug;
the daily release 0.1.4 remains unchanged.

**2026-10-29 Slice 3 — page sharing:** Tools → Share offers Android's share sheet,
Copy link, Copy clean link and Copy title + link for a loaded web page. Cleaning is
local, optional and uses reviewed desktop rules; unknown parameters remain intact.
Private tabs disclose sharing and mark clipboard copies sensitive. No new dependency
or network endpoint. See [page-sharing details](docs/PAGE-SHARING.md).
**Device PASS:** full suite 179/179, 18/18 runner audits plus the sharing audit 4/4,
restart 1/1 + audit; focused sharing tests 5/5. Protected profile files unchanged.
**Automated PASS:** JVM 90/90, host 150/150, lint/build at baseline.
The daily release 0.1.4 does not include Slice 3; it is available in the debug app.

**2026-10-29 personal release 0.1.4** is installed over 0.1.3, with the same key and the
profile kept. It carries Slices 1–2: page dialogs and form pickers, the long-press link/image
menu, and **no Android text actions (Ask Gemini …) in private tabs** (owner decision; Copy,
Cut, Paste and Select all stay).
- **Checks passed:** preflight, `check_release_clean.py` CLEAN, YouTube canary 5/5, and Shield
  active on first launch.
- **Release acceptance:** the owner's manual run passed (`phone-0.1.4/acceptance.json`):
  10/10 Shield controls, zero unapproved endpoints, exact candidate/signer match.
  UI smoke remains open as BUG-077. Details:
  [`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md).

**2026-10-29 long-press menu for links and images (desktop-parity Slice 2):** long-press a
link for **Open in new tab**, **Open in private tab**, **Copy link** and **Copy link text**.
Long-press an image for **Open image in new tab** and **Copy image address**. `mailto:` and
`tel:` links copy the bare address or number.
- **Trusted heading:** the menu names the link's host itself, with page text shown as bounded
  plain text.
- **What can open:** only links the address bar would open (`javascript:`, `data:` and
  similar get no menu; `.onion`/`.i2p` are copy-only).
- **Background tabs:** a new tab opens unselected after the current tab and loads only when
  you switch to it, with no Referer, so nothing plays in the background.
- **Private tabs:** they open only private tabs, and their copies are marked sensitive.
- **Text selection:** Copy / Select all / Paste was already provided by GeckoView's own
  selection toolbar and is unchanged.

Details and limits: [`docs/LINK-MENU.md`](docs/LINK-MENU.md). Download image and Copy image
were added in Slice 10a ([`docs/IMAGE-ACTIONS.md`](docs/IMAGE-ACTIONS.md)).
Fixture: `tools\fixtures\context_server.py` (port **8724**), audit `verify_link_menu.py`.
Verification (2026-10-29, Pixel 9a / Android 17):
- **device PASS:** `PageContextMenuTest` 9/9 with real long-presses, plus its server audit
  27/27. The audit shows the background tab loaded only after Switch, with no Referer, and the
  private open carried no normal cookies. Full phone suite **174/174** with **18/18 audits**.
- **automated PASS:** JVM 86/86 and lint at baseline.
- **owner-confirmed PASS (debug build):** a long-press on a real site, an image opened in a
  new tab, and copy and paste from a private tab.

**2026-10-28 page dialogs and form pickers (BUG-078, desktop-parity Slice 1):** pages can
now ask you things. Before this, every prompt was silently dismissed: selects, date/time and
colour fields and file inputs never opened, `confirm()` was always false, and HTTP sign-in
was refused. VOID HORIZON now shows its own dialogs:
- `alert`, `confirm` and `prompt` dialogs
- choice lists for selects
- date, month, week, time and datetime pickers, plus a colour picker
- the Android file picker for uploads
- **Stay / Leave** for unsaved pages
- **Send the form again?**
- a sign-in dialog for HTTP authentication

Each dialog names the tab's site itself. Page text is bounded plain text, and from the second
dialog on a page you can block more. A background tab's dialog waits until you select it, and
dialogs never pause audio. Uploads give the page an app copy of only the file you picked; the
copy is deleted after the next page, on tab close and at startup. Credentials are never saved.
Details, limits and commands: [`docs/PAGE-PROMPTS.md`](docs/PAGE-PROMPTS.md).
Fixture: `tools\fixtures\prompt_server.py` (port **8723**), audit `verify_page_prompts.py`.
Verification (2026-10-29, Pixel 9a / Android 17): `PagePromptsTest` 15/15 plus its server
audit 26/26, and the full phone suite 165/165 with 17/17 audits (device PASS). JVM 79/79 and
lint at baseline (automated PASS). Owner-confirmed PASS: a real file upload through the
Android picker and a real site's dropdown. Not owner-checked yet: a real site's date field and
HTTP sign-in (fixture only).

**2026-10-27 night: personal release 0.1.3** (GeckoView 159) installed over 0.1.2 with the
same key and profile kept; Shield active on first launch. Release acceptance on the owner's
profile PASS (10/10 Shield controls, 0 unapproved endpoints). The release UI smoke tool fails
when the remaining tab is not a New Tab (BUG-077, tooling; `docs/PERSONAL-APK.md`).

**2026-10-27 GeckoView 159 + YouTube ad regression checks:**
- **Engine:** GeckoView **159.0.20261022150525** (Firefox 159, MFSA 2026-118 security
  fixes). 24/24 engine prefs retained; notices regenerated.
- **BUG-073 (high):** updating a 158 profile left the built-in Shield user-disabled in
  the engine, so every page waited behind "Shield did not start". The app now
  re-enables only engine-set USER/APP flags on its own built-in and fails visibly at
  once on any other flag (GAP-GK-10). BUG-074/075 (test/fixture) and BUG-076 (stale
  "controls disconnected" notice after a reconnect) are fixed too.
- **YouTube checks** (`docs/YOUTUBE-CANARY.md`): Layer 1 runs in `npm test` (34 sourced
  cases against the bundled and today's lists, scriptlets executed offline). Layer 2 is
  `.\tools\canary\Invoke-YouTubeCanary.ps1`. It plays the owner-approved videos muted in
  the separate `com.voidhorizon.browser.canary` build ("VH Canary", throwaway data) and
  never touches the release or debug apps.
- **Phone:** full suite **150/150 + 16/16 audits**, restart 1/1, owner profile
  unchanged; canary **5/5 PASS** (no ad seen in 5 plays); fresh-profile self-traffic
  **0 unapproved** endpoints (easylist.to + two approved Mozilla hosts).

**2026-10-25 BUG-035/045 closed:** no open bugs remain. Both were test-reliability
investigations; the browser, engine, Shield and personal release 0.1.2 are unchanged.
- **BUG-045:** "No compose hierarchies found" means the Activity was not RESUMED at
  query time. Compose ui-test counts only resumed roots. A new phone regression
  reproduces this on demand and proves the readiness wait handles it. The app never
  pauses itself on cold start.
- **BUG-035:** the historical timeout was a cross-site (Fission) frame that the
  engine fetched but never parsed. Shield, app code and the Android freezer are ruled
  out; it is tracked as engine gap **GAP-GK-9**.
- **New probe:** `FramePageStopProbeTest` runs each process scenario once in full
  runs; selecting the class explicitly runs about 170 loads (`--class-name
  com.voidhorizon.browser.FramePageStopProbeTest`). Full runs now include the
  `frame_probe` server audit (`tools\fixtures\verify_frame_probe.py`).
- **Phone:** full suite **149/149 + 16/16 audits**, restart 1/1 + audit; probe stress
  150/150 loads with 0 stalls. **Host:** 147/147.

**2026-10-25 catch-up:** the phone-suite runner now requires fresh instrumentation
XML for every batch (BUG-072). It refuses missing/stale reports, inconsistent
counters, failures/errors, zero executed tests and mismatched focused-test identities.
It totals all reports and retains HTTP restart XML separately under `restart-results/`;
`summary.json` records PASS/FAIL and any validation failure. Run it with
`python tools\release\run_phone_suite.py --output logs\phone-NEW`.
Host verification: **143/143**, including 18 evidence regressions. The browser and
personal release 0.1.2 are unchanged. Phone: **143/143 + 15/15 server audits**,
HTTP restart **1/1 + audit**; corrected runner follow-ups **6/6 accessibility,
4/4 search, 1/1 restart + audit**. Four protected profile files unchanged across
all batches; fixtures/mappings removed. BUG-035/045 did not recur and remain
test investigations. Exact evidence and the initial validator refusal are in HANDOFF.
**Owner-confirmed PASS (BUG-005):** usual YouTube videos on 0.1.2 start without
pre-roll, playback is audible and Stop works. Other ad formats and broader media
lifecycle checks retain their existing evidence limits.

**2026-10-23 Tools menu in portrait (owner request):** portrait now uses the same
compact layout as landscape, which leaves more of the screen for the page. Below the
address row is a single line: the Horizon Shield status (tap it for details) and
**Tools ▾**. Tools opens **Shield details**, Search, ☆/Bookmarks, History,
Permissions, Find and Downloads. **Hide tools ▴** or Back closes it. See
[`docs/ACCESSIBILITY.md`](docs/ACCESSIBILITY.md). Phone tests that tap a tool open
Tools first (`androidTest/.../ToolsMenu.kt`); the toggle's test tag is now `tools_toggle`.
Personal release **0.1.2** with this change is installed over 0.1.1 (same key, profile kept,
preflight + release acceptance PASS); see [`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md).

**2026-10-23 personal APK work:** Gecko security build `158.0.20261021001945`
replaces the older engine (BUG-063); all 24 configured preferences still exist and
declared POM dependencies are unchanged. See [personal installation](docs/PERSONAL-APK.md).
Release R8 build, signature/packaged preflight and phone acceptance PASS. Installable
personal APK: `logs/personal-release/Void-Horizon-0.1.0-arm64-fixed.apk` (197,049,179 bytes).
It is installed beside debug, with its own profile. Preserve the signing directory
described in `docs/PERSONAL-APK.md` for compatible updates across your own devices.
New `tools/release/run_phone_suite.py --output logs/phone-new` runs the full debug
suite plus server audits and verifies the four owner profile files are unchanged.
BUG-062 makes release acceptance reject missing startup or memory measurements.
BUG-064/065 correct release resource/source assumptions; BUG-066 fixes a real R8
SnakeYAML startup crash; BUG-067 handles Android's shortened Activity log names.
Final verification: **135/135 phone tests, 15/15 server audits** (expanded rapid-seek
audit corrected in BUG-068), HTTP restart **1/1 + audit**, **119/119 host tests**;
lint/JVM/debug and production R8 builds PASS. Saved owner profile files unchanged.

What works on the phone (Pixel 9a, Android 17):

**2026-10-18 audit:** release metadata/privacy preflight and a concrete signing,
phone-verification and rollback plan are in [`docs/RELEASE-PLAN.md`](docs/RELEASE-PLAN.md).
This audit created no release key or APK/AAB. The merged release manifest, backup
resource selection and Shield assets can be checked without packaging a release:
`python tools\release\audit_release.py` after the metadata tasks listed in that plan.

Verification: lint (0 errors; 7 existing warnings, 2 hints), 64 JVM tests, debug build,
17 Shield engine checks + 30 Node tests, release metadata audit and seven negative
policy tests PASS. Phone: **130/130**, all **15 server audits**, and a separate
HTTP restart-expiry **1/1** PASS. Saved tabs/bookmarks/downloads/history hashes
unchanged. BUG-054/055 closed; release/R8 and new owner sensory checks remain open.

**Landscape viewing (BUG-056):** short, wide windows use a compact Shield status
row and a **Tools ▾** button. Tap the status for Shield details; expand Tools for
Search, Bookmarks, History, Permissions, Find and Downloads. **Hide tools ▴** or
Back restores page space. Address/navigation controls stay available; page sessions
stay attached during reflow. Large text and expanded tools remain scrollable.
Device verification and sensory limits are recorded in
[`docs/ACCESSIBILITY.md`](docs/ACCESSIBILITY.md).

Pixel 9a / Android 17: **20/20** related phone tests, both rotation/resize server
audits and **64** app JVM tests PASS; lint/debug build PASS. Four saved-profile
hashes unchanged. BUG-056 and fullscreen-test readiness BUG-057 closed.
**Owner-confirmed (2026-10-18):** audio continues through portrait → landscape →
portrait on the landscape fix.

**Local build-input bundle:** [`docs/SOURCE-BUNDLE.md`](docs/SOURCE-BUNDLE.md)
describes a deterministic archive of an explicit committed snapshot, hash-verified
filter/npm inputs and Gecko provenance. Its offline Windows x64 Shield rebuild
checks byte-identical assets in a disposable copy. This is host tooling, with no
app/network/profile change; full upstream sources and release distribution remain
separate work.

**Release preparation:** [`docs/RELEASE-PREPARATION.md`](docs/RELEASE-PREPARATION.md)
adds a source-acquisition inventory (122 Maven modules, 119 Maven notice components,
17 npm inputs with declared exact commits) and a read-only candidate APK preflight.
The existing debug APK is correctly refused as a release candidate. The next
[npm source acquisition](docs/NPM-SOURCE-ACQUISITION.md) retains six pinned upstream
archives: 17 manifests and 16 published licence files match; 25 TypeScript content
checks match. Host tests **76/76 PASS**, including archive-checker BUG-059 and
BUG-060 (the preflight now accepts AGP's generated `assets/dexopt/baseline.prof`
pair that every minified release APK carries). Compiled-output correspondence,
Maven/Gecko source acquisition and release phone acceptance remain open.

**Check for engine update (2026-10-23):** New Tab → under **Licences & notices**, the
installed GeckoView version and a **Check for engine update** button. Only on a tap, one
anonymous request to `maven.mozilla.org` for GeckoView's version list says whether a newer
engine exists. The engine ships inside the APK, so updating means a new VOID HORIZON build
installed over this one. Details: [`docs/ENGINE-UPDATE-CHECK.md`](docs/ENGINE-UPDATE-CHECK.md).
Phone: 5/5 tests incl. one real request; self-traffic 0 unapproved. Shipped in the
personal release **0.1.1** (installed over 0.1.0, release acceptance PASS; `docs/PERSONAL-APK.md`).

**2026-10-23 Claude Code audit of Codex's personal-APK work:** BUG-069 (signing and
phone-suite safety checks were `assert`s that `python -O` removes; `*.p12` now
git-ignored), BUG-070 (release harness lost unapproved-endpoint evidence) and BUG-071
(provenance tool could not verify Android-only Gecko releases) fixed. The shipped
GeckoView 158.0.2 now verifies: hg ↔ lando ↔ GitHub `FIREFOX-ANDROID_158_0_2_BUILD1`,
4/4 Mozilla signatures incl. the shipped AAR ([details](docs/MAVEN-GECKO-SOURCES.md)).
**125/125** host tests.

**Release acceptance harness (2026-10-19):** [`docs/RELEASE-ACCEPTANCE.md`](docs/RELEASE-ACCEPTANCE.md).
`tools\release\release_acceptance.py --mode dry` checks the phone path against the
installed debug app without launching it or touching its profile; `--mode release` runs
launch/readiness, a `VIEW`-opened fixture with server-side prevention audit, PSS and
self-traffic on an approved, preflighted candidate only. Blocked controls are generic
EasyPrivacy paths proven against the candidate's own `engine.bin`. Fixtures use ports
8721/8722. Dry run on the Pixel 9a: `DRY_PASS`, profile unchanged; 112/112 host tests.

**Maven/Gecko source provenance (2026-10-19):**
[`docs/MAVEN-GECKO-SOURCES.md`](docs/MAVEN-GECKO-SOURCES.md). The GeckoView POM
revision maps to git `3c71aeac…` / tag `FIREFOX_158_0_BUILD2` through three agreeing
sources; Mozilla's signatures on the shipped AAR, its POM/module/sources, release
checksums and the full Firefox 158.0 source tarball verify against a pinned key; 314 of
317 published GeckoView Java sources are byte-identical in that signed tree (3 generated,
0 different). 72 Maven source JARs are bound to the shipped binaries by repository
checksums (4,498 of 4,830 declared source files at exact paths; gaps itemized). Host
tooling only, **98/98** tests; native rebuilds and distribution decisions remain open.

**2026-10-19 audit (Claude Code):** Codex's BUG-054/055/056 app changes re-verified
on the phone, 12/12 + permission-startup server audit 5/5. The landscape fixture now
listens on **8720** (BUG-061); **8719 must stay unused** because LoadErrorTest and
HistoryTest need a refused connection there. Full connected suite with every fixture
(8711–8718 + 8720): **135/135**, all 15 server audits and the HTTP restart batch PASS;
saved-profile hashes unchanged.

- **GeckoView engine** (owner decision 2026-10-12; evidence in
  [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) §5–7), one `GeckoRuntime`
  owned by the app.
- **Tabs:** the number button at the right of the address bar opens the tab
  switcher (select, close ✕, **New tab**; up to 32 tabs). Links with
  `target=_blank` and `window.open` open in a new tab, which Back closes again
  to return to the page that opened it. Switching tabs never reloads a page or
  stops its media; closing a tab stops anything it was playing. **Normal tabs
  restore after restart:** addresses, titles, order and selection return. The
  selected page reloads after Shield is ready; other pages wait until selected.
  Page history, forms, scroll position and playback state are not restored.
- **Licences & notices:** on the New Tab page, lists every shipped third-party component
  by licence (version, source, attribution) with the full licence texts, offline
  ([`docs/THIRD-PARTY.md`](docs/THIRD-PARTY.md)). Generated by `tools/licenses/make_notices.py`.
- **Bookmarks:** ☆ beside the search setting saves the current page (★ removes
  it); **Bookmarks** opens the manager: open, open in a new tab ⧉, rename ✎,
  delete ✕, and a filter once there are more than five. Stored only on the
  phone (`files/profile/bookmarks.json`, excluded from backup); only ordinary
  web addresses are accepted. A damaged file is kept aside, never deleted.
  **Folders** (Slice 6a): **New folder**, one level plus **Unfiled**; chips switch
  between All / Unfiled / a folder; ✎ edits the title and the folder; deleting a
  folder moves its bookmarks to Unfiled. The first folder upgrades the file to
  schema 2 and keeps the old file as `bookmarks-v1-backup.json`. **Export…**
  writes standard Netscape bookmark HTML to a file you choose in the Android file
  picker. See [`docs/BOOKMARK-FOLDERS.md`](docs/BOOKMARK-FOLDERS.md).
- Each tab has an **address bar**, back / forward / reload / stop, a
  progress bar, and system back walking the page history.
  - Bare domains open over **HTTPS** (Gecko HTTPS-only mode is on); `localhost`
    and `127.x` open over http.
  - `.onion` / `.i2p` → "needs a separate network/browser" message; never searched.
  - `javascript:`, `data:`, `file:`, `intent:`, `about:` … are refused.
  - **Search:** words/phrases search over HTTPS when you press Go; typing alone
    sends nothing. Tap **Search: DuckDuckGo** (in Tools) to choose DuckDuckGo
    (default), **Bing** (run by Microsoft; owner decision 2026-10-30) or Disabled;
    the local preference survives restart. Changing it does not reload the
    current page or interrupt its media.
  - **Local suggestions** (Slice 5, on by default; owner decision 2026-10-30):
    while you edit the address, up to five rows under the bar offer matching
    addresses from your bookmarks (first) and the last 90 days of normal-tab
    history. Before you type past the host, history offers site roots
    (`you` → `youtube.com`). Addresses only, never titles; matching happens on
    the phone and a tap opens the row. Never in private tabs. Switch: **Suggest
    from bookmarks and history** in Search options. See
    [`docs/ADDRESS-SUGGESTIONS.md`](docs/ADDRESS-SUGGESTIONS.md).
  - **Inline completion** (2026-11-26, as in Brave; on by default): typing `yo`
    fills in `youtube.com` in the bar with the added part highlighted, from the
    same local matches as the first row (a leading `www.` or mobile `m.` is
    skipped, so `you` also finds `m.youtube.com`). **Go** opens that bookmark/history
    address; type over it or press Backspace to ignore it. Only single typed
    characters complete; pastes are taken as they are. Never in private tabs;
    nothing is sent while typing. Switch: **Complete addresses as you type** in
    Search options.
  - **Paste and go** (2026-12-01, as on desktop): long-press the address bar; while the
    clipboard holds text, Android's text toolbar offers **Paste and go** (on a narrow
    toolbar it can sit under ⋮). Only that tap reads the clipboard (Android may show its
    "pasted from your clipboard" notice). The text is cleaned as in Chrome (a link that
    wrapped across lines joins back up, spaces collapse) and submitted exactly as if typed
    and Go pressed: addresses open (HTTPS first), other text searches, `.onion`/`.i2p` is
    refused with the usual message. Over 4,096 characters is refused with a notice. The
    copied text is never shown in the menu or logged. Private tabs work the same and
    record nothing.
  - Malformed explicit HTTP(S) URLs show a local error instead of becoming
    search queries. Malformed, encoded, trailing-dot and Unicode `.onion` /
    `.i2p` input remains local (BUG-006).
  - Links to other apps (`intent:`, `market:`, `tel:` …) are blocked, never
    auto-launched. Popups open in a protected new tab (same-tab fallback at the tab limit).
  - One tap on the address bar selects the whole address, so typing replaces
    it (BUG-014).
  - **Failed loads** show a notice instead of a blank page: no connection,
    address not found, site not responding, untrusted certificate, no secure
    (HTTPS) version, redirect loop, or an engine error number — with **Retry**
    and **Dismiss** (BUG-015). Certificate errors have no bypass.
    **Routers and other local devices (BUG-110):** on Android 17 the first visit to a local
    address (a private IP such as `192.168.x.x`/`10.x.x.x`, link-local, or a name such as
    `*.lan`/`*.local`) waits about 40 s and then explains that Android blocks the app from the
    local network. **Allow** opens Android's Nearby devices prompt (nothing asks at startup);
    once granted, the address loads again. If refused, the notice names the Settings path
    (Apps › VOID HORIZON › Permissions › Nearby devices). Many such devices serve HTTP only:
    when HTTPS to a local address is refused, reset or times out, the notice offers **Open
    over HTTP**. Nothing is sent in plaintext before that tap; the page then shows **Not
    secure** and Horizon Shield stays on. Certificate errors, public sites and private tabs
    never get it. After one visit, address completion opens `http://192.168.88.1/` directly.
    The Android permission covers the whole app; a website's own requests to local devices
    still meet the engine's local-network check, which the app keeps answering with deny
    (unchanged code; not separately re-tested on the phone for BUG-110).
    **HTTP-only sites (owner-approved 2026-10-15):** a normal tab's HTTPS-only
    failure shows a local warning with the origin and **Allow HTTP until browser
    restart (normal tabs)**. A tap allows that origin in other normal tabs/reloads
    for the browser process lifetime; closing a tab/backgrounding does not reset it.
    Other origins/ports still need consent; Shield stays active. Loaded HTTP shows
    **Not secure · HTTP connection is not encrypted**. Private tabs offer no HTTP
    exception: Gecko shares this permission across modes, so Horizon Shield
    redirects every private `http://` request to `https://` (and cancels `ws://`)
    even when a normal tab allowed that origin (BUG-050). `http://` links to sites
    with HTTPS therefore still open in private tabs (BUG-052); if HTTPS fails, the
    tab explains that private tabs never fall back to HTTP. Without an active Shield,
    private `http://` navigation is refused. Existing loopback fixtures remain supported. The engine's anonymous
    HTTP timeout probe is disabled; secure failures can take longer. Details:
    [`docs/HTTP-EXCEPTIONS.md`](docs/HTTP-EXCEPTIONS.md).
    Verified on the Pixel 9a: 122/122 full phone tests, all 14 fixture audits and
    a separate restart-expiry check PASS; BUG-050/051 closed. No release/R8 or
    new owner sensory result is claimed.
- **Horizon Shield** runs as a built-in Gecko extension and is attached
  **before the first page loads**. Engine: **Ghostery adblocker** (MPL-2.0)
  with bundled **EasyList + EasyPrivacy** (about 110,000 network and 24,000
  cosmetic filters) — it blocks ad and tracker requests (including redirect
  hops, WebSockets and service-worker requests) and hides ad elements. It
  works offline from first launch with its bundled baseline; the approved list
  updater is described below. Debug builds
  add a few rules for the test fixtures. Tap **Shield details** for the actual
  site mode, observed request count and bundled list versions, with Gecko's
  tracker/security data shown separately. **Turn off/on for this site** is
  scoped to the registrable domain (including private hosting suffixes),
  saved locally for normal browsing and excluded from private sessions.
  It never reloads the page automatically; **Reload this page** applies it to
  already loaded content when you choose. Same-origin SPA URL changes keep
  the controls and document count. **YouTube (Shield 0.4.0):** uBlock Origin's
  YouTube rules and scriptlets (GPL-3.0, owner-approved) remove ad data from
  YouTube's player before the page reads it. They run as page-world scripts at
  document start, only on YouTube hosts, and follow "Off for this site" (private
  sessions keep them). Since 2026-10-31 they also follow **Remove YouTube video
  ads** (Shield panel → YouTube, **on by default**). If YouTube refuses to play
  while you are signed in, turn it off and reload. Video ads may then play, but
  EasyList/EasyPrivacy and uBO's YouTube network rules stay on
  ([`docs/YOUTUBE-VIDEO-ADS.md`](docs/YOUTUBE-VIDEO-ADS.md)). **List updates (Shield 0.5.0):** EasyList and
  EasyPrivacy update from `easylist.to` inside the app — automatically when
  they are older than their 4-day period (only while the app is open), or with
  **Check for updates** in the Shield panel; **Automatic updates** can be
  switched off. Downloads are size/time-bounded, validated, parsed off the
  request path and swapped in atomically; a bad download never replaces working
  lists, and a damaged saved update falls back to the previous one, then to the
  bundled lists. Details: [`docs/FILTER-UPDATES.md`](docs/FILTER-UPDATES.md).
  Strict (Fanboy's Annoyance List) is opt-in in the panel ([`docs/SHIELD-STRICT.md`](docs/SHIELD-STRICT.md)).
  **uBlock filters (Shield 0.6.0):** uBlockOrigin/uAssets' main list (GPL-3.0) is in both modes and
  updates from `ublockorigin.github.io` with the other lists. Its scriptlets run on any site its rules
  name (registered at the page's own request, before the page's scripts; percent-encoded arguments, and
  `trusted-` scriptlets only from uBlock's own list), following Off for this site; procedural `#?#`
  rules hide elements. Its YouTube rules are left out (YouTube uses the reviewed subset above).
  **Pop-up rules (Shield 0.7.0, BUG-113):** the lists' `$popup` rules run in a separate small engine that
  judges only page-opened windows against the opener page: before the tab exists (the app asks Shield), and
  for a fresh pop-up's first navigation and redirects (Shield cancels it and closes that tab). Off for the
  opener's site turns them off. Not yet: a switch for uBlock filters.
  If Shield fails to start, pages don't load until you **Retry** or explicitly
  choose **Browse without Shield**. A missing site-control connection also
  times out; that explicit choice can release the pending page (BUG-013).
- The VOID HORIZON launcher icon, generated from the desktop artwork
  (owner-confirmed on the home screen and in App info, 2026-10-12; themed
  icons are off on the owner's phone, so the monochrome layer is unconfirmed).

- **Background playback (BUG-016):** page audio/video you start keeps playing
  when you leave the app or turn the screen off. A media card/notification
  offers pause/play and **Stop** (Stop really stops). Headphones unplugged →
  pause; calls and other apps take audio focus as usual. A foreground service
  runs only while media is active (released 10 min after pausing); swiping the
  app away stops the media; nothing ever resumes on its own. On YouTube, a small
  page script keeps YouTube from pausing itself when the app is in the background.
  It also refreshes the site's independent idle guard at a natural background video
  end (BUG-105 candidate); it does not call Play or choose the next video. When hidden
  media ends by itself on any site (also when the engine reports the end only as a pause,
  BUG-125, debug app only so far), the media card and service stay for up to 45 s so the
  page's own next track can start, and that page's timers keep running during the wait (it can
  briefly see itself as visible); Stop or Pause there ends the wait and keeps that next
  track silent while the app is hidden. Automated
  tests now use background-only mode by default; explicit screen-off runs require
  the owner to unlock afterward. Live long-session acceptance remains pending.

- **Lock-screen / media-card controls:** ⏮ and ⏭ are the page's own previous/next
  track when the page offers them (Media Session API). Otherwise they skip back /
  forward 10 seconds when the page can seek. A seek bar appears when the page
  reports its position, and ■ Stop is on the card. Plain `<audio>`/`<video>` gets
  skip and seek bar. Pages that declare no extra handlers get the engine's default
  seek controls (BUG-026). **YouTube finite videos:** a local page script adds
  10 s backward/forward seek handlers and position reports (the seek bar) for
  YouTube's own video.
  It changes the current video's position and preserves any page-provided
  previous/next track handlers. It never starts playback or fetches anything;
  live/unloaded videos get no synthetic seeking. This media support stays active
  with Shield Off. See [`docs/MEDIA-CONTROLS.md`](docs/MEDIA-CONTROLS.md) for
  verification status and limits.
  Controls only ever reach the tab that is playing, and after Stop nothing
  restarts; the inactive session clears its playback state and metadata (BUG-025).
  `.\tools\fixtures\Show-MediaSession.ps1` prints the app's own media
  session (actions, custom actions, position).

- **Fullscreen video (BUG-017):** a page's fullscreen fills the whole screen;
  the address bar, Shield strip and system bars hide (swipe to peek); landscape
  video turns sideways; Back leaves fullscreen first. Playback continues.

- **Downloads:** when a page offers a file, a dialog shows its cleaned name,
  size and site; nothing is saved until you tap **Download**. Files go to the
  phone's **Download** folder (Files app); a card shows progress with **Cancel**,
  and a cancelled or failed download leaves no partial file. App and program
  files (`.apk`, `.exe` …) carry a warning, and VOID HORIZON never opens any
  downloaded app/program file. The download reuses the page's own request (cookies,
  sign-in and Horizon Shield apply; a blocked download is never requested).
  Limits: keep the app open for long downloads (Android may pause a
  backgrounded app), one download prompt at a time, at most 20 active/queued transfers.
  **Ask where to save each file** (top of Downloads, off by default): after you tap Download,
  Android's save-as picker opens with the file's name; the file goes where you choose. Cancel
  there saves nothing; after 5 minutes without a choice nothing is saved. Private tabs follow
  the switch. Files saved this way are listed without Open/Delete
  ([`docs/DOWNLOADS.md`](docs/DOWNLOADS.md)).
  **Downloads** beside Find opens the list: active normal transfers have **Cancel**;
  up to 100 finished normal downloads keep name, bytes received, start time and outcome
  across restarts. **Remove entry** keeps the file; **Delete file** asks first and
  removes only that exact, still-owned file. **Open** hands a non-program file to an
  Android viewer after your tap (Android 10+); nothing opens automatically. Missing or
  changed files show a local error. Private downloads are never listed or journaled,
  but files you save remain on the phone. Their status card shows only in private
  tabs and is forgotten when the last private tab closes, which also declines an
  unanswered private download prompt (BUG-047). Earlier downloads are not scanned/imported.
  Details and older-Android limits: [`docs/DOWNLOADS.md`](docs/DOWNLOADS.md).

Downloads-list verification (2026-10-14): lint (baseline findings only), 57 unit
tests and debug build PASS. Final phone suite **108/108** and all **12 server
audits PASS**, including the new download-manager cases. Saved-tab and download-list
hashes unchanged by the run. BUG-038/039/040/041 verified; external viewer UI remains
an optional owner check. Long transfers still need the app kept open.

- **History:** **History** (next to Bookmarks) lists the pages you opened in
  normal tabs, newest first and grouped by day, one entry per address. Search
  it, tap an entry to open it, ⧉ opens it in a new tab, ✕ deletes just that
  entry, and **Clear history** (asks first) removes everything, including any
  damaged copy kept aside (tapping it also puts the keyboard away, BUG-027).
  Only pages that actually open in the tab are recorded (BUG-024): redirect
  hops, iframes, failed loads and downloads are not. Same-page address changes
  (e.g. YouTube moving between videos) are.
  Stays on the phone (`files/profile/history.json`, excluded from backup), at
  most 5,000 entries / 4 MiB, oldest dropped first. Pages cannot read it (no
  `:visited` lookups). Reopening the app reloads the selected tab, which
  counts as a visit. Details: `docs/HISTORY.md`.

- **Private tabs:** tab switcher → **New private tab**. A visible private label,
  isolated temporary cookies/site data, no saved private tabs or History; popups
  stay private. Private tabs share their temporary context, cleared when the last
  one closes. Normal cookies remain intact. Screenshots/task previews are hidden
  while any private tab is open. Private media uses a generic title and stops when
  its tab closes. Downloads you explicitly save remain on the phone; this does not
  make browsing anonymous. Details and verification: [`docs/PRIVATE-TABS.md`](docs/PRIVATE-TABS.md).

Private-tab verification (2026-10-13): lint/build and 44 unit tests PASS; full phone
suite 72/72 and seven fixture audits PASS. Actual background process kill + restart
checks private storage is gone and no private tabs/media return. Owner-confirmed
audible private playback is pending. Gecko network file logging is now disabled,
including debug builds; use the UID socket checker for engine traffic.

- **Camera, microphone and location permission controls:** **Permissions** below
  the search row. Blocked by default; **Ask for this page** enables one-use consent
  prompts for that tab's exact secure origin. Android app permission is required too
  (for location, Approximate is enough). Reload, navigation and restart reset the
  page choice; tab switches/backgrounding cancel pending requests; frames from other
  origins never ask. **Block and reload** explicitly stops authorized captures, a
  page's position watch and that page's media. Nothing is remembered for a site:
  Gecko's stored answers are removed at startup (before the first page loads), after
  each answer and on page commit (BUG-036). Location comes only from Android's
  LocationManager; the app contacts no location service. Site notifications remain
  blocked.
  Android grant and Block-and-reload revocation are **owner-confirmed** in a
  normal and a private tab (2026-10-14). Details: [`docs/SITE-PERMISSIONS.md`](docs/SITE-PERMISSIONS.md).
  **BUG-054 (2026-10-18):** if the startup permission check fails, returns no
  result or times out after 5 seconds, browsing stays paused with **Retry permission
  check**. Retry releases queued pages only on success; a late timed-out result
  cannot release them. Choosing to browse without Shield cannot bypass this check.
  An initial blank-page callback also preserves an address queued behind these
  checks (BUG-055).

Permission-slice verification (2026-10-14): lint/build PASS, 52/52 unit tests,
final full phone suite 84/84 and nine server audits PASS. BUG-032/033/034 fixed
and device regressions verified. One earlier shared search-fixture timeout is
tracked as BUG-035 (closed 2026-10-25: engine frame stall, GAP-GK-9).

Location-slice verification (2026-10-14): lint (baseline findings only), unit tests
and build PASS; LocationPermissionsTest 6/6 twice; full phone suite 90/90 and ten
server audits PASS (incl. `verify_location_permissions.py`); self-traffic 1 approved
endpoint, 0 unapproved; `check_gecko_prefs.py` 23/23. Real Android location grant and
Block-and-reload revocation **owner-confirmed** in a normal and a private tab
(see `docs/SITE-PERMISSIONS.md`).

- **Links and shared text from other apps:** choose VOID HORIZON in Android's **Open
  with** or **Share** sheet. Links (http/https only) open in a new normal tab and load
  with Shield attached; shared text shows a card with **Open**/**Search**, and nothing is
  sent until you tap. Never opens private tabs or replaces your current page; other
  schemes, types and oversized input are ignored. Details:
  [`docs/INCOMING-LINKS.md`](docs/INCOMING-LINKS.md).

Incoming-links verification (2026-10-14): lint (baseline findings only), 56 unit tests
(4 new) and build PASS; IncomingLinksTest 5/5 twice; full phone suite 95/95 and eleven
server audits PASS; real `adb shell am start` VIEW/SEND warm, after `am kill` and as a
fresh task. Opened links: 0 ad/tracker arrivals, one document. Shared links: never
requested before Open. Self-traffic 1 approved endpoint, 0 unapproved.

Sharing a link from a real app (the shared-link card) is **owner-confirmed**
(2026-10-14).

- **Find in page:** **Find** next to Permissions. As-you-type search with a match count,
  previous/next (wraps), match case and close; matches in frames count too. Local only,
  never stored; closes on navigation, tab switch and Back. Details:
  [`docs/FIND-IN-PAGE.md`](docs/FIND-IN-PAGE.md).
- **Appearance:** **Appearance** in the top bar: **Dark** (default), **Light** or **System
  default**. It sets the app's colours and the light/dark preference websites see; open pages
  switch without reloading. Saved locally.
- **Print selected text** (2026-12-05): select text with a long-press, then **Print** in the
  selection toolbar (right after Select all). Android's print dialog opens with the selected
  text as a plain PDF (11 pt, half-inch margins, page numbers): print it or **Save as PDF**.
  Selections over 100,000 characters print their start and say so. Also in private tabs
  (owner decision 2026-12-05; the job name is generic, and Android's print spooler holds the
  text while it prints). Never for password fields or where Copy is not allowed. The app
  sends nothing itself; Android's print service reaches the printer you choose. Printing a
  whole page as shown is not built yet. Details: [`docs/PRINT-SELECTION.md`](docs/PRINT-SELECTION.md).

Not yet: background-safe/resumable long downloads, site notifications, picture-in-picture,
bookmark import/export and folders. The media card's app icon is the VOID
HORIZON horizon glyph (BUG-023, `tools\make_notification_icon.py`).

**Responsive controls:** narrow windows and large text move address/tabs above
navigation buttons; secondary tools wrap, and Find uses a full-width query field.
When height is limited, scroll the controls area to reach more tools/notices;
the page keeps at least 35% of usable height. Start-page text scrolls too.
The tab switcher exposes selected state to accessibility services. App-only
280dp/2x text and real landscape checks run on the Pixel 9a; actual TalkBack,
switch access and system large-text/split-screen checks still need the owner.
Details: [`docs/ACCESSIBILITY.md`](docs/ACCESSIBILITY.md).

Accessibility-layout verification (2026-10-15): lint (baseline findings only),
57 units and debug build PASS; six focused phone tests, final full suite
**114/114**, and all **13 server audits PASS**. Saved tabs and download journal
unchanged. BUG-042/043 fixed; test fixes BUG-044/046 verified. BUG-045 (test root
seen while the Activity was paused) closed 2026-10-25 with a deterministic regression.

**Performance baseline (2026-10-15, Pixel 9a, debug build):** cold start shows
the first frame in ~0.7 s and is ready to browse (Shield attached) in ~1.7 s;
hot start ~35 ms. A blank New Tab uses ~660 MB PSS across the app's processes;
each open tab adds a Gecko content process (~100 MB). Repeated tab open/close
levels off (no per-round growth); idle CPU is under 1 % of one core in the
foreground and background. Media keeps playing while the address bar, Find,
Shield, Downloads and the tab switcher are used. Measure with
`.\tools\perf\Measure-Performance.ps1` (sets your saved tabs aside and restores
them byte-for-byte) and `PerformanceBaselineTest`. **BUG-049 fixed (2026-10-15):**
rejected backups never restore; native errors abort, staged restore bytes validate
before replacement, and failed recovery retains evidence. 25 fake-ADB cases and
a short phone run passed, with saved tabs/bookmarks/downloads/history unchanged.
Release/R8 and battery drain are not measured yet.
Details: [`docs/PERFORMANCE.md`](docs/PERFORMANCE.md).

**YouTube ads (BUG-005, fixed — awaiting your confirmation):** a CSP-faithful
fixture proves the ad fields are stripped before YouTube's own script runs,
and monetized videos started without a pre-roll on the Pixel 9a (2/2 signed
out, 3/3 signed in). YouTube
changes its ad delivery often; the uBO YouTube rules are a pinned snapshot that
ships with each app build (the in-app updater refreshes only EasyList and
EasyPrivacy; refresh the uBO part with `.\tools\shield\update-ubo.ps1`). Since
2026-10-31 the uBO filter files come directly from uBlockOrigin/uAssets at a
pinned commit; the scriptlet code stays Ghostery's conversion at the engine's
release. This is not a promise of ad-free YouTube. To see whether uAssets or a
newer Ghostery release would change the YouTube rules (exit 2, with the rule diff):

```powershell
Set-Location tools\shield
node ubo-freshness.mjs
Set-Location ..\..
```

Background-playback fixture check (fixture servers running, 8711/8712 mapped):
open `localhost:8711/media-bg.html?run=bg1`, tap **Play tone**, press Home,
then `python tools\fixtures\media_report.py --run bg1 --expect-playing-after 5`.

To refresh the uBlock Origin inputs (developer machine, then rebuild/test). Without
`-FiltersCommit` it pins the current uAssets master and prints the commit; the phone
suite and the YouTube canary follow any rule change:

```powershell
.\tools\shield\update-ubo.ps1
Set-Location tools\shield
npm run build
npm test
Set-Location ..\..
```

Phone check of the scriptlet path (fixture servers + ports 8711/8712 mapped as below):

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\scriptlet-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ScriptletTest"
python tools\fixtures\verify_scriptlets.py --since-file logs\scriptlet-start.txt
```

**Load-error / address-bar verification (2026-10-12):** lint 0 errors, unit
tests 21/21, phone suite 20/20 (incl. a real-tap select-all test and a refused-
connection Retry test); panel fixture audit PASS. DNS failure and expired
certificate notices observed by hand on the Pixel 9a. Debug APK 211,042,214 bytes.

**Search verification (2026-10-12):** lint (0 errors), unit tests 17/17,
instrumented phone tests 12/12; DuckDuckGo results visibly loaded on the Pixel
9a. Tests cover submit-only navigation, query encoding, the disabled mode,
local settings persistence, BUG-006, and settings keyboard dismissal (BUG-007).
Shield cold-load/exception/cosmetic fixtures still pass with 0 LEAKs; the
30-second idle socket check found only an approved Mozilla endpoint.
Debug APK: 211,030,308 bytes.

**Shield panel verification (2026-10-12):** lint/build PASS, 17/17 Android
units, 16/16 Node filter/policy tests, 18/18 normal phone tests and 1/1 isolated
control-failure test (Shield 0.3.4). Server logs prove
On → Off → On, another site and a private session remain independently
protected; Off persists over app restart. Cosmetics are hidden with On and
visible after loading with Off. Current debug APK: **211,038,410 bytes**.
Details, counter definitions and known limits: [`docs/SHIELD-PANEL.md`](docs/SHIELD-PANEL.md).

To reproduce the panel fixture tests (separate PowerShell windows for the
servers, one explicitly selected phone; ports 8711/8712/8713):

```powershell
python tools\fixtures\shield_fixture_server.py
python tools\fixtures\shield_panel_server.py
```

In the test window:

```powershell
$env:ANDROID_SERIAL = "<selected serial from adb devices -l>"
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb devices -l
& $adb reverse tcp:8711 tcp:8711
& $adb reverse tcp:8712 tcp:8712
& $adb reverse tcp:8713 tcp:8713
Get-Date -Format o | Set-Content -Encoding utf8 "logs\panel-final-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
python tools\fixtures\verify_shield_panel.py --since-file logs\panel-final-start.txt
& $adb reverse --remove tcp:8711
& $adb reverse --remove tcp:8712
& $adb reverse --remove tcp:8713
```

Check each exit status before dependent steps. The suite restores fixture site
choices and closes its own synthetic private session; it never clears profiles.
BUG-009's phone check also observes a navigation to IANA's reserved
`a.example.com` namespace. Fixture prevention evidence comes from the server,
not from the panel counter. Stop both project fixture servers after testing.

The BUG-013 fault test requires its own fresh instrumentation process. With
the same fixture servers/mappings active, run in one test window:

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\fault-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ShieldStartupFailureTest" "-Pandroid.testInstrumentationRunnerArguments.vhControlFault=true"
```

In a second window selecting the same phone, wait for `FAILED_WAITING_CHOICE`
from `& $adb shell run-as com.voidhorizon.browser.debug cat cache/vh-control-fault-stage.txt`.
Within 30 seconds, audit before signaling the test's explicit choice:

```powershell
python tools\fixtures\verify_shield_startup.py --since-file logs\fault-start.txt --stage waiting
if ($LASTEXITCODE -ne 0) { throw "Startup gate leaked" }
& $adb shell run-as com.voidhorizon.browser.debug touch cache/vh-control-fault-proceed
```

After the test passes, run the audit with `--stage continued`. It requires the
allowed image and all three intentionally unprotected targets to arrive.
Fault injection is debug-only; the normal suite checks protected startup instead.

### Rebuilding Horizon Shield (only when lists or Shield code change)

The generated Shield assets are committed, so a normal Android build needs
no Node. To refresh lists or change `tools/shield/src/`:

```powershell
.\tools\shield\update-lists.ps1          # optional: refresh EasyList/EasyPrivacy + SOURCES.json
Set-Location tools\shield
npm ci
npm run build                            # writes app\src\{main,debug}\assets\shield\
npm test                                 # engine tests against the shipped engine.bin
Set-Location ..\..
```

Then run the phone suite: start the fixture servers, map the ports, and run
`.\tools\spike\Invoke-AppCase.ps1 -Case <cold|redirect|redirect-nav|ws|sw|media|engine> -Run <id>`
plus `.\tools\spike\Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch`.
Licences: [`docs/THIRD-PARTY.md`](docs/THIRD-PARTY.md). To list the licence each shipped Maven
module declares (offline, from the Gradle cache), save
`.\gradlew.bat :app:dependencies --configuration releaseRuntimeClasspath --console=plain` to
`logs\release-deps.txt` with `Set-Content -Encoding utf8`, then run
`python tools\licenses\list_runtime_licenses.py logs\release-deps.txt`. GeckoView's POM brings
Media3, SnakeYAML and four Google Play services client libraries (WebAuthn; proprietary Android
SDK License) — a Phase 4 distribution question for the owner.

**Engine network policy:** certificate-revocation data and Gecko's tracker
lists are kept (Mozilla Remote Settings); Google Safe Browsing is **off by
default** and will become a visible opt-in. The only hosts the engine may
contact on its own are `firefox.settings.services.mozilla.com`,
`firefox-settings-attachments.cdn.mozilla.net` and
`content-signature-2.cdn.mozilla.net`; Horizon Shield itself contacts only
`easylist.to` (owner-approved 2026-10-14) and `ublockorigin.github.io` (uBlock filters, owner-approved
2026-12-01) for list updates. GeckoView is bundled, so the project
ships engine security updates itself — `.\tools\gecko\Get-GeckoRelease.ps1`
and the Gecko bump routine in `AGENTS.md` §10A / `CLAUDE.md`.

**Permissions:** `CAMERA` and `RECORD_AUDIO` are requested only after explicit
camera/microphone consent; Android's system dialogs need your participation.
`INTERNET`, `FOREGROUND_SERVICE` and
`FOREGROUND_SERVICE_MEDIA_PLAYBACK` (background media, BUG-016), plus
`ACCESS_NETWORK_STATE`, `WAKE_LOCK` and `MODIFY_AUDIO_SETTINGS` merged from
GeckoView (all normal, no prompts; the media notification is exempt from the
notification permission). The
debug APK is ~208 MB (arm64 only).

### Engine spikes (Phase 0, not part of the app)

`spike-webview/` (`com.voidhorizon.spike.webview`) and `spike-gecko/`
(`com.voidhorizon.spike.gecko`, GeckoView 158, arm64 only, ~200 MB debug APK)
are throwaway prototypes that measure what each engine lets an app block.
Results and the side-by-side comparison: `docs/ARCHITECTURE.md` §5–6.
They are driven from the PC (WebView shown; for Gecko add
`-Package com.voidhorizon.spike.gecko -Activity .GeckoSpikeActivity -Gate ready`,
optionally `-Private`):

```powershell
python tools\fixtures\shield_fixture_server.py          # separate window
adb reverse tcp:8711 tcp:8711
adb reverse tcp:8712 tcp:8712
.\gradlew.bat :spike-webview:assembleDebug
adb install -r "spike-webview\build\outputs\apk\debug\spike-webview-debug.apk"
$env:ANDROID_SERIAL = "<serial from adb devices>"
.\tools\spike\Invoke-SpikeCase.ps1 -Case cold -Run wv-cold-1 -Fresh
adb reverse --remove tcp:8711
adb reverse --remove tcp:8712
```

Cases: `cold`, `popup-auto`, `redirect`, `redirect-nav`, `media`, `sw`
(`-SwClient $false` for the control run), `ws`. A **LEAK** line means a
blocked request reached the fixture server. Server logs land in
`logs\fixtures\`, spike logs in `logs\spike\` (both git-ignored).

Engine self-traffic: `.\tools\spike\Get-UidTraffic.ps1 -Package <spike package>`
prints the bytes Android counted for that app on Wi-Fi/mobile (run
`adb shell dumpsys netstats --poll` first). Fixture traffic over `adb reverse`
is loopback and is not counted, so any increase is the engine talking to the
outside world on its own.

| | |
| --- | --- |
| Application ID | `com.voidhorizon.browser` (debug: `com.voidhorizon.browser.debug`) |
| Name on the phone | Release **VOID HORIZON** · debug **Void Horizon Debug** · canary **VH Canary** |
| minSdk / targetSdk | 26 (Android 8.0) / 37 (Android 17) |
| Toolchain | AGP 9.4.1 · Gradle 9.6.1 · Kotlin 2.4.21 · Compose BOM 2026.09.00 |
| Verified on | Pixel 9a, Android 17 (SDK 37) — install, launch, instrumented tests |

## Setup (Windows 11, PowerShell, no admin)

1. Install **Android Studio Quail 4 (2026.1.4) or newer**, open it once, choose
   **Standard** setup and accept the SDK licenses. The SDK lands in
   `%LOCALAPPDATA%\Android\Sdk`.
2. Point Gradle at Studio's bundled JDK for the current PowerShell session:

   ```powershell
   $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
   ```

3. Tell Gradle where the SDK is (creates the git-ignored `local.properties`):

   ```powershell
   $sdk = ("$env:LOCALAPPDATA\Android\Sdk" -replace '\\', '/') -replace ':', '\:'
   Set-Content -Encoding ascii "local.properties" "sdk.dir=$sdk"
   ```

   The result looks like `sdk.dir=C\:/Users/<you>/AppData/Local/Android/Sdk`;
   the drive colon must be escaped or lint fails with `PropertyEscape`.

   Opening the project in Android Studio also writes this file.

4. adb, if it is not on `PATH`:

   ```powershell
   $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
   & $adb devices -l
   ```

## Build, test, install

From the repository root:

```powershell
.\gradlew.bat lintDebug
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
.\gradlew.bat installDebug
.\gradlew.bat connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
```

⚠️ **Always pass the `leaveApksInstalledAfterRun` property to
`connectedDebugAndroidTest`.** Without it, the Android Gradle Plugin
**uninstalls the app after the test run**, which deletes the browser profile
on the phone.

Connected tests run in the phone's real profile. The run listener
`FixtureHistoryCleanup` (registered in `app/build.gradle.kts`) cleans up after a
**completed** run: it removes the run's fixture visits from History (fixture hosts,
`a.example.com`, and `example.com` from the opt-in `vhRealSites=true` test) and has
`OwnerSessionGuard` (BUG-028) put the saved tabs back exactly as they were before
the run. At run start the guard sets the saved tabs aside (BUG-053), so tests start
on a blank tab and never load your own pages or add visits to them. Keep it a single
listener: in this setup a comma-separated runner
argument keeps only its first entry (also true for `class=` lists). A run that is killed
midway leaves the tests' tabs (or none); the next completed run restores the copy it
kept in `no_backup/vh-owner-session.json`. All four run-wide owner copies are kept in the debug app's
`no_backup` folder, which Android never clears to free space (BUG-091). The bookmark copy is
stricter: if an interrupted run left one that differs from your current bookmark files, the
next run refuses to start (`REFUSED: bookmark isolation failed; an interrupted run …`) until
you choose `python tools/release/resolve_bookmark_guard.py --choice restore|keep-current
--output logs/<new folder>`. The version not kept is set aside on the phone, never deleted.
Intermittent UI failures save evidence through
`FailureCapture` (`adb pull /sdcard/Android/data/com.voidhorizon.browser.debug/files/test-failures`).

Choose the phone first, even with only one plugged in; `installDebug` and the connected tests refuse
to run without it (BUG-122), because Gradle would otherwise use every connected phone:

```powershell
$env:ANDROID_SERIAL = python tools\device\phone.py --test
```

`installDebug` then installs over the existing app and **keeps its data**. The scripts under `tools\`
find the test phone themselves, so several phones can stay plugged in. Never uninstall or clear app data to fix an
install problem — investigate instead.

Launch on the phone:

```powershell
adb shell monkey -p com.voidhorizon.browser.debug -c android.intent.category.LAUNCHER 1
```

Debug APK output: `app\build\outputs\apk\debug\app-debug.apk`.

## Privacy and network behaviour (current build)

- A blank new tab loads nothing until you submit an address/search. After restart,
  the selected saved normal tab reloads through Shield; background saved tabs
  wait until selected. Typed text never leaves
  the phone before Go. Search queries go to `https://duckduckgo.com/?q=...`
  (or `https://www.bing.com/search?q=...` if you chose Bing) only on submission.
  Address suggestions and inline completion are matched locally from bookmarks
  and history; there are no remote suggestion, prefetch or search-settings
  network calls. The search
  result page can make its own site requests.
- No telemetry, no accounts, no Safe Browsing (off by default).
- Third-party cookies are isolated per site by default (Gecko's cookie isolation, set
  explicitly); the Shield panel can block them entirely. No per-site cookie exceptions.
- The request inspector is off until opened, covers one tab, shows only a scheme plus site
  (or a generic label), and keeps at most 200 rows in memory. Nothing is saved or logged.
- Download image / Copy image fetch the picture again only on your tap, after Horizon Shield
  allowed it. The fetch is anonymous: no cookies, no Referer. It uses HTTPS (plain HTTP only
  for this device or a site whose page is already plain HTTP), and each redirect is checked
  again. A copied picture is shared only through a temporary read grant to the app that
  pastes it. A private copy is deleted when the last private tab closes.
- The engine's own traffic is limited to the three approved Mozilla Remote
  Settings hosts (certificate revocation, tracker lists, signatures). Horizon
  Shield's list updates add `easylist.to` and `ublockorigin.github.io`. Check it
  on the phone with
  `.\tools\spike\Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch`.
- Cloud backup and device-to-device transfer exclude all app data.
- HTTPS-first: Gecko HTTPS-only mode (local addresses excepted). Android's
  `usesCleartextTraffic` is off, but note it does not govern Gecko's own
  network stack — Gecko's HTTPS-only mode does. Normal HTTP origins can receive
  an explicit session exception after the warning above; no certificate bypass.
  Private ordinary HTTP is upgraded to HTTPS (WS cancelled) even when an engine
  exception exists. No anonymous HTTP timeout probe is enabled.

## Launcher icon

Generated by `tools\make_android_icons.py` from the desktop artwork
(`python tools\make_android_icons.py`; needs `numpy` and `Pillow`). The two
scripts in `tools\patches\icons_*.py` record how the themed (monochrome) layer
was reworked; they are already applied. Do not hand-edit the icons; changing or
regenerating them needs owner approval. Home-screen appearance is owner-confirmed;
themed icons are off on the phone, so the monochrome appearance remains unconfirmed.

The notification / media-card icon (`drawable-<density>\ic_stat_void_horizon.png`,
BUG-023) is derived from the finished monochrome layer by
`python tools\make_notification_icon.py` (standard library only; `--preview`
prints an ASCII preview and writes nothing). Rerun it only after the launcher
icons change.

## License

VOID HORIZON is Copyright (C) 2026 jass3n1337.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [LICENSE](LICENSE) for the full text (SPDX:
`GPL-3.0-or-later`).

GeckoView, the filter lists and the other bundled components are not covered by that notice. They keep their own
licenses, listed in [docs/THIRD-PARTY.md](docs/THIRD-PARTY.md). The license is for the code: it does not grant
trademark rights in the VOID HORIZON name or icon.

## Working on this repository

- [`AGENTS.md`](AGENTS.md) — shared contract for Codex and Claude Code (wins on conflicts).
- [`CLAUDE.md`](CLAUDE.md) — Claude-specific context.
- [`HANDOFF.md`](HANDOFF.md) — live session state and next task.
- [`Bug Tracker.md`](Bug%20Tracker.md) — every product defect.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — toolchain, structure, engine spike.

Changes to existing source go through Python patch scripts in `tools\patches\`.

**Backup to D:** run `.\tools\backup\Backup-ToDDrive.ps1` from a clean tree. It creates
`D:\Void Horizon Android Backup\<yyyy-MM-dd-HHmm>\` with a verified `git bundle --all`, a copy of
the repository (with `.git`, `local.properties` and the released APKs in `logs\personal-release`,
but without build outputs, caches, worktrees or other logs), and `RESTORE.txt`. It never deletes
older backups. The script refuses to run with uncommitted changes unless you pass `-AllowDirty`,
and it stops if the drive is missing or short of space.

**Signing keys in the backup (encrypted):** add `-IncludeKeys`, or run
`.\tools\backup\Backup-SigningKeys.ps1` on its own to add them to the newest backup folder. It
creates `signing-keys.7z` (7-Zip AES-256, file names encrypted too) with the release key, its
generated password file and the debug keystore. Restoring means extracting it into `%USERPROFILE%`.
You type the archive password into 7-Zip's own prompt twice: once to create the archive and once to
test it. The test is the typo check, and a failed test deletes the new archive. It is
never stored or passed as a parameter. Run it yourself in a normal PowerShell window; it refuses
to run without a real console. **If you lose the password, the archive can't be opened.** Keep the
password in a password manager or on paper, not on D: or in a file on this PC. Needs 7-Zip
installed in Program Files.

## Normal session restore

Saved in `files/profile/session.json`, excluded from cloud backup and device
transfer. Writes run on one worker, coalesce to the latest snapshot and replace
the file atomically. A damaged/unsafe file is kept aside; a newer-version file
is protected from overwrite. Saving/recovery problems appear in the browser.
Private tabs, titles and selection are excluded; only normal tabs restore.
Only ordinary web addresses are saved; downloads from a blank tab stay blank
after restart (BUG-019). Sudden power loss can retain the last completed save.

Phone verification and the process-kill harness:
[`docs/SESSION-RESTORE.md`](docs/SESSION-RESTORE.md).

Verification (2026-10-12): lint 0 errors, 32/32 unit tests, full phone suite
48/48 and all five fixture audits PASS. Backgrounded three-tab process kill
restores order/selection, loads pages lazily, preserves Shield and starts no
media player/service. BUG-019 through BUG-022 recorded and closed; bookmark
storage also now refuses malformed/encoded separate-network addresses.

## Troubleshooting

- `SDK location not found` → do Setup step 3, or open the project in Android Studio once.
- `JAVA_HOME is not set` / wrong Java → do Setup step 2 in the same PowerShell window.
- `adb devices` shows `unauthorized` → unlock the phone and tap **Allow** on the USB debugging prompt.
- JBR reports `Unable to establish loopback connection` with a Windows Unix-domain
  socket error → a long sandbox temporary path can trigger it. A short project-local
  temporary directory worked in the 2026-10-18 audit (session-local settings only):

  ```powershell
  $vhTemp = Join-Path (Get-Location) "logs\java-tmp"
  New-Item -ItemType Directory -Force $vhTemp | Out-Null
  $env:TEMP = $vhTemp
  $env:TMP = $vhTemp
  $env:JDK_JAVA_OPTIONS = '-Djava.io.tmpdir="' + $vhTemp + '"'
  .\gradlew.bat --no-daemon lintDebug testDebugUnitTest assembleDebug
  ```
