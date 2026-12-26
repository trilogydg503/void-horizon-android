# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **2026-12-26, docs only — Claude Code: the 2026-12-25 public-release decisions are withdrawn** (owner: "I made a mistake
  when I made this decision. I was in the wrong repo"). `ebaf033` is reverted in `f8a0cca`; details in §3.
  Merged into `main` and pushed with this note (owner: "Merge and push"). No app change: latest app implementation is still
  `9d831a6`, daily **0.1.20** on both phones. Phone not connected, so the device check is BLOCKED. Open bugs: none. Next
  free **BUG-126**. Clean tree after the commit that carries this note.

- **2026-12-26 later — Claude Code: daily 0.1.20 owner-confirmed PASS on both phones** ("all three checks pass on both
  phones": tabs and bookmarks, YouTube playlist in the background, Share). Docs only; latest app implementation is still
  `9d831a6`. Open bugs: none. Next free **BUG-126**. Clean tree after the docs commit that carries this note.

- **2026-12-26 — Claude Code: daily 0.1.20 installed on both phones** (owner: "yes, install 0.1.20 on both phones"). Latest
  app implementation is still `9d831a6`; `main` was pushed at `d315c87`, then the docs commit that carries this note. Open
  bugs: none. Next free **BUG-126**. Clean tree after the commit. This supersedes the entries below.

- **2026-12-25 night — Claude Code: merged, pushed, and daily 0.1.20 built and signed** (owner: "yes, merge, push, and build
  0.1.20"). `main` was fast-forwarded to `cf2e194` and pushed. Then **`9d831a6`** (latest app implementation: licence
  notice, version 0.1.20/21) and the docs commit that carries this note, merged and pushed the same way. **0.1.20 is not
  installed on any phone**; both still run 0.1.19. Open bugs: none. Next free **BUG-126**. This supersedes the entries below.

- **2026-12-25 evening — Claude Code: BUG-124 fixed; BUG-123/125 owner-confirmed; public-release decisions recorded**
  (owner: "autoplay working ... it stays paused ... the share works. Next lets fix the open bug", and the release decisions
  in §3). Same branch **`claude/multi-device-youtube-share-654bde`**: `846227f`, `872ee24`, **`2980c2e`** (BUG-125), then
  a docs commit for the release plan and the BUG-124 commit that carries this note (latest app implementation). **Not
  merged, nothing pushed.** Daily app still **0.1.19** on both phones. Open bugs: **none**. Next free **BUG-126**. Clean
  tree after the commits. This supersedes the entries below.

- **2026-12-25 later — Claude Code: BUG-125 fixed in debug, background tracks no longer miss the next-video wait** (owner
  handed over the previous session's report, which proposed this bug next). Same branch
  **`claude/multi-device-youtube-share-654bde`**: `846227f` (BUG-122), **`872ee24`** (BUG-123), then the BUG-125 commit
  that carries this note (latest app implementation). **Not merged, nothing pushed.** Daily app still **0.1.19** on both
  phones, without either fix. Open: **BUG-124** (low); BUG-123 and BUG-125 wait for the owner. Next free **BUG-126**.
  Clean tree after the commit. This supersedes the entry below.

- **2026-12-25 — Claude Code: tools work with both phones plugged in; Share buttons on pages work (debug app)** (owner: "I
  have both pixel 9a and pixel 10 plugged in ... fix the tools"; "share youtube videos. Right now, you press the share
  button on youtube and it does nothing"). Branch **`claude/multi-device-youtube-share-654bde`** off `main` at `c7a20ac`:
  **`846227f`** (BUG-122, tools), then the BUG-123 commit that carries this note (latest app implementation). **Not merged,
  nothing pushed.** Daily app still **0.1.19** on both phones, without the Share fix. Open: **BUG-125** (medium,
  background audio), **BUG-124** (low); BUG-123 waits for the owner. Next free **BUG-126**. Clean tree after the commit.

- **2026-12-21 late — daily 0.1.19 on both phones** (owner: 9a checks "all check out"; "pixel 10 is now plugged in.
  install the new update"). Pixel 9a **owner-confirmed PASS**. Pixel 10 updated from 0.1.18, profile kept, launch check
  PASS. Branch `main`, pushed to `origin` with the ensuing docs commit; clean tree. Open bugs: none; next free
  **BUG-122**.

- **2026-12-21 night — Claude Code: source public on GitHub, GPL-3.0-or-later, history cleaned first** (owner: "look at
  the void horizon windows repo. we now push to my github. so lets do that. make sure any personal info stays out ...
  GPL-3.0 license. public repo"). <https://github.com/trilogydg503/void-horizon-android>, remote `origin`, branch
  **`main`** only. `main` now includes the GeckoView 162.0.2 / 0.1.19 work.
  - Before the first push the history was rewritten once (git-filter-repo 2.47.0, in a separate clone) to remove the
    owner's email, Windows account folder and router model: 304 commits before and after, only docs and tool scripts
    changed, no app source. **All commit IDs changed.** IDs quoted below and in the Bug Tracker are the old ones; look
    them up in `docs/COMMIT-MAP.txt` (0.1.19's source `c8c967f` is now `6a2c25f`).
  - Old history: local branch `archive/main-before-publish`, the older `claude/*` branches, and
    `D:\Void Horizon Android Backup\2026-12-21-1804`. **Never push any of them.** A local, untracked
    `.git/hooks/pre-push` blocks other branches, other email addresses and the removed details.
  - Rules: AGENTS.md §15. The license was added as `LICENSE` plus README, THIRD-PARTY and PERSONAL-APK notes.
  - Checked: re-scan of all 304 commits clean; the cleaned clone builds (`testDebugUnitTest assembleDebug`, JVM
    191/191); host 224/224 in this checkout.
  - Open: the in-app **Licences & notices** screen does not name the app's own license yet (next app build). No APK is
    published; the Play services question in `docs/THIRD-PARTY.md` comes first.

- **2026-12-21 later — daily 0.1.19 installed on the Pixel 9a** (owner: "audio check passed, install 0.1.19 on the
  9a"). Profile kept, launch check PASS. The Pixel 10 still has 0.1.18. Branch `claude/gecko-162.0.2`, not merged,
  nothing pushed; this supersedes "waiting" below. The ensuing docs commit leaves a clean tree.

- **2026-12-21 — Claude Code: GeckoView 162.0.2 bump, 0.1.19 candidate gates PASS, waiting for the owner's audio
  check** (owner: "there's an engine update out. lets get updated and run the gates"). Branch
  **`claude/gecko-162.0.2`** off `main` at `713ca93`: **`c8c967f`** (bump to 162.0.20261218144139 + version 0.1.19/20;
  latest app implementation), **`5e2b9db`** (BUG-120, release preflight), then the BUG-121 test-tooling fix. **Not
  merged, nothing pushed.** Daily app still **0.1.18** on both phones; the debug app on the Pixel 9a is 0.1.19-debug.
  Open bugs: none; next free **BUG-122**. The ensuing docs commit leaves a clean tree.

- **2026-12-17 — Claude Code: D: backup** (owner: "run the backup script now"). `Backup-ToDDrive.ps1` from the
  clean tree at **`826e428`** (`main`): **BACKUP OK**, `D:\Void Horizon Android Backup\2026-12-17-1112\`, bundle
  verified with 16 branches/tags, 263 release files 4.9 GB with matching sizes, 5.1 GB total, 191.2 GB left on D:.
  Run without `-IncludeKeys` (it needs the owner's password). The encrypted keys are in `2026-12-16-1723\signing-keys.7z`
  (unchanged since then). This note's docs commit is the only commit not in that backup. Open bugs: none; next
  free **BUG-120**.
  **Then** (owner: "merge to main and wait for the next engine update"): nothing to merge; every branch is already
  in `main` (`git branch --no-merged main` is empty). `Get-GeckoRelease.ps1`: pinned 162.0.20261214154921 = latest,
  up to date. **Holding until the next GeckoView release**; then run the Gecko bump routine (AGENTS.md §10A) and
  rebuild the daily app for **both phones** (Pixel 9a and Pixel 10; `INSTALL.md`).

- **2026-12-16 — Claude Code: daily 0.1.18 installed on a second phone, `INSTALL.md` added** (owner: "install Void
  Horizon on my other device ... Pixel 10 which is plugged in now. I use the 9a for most media stuff. Make it clear
  on how to install it on my other devices for the future"). Branch `main`; no app code changed, latest
  implementation still **`b96a716`**. Device Check: **Pixel 10, Android 17 / SDK 37, arm64-v8a**, USB powered, 100%,
  the only device connected; no VOID HORIZON package was on it before. `adb install -r
  logs\personal-release\Void-Horizon-0.1.18-arm64.apk` **Success** (fresh install, versionCode 19, firstInstallTime
  2026-12-16 17:17:24); installed `base.apk` SHA-256 equals the 0.1.18 candidate (`4d96ea5f…aa10`). Launch **device
  PASS (agent-observed)**: cold start 206 ms, log `Shield active` with the fresh-profile Balanced set (156,660 rules,
  YouTube ads on), no crash (`logs\pixel10-first-launch-0.1.18.txt`, local only). No page loaded, nothing tapped.
  The Pixel 9a daily app was not touched. Owner checks on the Pixel 10 (sites, background playback,
  default-browser choice): **owner-confirmed PASS** later that day ("Pixel 10 all working well"). New owner-facing guide **`INSTALL.md`** (Method A adb, Method B copy-and-tap, updates,
  bookmarks, troubleshooting, install log); README and `docs/PERSONAL-APK.md` link to it. Open bugs: none; next
  free **BUG-119**. The ensuing docs commit leaves a clean tree.
  **Later the same day — backup script** (owner: "run the backup script now. get it in"). No script existed (the
  12-13 and 12-15 D: backups were hand-made), so **`afab375`** adds `tools\backup\Backup-ToDDrive.ps1` (same layout:
  verified `git bundle --all`, repo copy with `.git`/`local.properties`/`logs\personal-release`, RESTORE.txt;
  refuses a dirty tree, checks drive and space, deletes nothing, never copies the signing key) plus a README
  note. Run from the clean tree at `afab375`: **BACKUP OK**, `D:\Void Horizon Android Backup\2026-12-16-1723\`,
  bundle verified with 16 branches/tags (24 refs, identical to the 12-15 bundle), 263 release files 4.9 GB with
  matching sizes, copy's HEAD = `afab375`, 5.1 GB total, 196.4 GB left on D:. This HANDOFF note's own docs
  commit is the only commit not in that backup.
  **Then — encrypted keys** (owner: "how do I get that encrypted so we can include the keys in the backup"). New
  `tools\backup\Backup-SigningKeys.ps1`: `signing-keys.7z` (7-Zip 25.01, AES-256, `-mhe=on`) holding
  `.void-horizon-android-signing\{void-horizon-android.p12,credentials.json}` and `.android\debug.keystore`
  (paths relative to `%USERPROFILE%`). It goes into the newest backup folder (or `-Target`). The owner types the
  password into 7-Zip's own prompt; it is never a parameter or stored. Creating asks twice, then `7z t` asks once
  more; a failure deletes the new archive. The SHA-256 and restore steps are appended to RESTORE.txt. It refuses
  without a real console. `Backup-ToDDrive.ps1 -IncludeKeys` calls it (patch `tools\patches\backup-include-keys.py`,
  idempotent; the refusal happens before the 5 GB copy). Checked by Claude Code: both scripts parse; both refuse
  in a non-interactive shell (no folder created); 7-Zip switches tested on a dummy file in the scratchpad
  (wrong password can't even list names; `-p` with no value prompts and makes no archive without input).
  **NOT RUN with the real keys:** that needs the owner's password (see §6).
  **BUG-119:** the owner's first run failed at the test step (`7z t -p` = empty password, no prompt). The archive
  was deleted by design; nothing changed in the backup folder. Fixed by `tools\patches\backup-keys-test-prompt.py`
  (test without `-p`; corrected "asks twice" wording: 7-Zip asks once to create, once to test). Fixed — awaiting
  verification by the owner's re-run. Next free **BUG-120**.
  **Keys backed up (owner run, after `ff66976`):** `D:\Void Horizon Android Backup\2026-12-16-1723\signing-keys.7z`,
  7,023 bytes, 3 files (7,045 bytes: release `.p12`, `credentials.json`, `debug.keystore`), SHA-256
  `a04bfcd4ab5f7ae00f38ed0af35970945e8e0e8ab4a3a07baa1223d57186ff51` (matches its RESTORE.txt line). The 7-Zip test
  passed with the owner's second entry; a wrong password exits 2 without listing names. **BUG-119
  Verified/Closed.** Open bugs: none. The password is the owner's alone and appears nowhere in the repo or on D:.

- **2026-12-15 — Claude Code: GeckoView 162.0.1 and daily 0.1.18 installed** (owner: "New engine update out. lets
  get it in. run the gates. refresh the install kit on E: drive and the last thing, back up repo to D: drive").
  Branch **`claude/gecko-162.0.1`** off `main` at `c6bb851`: **`b96a716`** (bump to 162.0.20261214154921 + version
  0.1.18/19; latest implementation). Every gate PASS; 0.1.18 installed over the daily app, profile kept. `main`
  fast-forwarded to the branch after the ensuing docs commit; nothing pushed. E: install kit: skipped (owner: it is
  the desktop kit). Repo backed up to `D:\Void Horizon Android Backup\` after the docs commit. Open bugs: none;
  next free **BUG-119**. The ensuing docs commit leaves a clean tree.

- **2026-12-08 later — Claude Code: daily 0.1.17 on GeckoView 162 installed** (owner: "go"). Phone gates all PASS
  on `737fd9e` (suite 293/293 + 33/33 audits, restart 1/1, canary 5/5, self-traffic 0 unapproved); 0.1.17 installed
  over the daily app, profile kept, launch check PASS. `claude/gecko-162` fast-forwarded into **`main`** after the
  ensuing docs commit; nothing pushed. Latest implementation **`737fd9e`**. Open bugs: none (BUG-118
  Verified/Closed); next free **BUG-119**. The ensuing docs commit leaves a clean tree.

- **2026-12-08 — Claude Code: GeckoView 162.0 bump and release 0.1.17 gates, paused** (owner: "There's a new engine
  update out. so lets get it in and run the release gates"). Branch **`claude/gecko-162`** off `main` at `e02bc8d`:
  **`5e1260a`** (bump to 162.0.20261204170453 + version 0.1.17/18) and **`737fd9e`** (BUG-118 fix). Not merged,
  nothing pushed. PC-side gates all PASS; the full phone suite ran but its runner was **stopped by Claude Code for
  low PC memory** during the audit stage (instrumentation had finished: 293 tests, 1 failure = BUG-118, now fixed).
  Phone gates wait for the owner's go. Daily app still **0.1.16**. Open: BUG-118 (Fixed — awaiting verification);
  next free **BUG-119**. The ensuing docs commit leaves a clean tree.

- **2026-12-07 end — owner: "merge only. wait until next Geckoveiw engine update".** `main` fast-forwarded to
  **`20d7c9a`** (Shield 0.7.2; latest implementation `092145e`), nothing pushed; work continues on `main`. Daily
  app stays **0.1.16 / Shield 0.7.1** until the next GeckoView bump, which rebuilds it with 0.7.2.
  `Get-GeckoRelease.ps1`: 161.0.20261130185826 is the latest (up to date). Open bugs: none; next free **BUG-118**.
  The ensuing docs commit leaves a clean tree.

- **2026-12-07 later — Claude Code: uBlock filters refresh, Horizon Shield 0.7.2 (debug)** (owner: "filed under
  Bug 2102464, let's do the uBlock filter update next"). BUG-115 marked filed (`c974793` on `main`). Branch
  **`claude/ubo-refresh`** off `main` at `c974793`: uAssets `00e7663ed6f1` → **`a8a93908669f`**, YouTube rules
  49 (+0/−0, one Layer 1 case origin moved), engines byte-identical, Shield manifest 0.7.2, notices regenerated.
  **Not merged into `main`; the daily app stays 0.1.16 / Shield 0.7.1** until the owner asks. Open bugs: none;
  next free **BUG-118**. The ensuing commits leave a clean tree.

- **2026-12-07 — Claude Code: daily 0.1.16 owner PASS; BUG-115 report evidence** (owner: "go all working well!
  Record it. Bug report for Mozilla is still open. Can you make a video evidence of the bug instead of the pics?
  Or make the pics more clear of the bug."). Daily 0.1.16 **owner-confirmed PASS**. The report draft now names both
  GeckoView builds the bug reproduced on (161.0 found, 161.0.1 screenshots). BUG-115 **videos recorded** after the
  owner plugged the phone in (one USB drop mid-check, nothing reached the phone; retried): `logs\bug115-video2\`
  (local only). Debug app back on the normal build. Latest implementation unchanged **`77e3a48`** on `main`; no
  app code changed. Open bugs: none; next free **BUG-118**. The ensuing docs commit leaves a clean tree.

- **2026-12-05 later — Claude Code: Print in private tabs, merge, daily 0.1.16 installed** (owner: "1. Print and
  save to .PDF and reading it works well! 2. Yes, make it print in a private tab. 3. Merge to main and rebuild
  the daily app"). Print **owner-confirmed PASS** (debug, before the private change). Private-tab Print + BUG-117
  test fix **`beed352`**; `main` fast-forwarded from `b375528` to it (no merge commit, nothing pushed); release
  source and latest implementation **`77e3a48`** (version 0.1.16/17) on `main`. Daily **0.1.16** installed over
  0.1.15, profile kept. Open bugs: none; BUG-117 (test tooling) Verified/Closed; next free **BUG-118**. Work
  continues on `main`. The ensuing docs commit leaves a clean tree.

- **2026-12-05 — Claude Code: Print for selected text in debug** (owner: "The next feature I would like to add
  in now. Highlighted text, and option to print the text."). Branch **`claude/print-selection`** off clean `main`
  at `b375528`, in the main checkout. **Not merged into `main`.** Implementation **`3491092`**. Debug app only;
  **the daily release stays 0.1.15** until the owner asks for a rebuild. Open bugs: none; next free **BUG-117**.
  BUG-115 upstream report still pending the owner. The ensuing docs commit leaves a clean tree.

- **2026-12-02 later:** owner: "All working well and checks out. MErge to main. And I will file that report. i
  will let you know once done so it can be marked done". Daily 0.1.15 **owner-confirmed PASS**. `main`
  fast-forwarded to **`673d01c`** (GeckoView 161.0.1 + 0.1.15), nothing pushed; work continues on `main`. Open
  bugs: none; next free **BUG-117**. Pending: the owner files `docs/UPSTREAM-BUG-115.md` and says so; then mark it
  filed (that doc's Status line and Bug Tracker BUG-115). The ensuing docs commit leaves a clean tree.

- **2026-12-02 — Claude Code: merge, GeckoView 161.0.1, daily 0.1.15 installed** (owner: "1. Everything checks
  out and working well. 2. Merge to main 3. There's a new engine update, lets get that in. 4. update the daily to
  the latest bump"). BUG-114/115/116 Verified/Closed (owner). `main` fast-forwarded to **`ccc3e3b`**
  (`claude/private-refusals`), nothing pushed. New branch **`claude/gecko-161-1130`** off it: GeckoView bump +
  version 0.1.15/16 **`9443ef6`** (latest implementation). **Not merged into `main`.** Daily **0.1.15** installed
  over 0.1.14, profile kept (`docs/PERSONAL-APK.md`). Open bugs: none; next free **BUG-117**. The ensuing docs
  commit leaves a clean tree.

- **2026-12-01 night — Claude Code: BUG-115 private window refusals, BUG-114, BUG-116, Shield 0.7.1 refresh**
  (owner: "1. All a pass. 2. yes merged to main. 3. Yes fix and 4; yes, do the refresh."). Daily 0.1.14 is
  owner-confirmed; BUG-111 and BUG-113 Verified/Closed. `main` was fast-forwarded to **`020ac57`**, nothing
  pushed. New branch **`claude/private-refusals`** off it: one feat commit (BUG-114/115/116) and one chore commit
  (Ghostery 2.20.3 + uAssets `00e7663ed6f1`, Shield 0.7.1); hashes in the ensuing docs commit's `git log`.
  **Not merged into `main`.** Debug app only; daily stays 0.1.14. Open: none; BUG-114/115/116 await the owner's
  check. Next free **BUG-117**. Upstream draft for Mozilla: `docs/UPSTREAM-BUG-115.md` (owner files it). The
  ensuing docs commit leaves a clean tree.

- **2026-12-01 final — Claude Code: `$popup` rules (BUG-113) and daily 0.1.14 installed** (owner: "1. Light and
  system default works. 2. I'm happy! 3. Merge to main and then do the $popup rules next. Build the daily app
  last"). Appearance and the `ublockorigin.github.io` host are owner-confirmed. `main` was fast-forwarded to
  **`e429ccf`** (theme + Shield 0.6.0 + docs), nothing pushed. New branch **`claude/shield-popup`** off it:
  BUG-113 **`9e2a02a`**, release source **`ab90d45`** (0.1.14/15; latest implementation). **Not merged into
  `main`.** Daily **0.1.14** installed over 0.1.13 with the profile kept (details `docs/PERSONAL-APK.md`). Open:
  **BUG-115** (high, engine: a refused window in a private tab keeps private data; pop-up rules work around it),
  BUG-114; BUG-111 and BUG-113 await the owner's real-site check. Next free **BUG-116**. The ensuing docs commit
  leaves a clean tree.

- **2026-12-01 evening — Claude Code: merge, Appearance theme, Horizon Shield 0.6.0 (uBlock filters)** (owner:
  "merge the last work to main. Then lets add light, dark mode with system default setting. Then the newer VOID
  HORIZON shield with the ublock filters in."). `main` was fast-forwarded to **`ebd5ceb`** (BUG-110 + Paste and
  go), no merge commit, nothing pushed. New branch **`claude/theme-and-shield`** off it: Appearance
  **`5853496`**, then Shield 0.6.0 **`5cd348a`** (latest implementation).
  **Not merged into `main`.** Debug app only; daily stays 0.1.13. Open: BUG-113 (`$popup`), BUG-111 awaits the
  owner's real-site check; next free **BUG-114**. The ensuing docs commit leaves a clean tree.

- **2026-12-01 later — Paste and go in debug, owner-confirmed** ("go, Paste and go works"). Same branch
  **`claude/router-lan-access`**, latest implementation **`baaaa1d`** on top of BUG-110 (`29288bc`). **Not merged
  into `main`**; daily stays 0.1.13 without either change. Open bugs: none; next free **BUG-111**. The ensuing
  docs commit leaves a clean tree. This supersedes the "Agreed next: Paste and go" note below.

- **2026-12-01 — Claude Code: BUG-110 router / local-network pages fixed in debug** (owner, after desktop work:
  "see what I can bring over. One thing for sure, log in on router pages like [my router]", then "Yes lets
  continue"). Branch **`claude/router-lan-access`** off clean `main` at `ea12d7d`, in the main checkout.
  **Not merged into `main`.** Implementation **`29288bc`**. Debug app only; **the daily release stays 0.1.13**
  (it has the bug) until the owner asks for a rebuild. BUG-110 Verified/Closed (owner-confirmed); open bugs:
  none; next free **BUG-111**. The ensuing docs commit leaves a clean tree. Agreed next: **Paste and go**.

- **2026-11-26 final — daily 0.1.13 installed** (owner: "run the release gates", then "Yes, rebuild daily").
  Branch **`main`**, release source and latest implementation **`9d7ba2c`** (version only), **0.1.13/14**, same
  key, installed over 0.1.12 with the profile kept; installed hash matches. Every gate passed (§4; details
  `docs/PERSONAL-APK.md`). Open bugs: none; next free **BUG-110**. Nothing pushed. The ensuing docs commit
  leaves a clean tree.

- **2026-11-26 evening — owner-confirmed, merged:** owner: "works!! Now merge to main. run the release
  gates". **Owner-confirmed PASS** of inline completion with Gboard in the debug app; BUG-109
  Verified/Closed. `main` fast-forwarded from `83c161c` to the branch (this docs commit included), no merge
  commit, nothing pushed. Release gate in progress (see later entries). Open bugs: none; next free **BUG-110**.

- **2026-11-26 later — BUG-109 fixed in debug** (owner, with a screenshot of `you` and no completion:
  "didn't work on myside. debug app"). Their debug profile only knows `m.youtube.com`; matching skipped only
  `www.`. Fix **`d9ecac3`** (latest implementation) also skips a mobile `m.`. Branch
  `claude/inline-autocomplete`, not merged. BUG-109 **Fixed — awaiting verification**; next free **BUG-110**.
  The ensuing docs commit leaves a clean tree.

- **2026-11-26 — Claude Code: inline address completion in debug** (owner: "I would like to add predictive
  text to the browser. Brave Android has it so i would like to match it"; asked which kind, chose **Inline
  autocomplete** only, not Gboard word predictions or remote search suggestions). Branch
  **`claude/inline-autocomplete`** off clean `main` at `83c161c`, in the main checkout. **Not merged into
  `main`.** Implementation **`1e47b42`**. Debug app only; **the daily release stays 0.1.12** until the owner
  asks for a rebuild. Open bugs: none; next free **BUG-109**. The ensuing docs commit leaves a clean tree.

- **2026-11-24 final — owner checks on daily 0.1.12 complete:** "Tabs and bookmarks are there. All sites I use
  looks good. Everything plays in the background." **Owner-confirmed PASS** for profile kept, sites and
  background playback, on top of the YouTube pass below. Branch `main`, latest implementation `2f92850`. Open
  bugs: none; next free **BUG-109**. The ensuing docs commit leaves a clean tree.

- **2026-11-24 merge:** owner: "Yes, merge to main". `main` (clean) was fast-forwarded from `3ca1d48` to
  `8d9d78a` (bump `0dec72f`, release source `2f92850`, docs), then this docs commit. No merge commit, nothing
  pushed. The "not merged" note below is superseded. **Owner-confirmed PASS (YouTube) on daily 0.1.12:** "Happy
  with Youtube videos. They are loading much faster now. Not getting the, Experiencing interruptions pop up."
  Still open: tabs/bookmarks kept, background next video with the screen off, other sites. Clean tree after
  this commit.

- **2026-11-24 — Claude Code: GeckoView 161 and daily 0.1.12 installed** (owner: "new GechkoView engine update
  is out. So lets get updated. Bump it up", then "Yes, rebuild daily"; uAssets refresh "Not now"; the F: install
  kit is desktop-only and was left alone). Branch **`claude/gecko-161`** off clean `main` at `3ca1d48`, in the
  main checkout. **Not merged into `main`.** Bump **`0dec72f`** pins **161.0.20261118180411** =
  `FIREFOX_161_0_BUILD1` (MFSA 2026-131, High). Release source and latest implementation **`2f92850`** (version
  only), **0.1.12/13**, same key, installed over 0.1.11 with the profile kept. Open bugs: none; next free
  **BUG-109**. The ensuing docs commit leaves a clean tree.

- **2026-11-20 merge:** owner: "Yes, merge to main". `main` (clean) was fast-forwarded from `460a96e` to
  `5b94c0a` (BUG-108 fix `9e7a20d` plus its docs), then this docs commit. No merge commit, nothing pushed.
  The BUG-108 "not yet merged" note below is superseded. Clean tree after this commit.

- **2026-11-19 later — Claude Code: BUG-108 closed** (owner: "Yes, fix BUG-108"). Branch
  `claude/engine-update-release-gate-ddc969`, latest implementation **`9e7a20d`** (androidTest and host tooling
  only; no app change, no new release build). A phone run that dies midway now recovers with
  `run_phone_suite.py --recover` and no manual steps. Daily stays 0.1.11/12. Open bugs: none; next free
  **BUG-109**. Not yet merged into `main` (main is at `460a96e`). The ensuing docs commit leaves a clean tree.

- **2026-11-19 merge:** owner: "Yes, merge to main". First the leftover uncommitted bump edits in the main
  checkout were compared with `c5df328`: identical, except that Bug Tracker lacked the later run-4 paragraph.
  They were backed up to ignored `logs/main-leftovers-2026-11-19/` and then discarded. `main` was fast-forwarded
  from `ae5cb26` to `cadee82` (then this docs commit). No merge commit, nothing pushed. Daily 0.1.11's release
  source `42a8d79` is on `main`. The "not merged" and "still uncommitted in the main checkout" notes below
  are superseded. Clean tree after this commit.

- **2026-11-19 — Claude Code: GeckoView 160.0.1 and daily 0.1.11 installed** (owner: "Lets run the update
  release gate again", then "Yes, rebuild daily"). Branch `claude/engine-update-release-gate-ddc969` (worktree
  off `main` at `ae5cb26`). **Not merged into `main`.** Bump **`c5df328`** pins **160.0.20261116130455** =
  `FIREFOX_160_0_1_BUILD1` (MFSA 2026-130, High). Release source and latest implementation **`42a8d79`**
  (version only), **0.1.11/12**, same key, installed over 0.1.10 with the profile kept. Three earlier attempts
  that day ran uncommitted in the **main checkout** and were interrupted (USB cable, BUG-108, PC memory).
  Their edits were carried into this worktree and are **still uncommitted in the main checkout**: 5 modified
  files plus `tools/patches/gecko-bump-160.0.1.py`. The same content is now in `c5df328`, apart from the later
  BUG-108 addition. They must be discarded there (owner's call) before `main` can fast-forward. New
  **BUG-108** Open (low, test tooling); next free **BUG-109**. The ensuing docs commit leaves a clean tree.

- **2026-11-10 merge:** owner: "Yes, merge to main". `main` was fast-forwarded from `b83e230` to the branch
  (`2b09578`, then this docs commit). No merge commit, nothing pushed. Daily 0.1.10's release source
  `d7a57dc` is on `main`. The "not merged" notes below are superseded. Clean tree after this commit.

- **2026-11-10 final — daily 0.1.10 installed** (owner: "Yes, rebuild daily"). Branch
  `claude/void-horizon-debug-rename-b7ea93`, release source and latest implementation **`d7a57dc`** (version
  only, on top of the GeckoView 160 bump `30d5986`), version **0.1.10/11**. **Not merged into `main`.**
  Same key; install-over kept the profile; installed hash matches. Canary 5/5 PASS on the release source.
  Details: `docs/PERSONAL-APK.md`. Owner-profile release acceptance NOT RUN (it needs the owner's yes). Open
  bugs: none; next free **BUG-108**. The ensuing docs commit leaves a clean tree.

- **2026-11-10 later — Claude Code: GeckoView 160 in debug** (owner: "Yes, bump it"). Branch
  `claude/void-horizon-debug-rename-b7ea93`, latest implementation **`30d5986`** (bump), on top of
  the debug rename `a8a46f3`. Neither is merged into `main` yet. Pinned
  **160.0.20261104181552** = `FIREFOX_160_0_BUILD1` (MFSA 2026-125, High). Debug app only: **the
  daily release is still 0.1.9 on 159.0.1** until the owner asks for a rebuild (signing gate). Full phone
  gate **265/265, 30/30 audits, restart 1/1**, profile unchanged. Self-traffic: 0 unapproved. Canary
  **5/5 PASS**. No new bug; next free **BUG-108**. Not taken (owner's choice): uAssets moved to
  `c9008387b70f` (YouTube subset +0/-1, a snackbar cosmetic rule removed) and Ghostery v2.20.3
  (resources unchanged). The ensuing docs commit leaves a clean tree.

- **2026-11-10 — Claude Code: debug app renamed "Void Horizon Debug"** (owner: "rename the debug app
  to Void Horizon Debug. So i know what is what on the phone"). Branch
  `claude/void-horizon-debug-rename-b7ea93` (worktree off `main` at `b83e230`). One new file,
  `app/src/debug/res/values/strings.xml`, overrides `app_name` for the debug build type only, following
  the canary's "VH Canary" precedent. That string is also the debug app's New Tab heading and its
  media notification fallback. Release stays **VOID HORIZON**, canary stays **VH Canary**. No patch
  script, because no existing file changed. **Firefox 160 is out:** `Get-GeckoRelease.ps1` exit 2,
  latest **160.0.20261104181552**, MFSA 2026-125 impact **High** (57 high, 0 critical). The bump has
  not started. Open bugs: none; next free **BUG-108**. The ensuing docs commit leaves a clean tree.

- **2026-11-05 — BUG-077 closed, daily lists updated; app roles swapped.** Branch `main`, latest
  implementation **`0fcc7b6`** (host tool only; no app change, no new build). The owner now uses the
  **release app (0.1.9/10) as their real daily browser and the debug app for testing**. Open bugs: none;
  next free **BUG-108**. The ensuing docs commit leaves a clean tree.

- **2026-11-04 final — daily 0.1.9 installed** (owner: "Yes played fast on the battery! Lets rebuild
  the app now. run the full release gate"). Branch `main`, release source and latest implementation
  **`a2a7c85`**, version **0.1.9/10**. BUG-106 closed. The gate's first run found new **BUG-107**
  (263/264), fixed and closed: rerun **265/265, 30/30 audits, restart 1/1**, profile unchanged. Canary
  5/5 PASS. Same key; install-over kept the profile; installed hash matches. Details:
  `docs/PERSONAL-APK.md`. Release acceptance on the owner's profile, with their approval:
  **RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN**, 10/10 controls, 0 unapproved endpoints. NOT RUN: BUG-077
  UI smoke, fresh-profile self-traffic. Correction to the entry below: Shield engine 17 did run there, as part of `npm test`.
  BUG-077 Open; next free **BUG-108**. The ensuing docs commit leaves a clean tree.

- **2026-11-04 night (superseded above) — Claude Code: BUG-105 closed, BUG-106 fixed in debug** (owner timed Brave at
  15–18 s against our 30–35 s in the background). Branch `main`, latest implementation **`9173a43`**
  (tooling `5928ec1`). Cause: Gecko throttles or suspends a hidden page's timers once its media
  ends. Fix: the waiting page's session is active for the handoff only; no pref change. Pixel 9a /
  Android 17 / SDK 37, debug installed over, profile unchanged after every batch. **Owner-confirmed
  PASS** on real YouTube, locked by hand, USB power, on a build with a temporary timing probe: "All
  played fast! on par with Brave now"; `logs/bug106-live3` shows the next video about 12 s after the
  end in 4 of 4 runs. Clean build (probe removed, confirmed absent from the APK), device PASS
  (agent-observed): chain 6/6, media 5/5 + YouTube-controls audit, `--long` and `--heavy`. Automated
  PASS: 154 JVM, Shield 95 Node, lint 0 errors. BUG-105 on battery owner-confirmed on `392e019`.
  **BLOCKED on owner:** battery run on the clean build. NOT RUN: full 261-test suite, Shield engine
  17, canary, release build. Daily app stays 0.1.8/9 without these fixes; rebuild needs the owner's
  go-ahead. Next free BUG-107. Agents must not lock or sleep the phone. The ensuing docs commit
  leaves a clean tree.

- **2026-11-04 evening (superseded above) — Claude Code: BUG-105 native handoff** (owner: "go over this and lets
  crack another youtube mystery"; countdown now stuck on its last second). Entered clean `main` at
  `713c39d`. Cause measured on the phone: the media service stopped at video end, so the app
  froze after Android's previous-app window and the next track's service start was refused. Fix:
  bounded 45 s handoff in `media/MediaPlayback.kt`. See BUG-105 in `Bug Tracker.md` and
  `docs/YOUTUBE-BACKGROUND.md`. Pixel 9a / Android 17 / SDK 37, debug installed over, profile
  unchanged after every batch. Device PASS (agent-observed): `--long` host check (32/32 samples
  with service, adj 200, 0 frozen, track 2 hidden), chain 6/6, media 5/5 + YouTube-controls audit.
  Automated PASS: 154 JVM, Shield 95 Node, lint 0 errors. **Owner-confirmed PASS** on real
  YouTube, locked by hand, USB power: "Yes, it played"; watcher + wake-lock history agree
  (`logs/bug105-live1`). Handoffs took about 35 s and 29 s, against the 45 s limit; reason not
  measured. Implementation **`392e019`**. NOT RUN: full 261-test suite, Shield engine 17, canary,
  release build. **BLOCKED on owner:** same test unplugged, on battery. Agents must not lock or
  sleep the phone (owner reported an unannounced lock from a screen-off run). Daily app stays 0.1.8/9. Next
  free BUG-106. Host note: `.\gradlew.bat` needs `JAVA_HOME` set to Android Studio's `jbr`, and
  JVM tests failed with `Unable to establish loopback connection` until `TEMP`/`TMP` used the long
  form of the path (no `ADDINI~1`). The session temp folder is the only thing that changed.

- **2026-11-04 final — BUG-105 debug candidate:** entered clean `main` at `f36d2ab`;
  implementation **`3ef9776`**. The ensuing docs commit leaves a clean tree.
  Owner reports background YouTube next-video countdown resumes only on return.
  Candidate adds a single site `user-activity` event at a genuine hidden natural
  video end; no native-media/service/pref/list change. See `docs/YOUTUBE-BACKGROUND.md`.
  Local build/lint/153 JVM PASS, Shield 17 + 95 PASS. Focused phone gate 3/3 PASS,
  protected profile unchanged. Existing media checks **5/5 + YouTube-controls audit
  PASS** (8/8 focused phone tests total). Host handoff PASS, profile restored exactly.
  Daily release 0.1.8/9 remains unchanged; next free BUG-106. Candidate, patch scripts,
  tests and docs committed; no pre-existing edits were present. This is not a closed
  live-YouTube milestone: actual cause/long-session owner acceptance remain open.

- **2026-11-03 close — BUG-104 fixed in debug** (owner: "Yes and Youtube is working great. Not one ad
  or refusal, switching multiple videos."). Branch `main`, latest implementation **`913c484`**. Debug
  gate **258/258, 30/30 audits, restart 1/1 + audit**, profile unchanged. Daily app stays **0.1.8**
  from `325f1f0`, without this fix; no rebuild requested. BUG-103/104 Verified/Closed, BUG-077 Open,
  next free **BUG-105**. The ensuing docs commit leaves a clean tree.

- **2026-11-03 final — daily 0.1.8 installed** (owner: "yes to all", to the canary rerun, uAssets
  refresh and rebuild). Branch `main`. Rule refresh **`e7f524e`**, release source and latest
  implementation **`325f1f0`**, version **0.1.8/9**. Canary 5/5 PASS on 159.0.1 alone and again on
  the release source. Same key; install-over kept the profile; installed hash matches. New
  **BUG-104** Open: found on first launch, owner's phone corrected by hand. BUG-077 Open; next free
  **BUG-105**. The ensuing docs commit leaves a clean tree.

- **2026-11-03 — Claude Code: GeckoView 159.0.1 security bump** (superseded above for the canary and
  daily-app state) (owner: "Get caught up.
  There's a new engine update, lets update to the latest"). Entered clean `main` at `599d8ce`;
  identity verified. Implementation **`eed5abe`** (latest implementation), pinned
  **159.0.20261102144711** (MFSA 2026-123, High). Debug app only: **the daily release is still
  0.1.7 on the old engine** (see §6). Full phone gate **258/258, 30/30 audits, restart 1/1 +
  audit**, profile unchanged; self-traffic 0 unapproved. **YouTube canary NOT RUN to
  completion** (host stopped it for low PC memory). New BUG-103, closed; next free **BUG-104**.
  The ensuing docs commit leaves a clean tree.

- **2026-11-01 daily 0.1.7 installed:** owner requested rebuild after Slice 12.
  Entered clean `main` at `4990a7a`; release source **`00fce2c`**, version **0.1.7/8**.
  Same key; install-over 0.1.6, firstInstallTime unchanged; installed APK hash matches
  candidate. Release/lint/146 JVM, Shield 17 + 91, clean-probe/control, APK/R8 preflight,
  live canary **5/5 PASS**. Basic launch: saved Strict Shield active, lists updated,
  media NONE(0). No page input or owner-profile fixture acceptance. Latest debug behavior
  gate remains 258/258, 30/30 audits, restart PASS; no exact-release full gate claimed.
  USB Pixel 9a / Android 17 / SDK 37, 80%, powered. No agreed Slice 13; next recorded
  task is BUG-077 release UI-smoke tooling. BUG-077 open; next free BUG-103.
  The ensuing final documentation commit leaves a clean tree.

- **2026-11-01 final — Slice 12 complete in debug:** branch `main`, app implementation
  **`e77904c`**, accessibility test hardening **`15556e9`**. Final `logs/slice12-final`
  **258/258, 30/30 audits, restart 1/1 + audit PASS**, zero failures/errors/skips.
  Four protected profile files unchanged; page-display preference values/key presence restored.
  Local lint/build, 146 JVM, 190 host, Shield 17 + 91, merged-release audit and 26/26
  prefs PASS. BUG-098–102 Verified/Closed; BUG-077 open; next free BUG-103. Personal
  release 0.1.6 unchanged. The ensuing final docs commit leaves a clean tree.

- **2026-11-01 Codex Slice 12 early progress (superseded above):** entered clean `main` at `30587c5`.
  Native page text controls (Follow Android, 75–200%) and opt-in force zoom, shared
  normal/private preference, no automatic reload. Pinned AAR/source APIs inspected;
  baseline lint/JVM/debug PASS, host 190/190 PASS. Full gate pending.
  Initial local implementation PASS: 146 JVM, lint/debug/test APK; Shield 17 + 91.
  Guard phone 3/3 PASS. Initial display 1/4: BUG-098 temporary-title waits, BUG-099
  native full-page/text zoom policy mismatch. Both patched; phone rerun pending.
  All 26 engine prefs found in Firefox 159; no weakened navigation policy.
  Final focused **4/4 + audit PASS**, profile unchanged (`slice12-focused-final`),
  after correcting BUG-100's nested pixel-helper synchronization. Normal screenshots
  inspected; 150% text leaves nontext pixel height unchanged. Full gate next.
  Implementation **`e77904c`**. First full `slice12-full`: **256/258**; two existing
  accessibility fixture failures, new BUG-101/102. Profile unchanged; audits/restart
  NOT RUN. Test-only readiness/geometry fixes: focused **8/8 + accessibility audit PASS**,
  including new control reachability; final full rerun pending.
  No engine/list/dependency/signing change; personal release 0.1.6 unchanged.

- **2026-10-31 Codex Slice 11 implementation:** native inline PDFs, explicit Download,
  truthful Shield boundary (BUG-095) and supported attachment-download policy (BUG-097).
  Focused PDF **6/6 + server audit PASS**, native probe 1/1; protected profile unchanged.
  Local lint/JVM/debug build PASS (143 JVM), host 184/184, Shield 17 + 91,
  merged-release audit PASS, engine prefs 25/25. Implementation **`df7a8de`**, branch `main`.
  Final `logs/codex-slice11-full`: **251/251, 29/29 audits, restart 1/1 + audit PASS**,
  profile unchanged. BUG-094/095/096/097 Verified/Closed; BUG-077 remains open.
  BUG-094 `e7bafa6`; BUG-096 `d184d61`. Personal release 0.1.6 unchanged.
  The ensuing documentation/attributes commit records closure and leaves a clean tree.

- **2026-10-31 — Codex early progress (superseded by final result above):**
  BUG-094, then Slice 11; entered clean `main` at `e8ea88b`.
  Fixed the report race by waiting for complete successful server acknowledgement,
  not merely a local playing count. Two delayed/failed-response host regressions PASS;
  focused Pixel **2/2 + YouTube-controls audit PASS**, profile unchanged. Full gate pending.
  Baseline lint/JVM/debug build PASS; Gecko pinned = latest. uAssets master moved but
  YouTube subset diff is +0/-0; newer Ghostery resources unchanged. No rule/dependency
  update performed. Slice 11 research: pinned AAR contains native PDF.js and `isPdfJs()`;
  phone probe/options preparation next. Personal release 0.1.6 unchanged.
  - BUG-094 implementation **`e7bafa6`**. Native PDF probe **1/1 PASS** after waiting for
    the asynchronous viewer; both fixture pages visually reviewed. Owner chose **open PDFs
    in the tab**. Basic inline rendering already exists in Gecko; Slice 11 adds truthful
    PDF status (BUG-095), lifecycle guards, coverage for native actions and server audits.
  - New BUG-096: old release audit rejected Slice 10a's reviewed FileProvider. Tool-only
    fix validates its exact scope in merged/binary resources. Host **184/184** and actual
    merged-release audit PASS; no release APK built/signed. BUG-095 and full gate pending.

- **2026-10-31 late evening — Claude Code: owner YouTube check, uAssets as the uBO source**
  (owner: "With the switch on and of, didn't see one ad. Reloaded it multiple times and no
  ads! Also, add in the extra download source 🤖🦾🌍 then on to Slice 10b"). Entered clean
  `main` at `ead7d80`.
  - Owner check of Y2 recorded: **owner-confirmed PASS** (no ad, no refusal, switch on and off).
  - Owner decision 2026-10-31: the uBO filter files come **directly from uBlockOrigin/uAssets**
    (pinned commit `54f9fa9ce2a5`); the scriptlet resources stay Ghostery's at v2.20.1.
  - uAssets implementation **`9ba2c65`**: full phone gate **238/238, 27/27 audits**, restart
    **1/1 + audit**, profile unchanged; canary 5/5 PASS.
  - **Slice 10b "Ask where to save each file"**: the commit containing this entry is the
    latest implementation. Final full phone run **244/244 tests**, 27/28 audits (only
    `youtube_controls`, BUG-094 test-tooling race; focused rerun 2/2 + audit PASS), restart
    **1/1 + audit**, profile unchanged; the owner's download setting restored (unset = off).
    Debug app only; personal release 0.1.6 unchanged. New **BUG-094** (Open, low, test
    tooling); next free **BUG-095**. Clean tree after the commit.

- **2026-10-31 evening — Claude Code: YouTube slices Y1–Y3, after reviewing desktop BUG-128**
  (owner: plan the Android follow-up to desktop's YouTube work, then "Go with all your
  recommendations for this slice. and before 10b first"). Entered clean `main` at `857c4fe`;
  local identity verified; Gecko pinned = latest 159.
  - Owner decisions 2026-10-31: Y1–Y3 go **before Slice 10b**. **Remove YouTube video ads**
    is its own Shield setting, **on by default** on Android. The uBO source stays the Ghostery
    mirror; taking uAssets directly is still an open owner choice.
  - Implementation **`e768bbe`** (latest implementation). Full phone gate **238/238, 27/27
    audits, restart 1/1 + audit**; protected profile unchanged; canary **5/5 PASS twice**.
    Debug app only; personal release 0.1.6 unchanged. No new tracked bug; next free stays
    **BUG-094**. The ensuing docs commit leaves a clean tree.

- **2026-10-31 afternoon — Claude Code: review of Codex's BUG-092/093 session, then Slice
  10a** (owner: "Go over Codex last session. Then lets continue on"). Entered clean `main` at
  `4d391dc`; local identity verified; Gecko pinned = latest 159.
  - Review of `3a71948`, `65f1e8d`, `4d391dc`: per-test private-tab cleanup, the font
    resolver built from an app-only configuration, and the redirect-state wait are correct.
    **No new defect**; next free stays **BUG-094**.
  - Owner decisions (2026-10-31): the image fetch sends **no cookies** (and no Referer);
    **Copy image is allowed in private tabs** (marked sensitive, deleted with the session);
    Slice 10 is split, with **10a images now and 10b "Ask where to save" next**.
  - Slice 10a Download image / Copy image: implementation **`0295a84`** (latest
    implementation). Full phone gate **231/231, 26/26 audits, restart 1/1 + audit**; protected
    profile unchanged. Debug app only; personal release 0.1.6 unchanged. The ensuing docs
    commit leaves a clean tree.

- **2026-10-31 — Codex finished Claude's interrupted BUG-092 session:** entered `main`
  at `bcf8293` with three modified androidTest files, the private-tab-cascade patch,
  and `TempBoldDiag.kt`. Preserved those inputs; temporary diagnostic moved to ignored
  `logs/claude-TempBoldDiag.kt.txt`. Reviewed Slices 8/9 and BUG-091 guard integration;
  no new product defect established. Focused phone gates: original accessibility
  **7/7**, expanded regular/bold geometry **8/8 + server audit**, failure isolation **1/1**,
  protected profile unchanged. Implementation **`3a71948`**; HTTP test follow-up
  **`65f1e8d`** (latest implementation).
  No app/build/dependency/engine/assets/signing change; personal release 0.1.6 untouched.
  - First full run `logs/codex-bug092-full` finished **226/227**;
    sole failure: HTTP redirect address assertion (new **BUG-093**, now Verified/Closed).
    All eight accessibility cases and failure-isolation regression passed. Profile unchanged.
    The runner correctly refused the failed XML, so audits/restart were not run.
    Diagnostics-only focused rerun `logs/codex-bug093-evidence` passed **1/1**.
  - Diagnostics-only rerun **1/1 PASS**. BUG-093 now awaits exact redirect/error state on
    the UI thread; browser/network policy unchanged. HTTP class **4/4 + server audit PASS**
    (`codex-bug093-fixed`), profile unchanged. Final local lint/JVM/debug build PASS;
    host 169/169, Shield 17 + 66 PASS.
  - Final `logs/codex-bug092-final`: **227/227, 25/25 audits, restart 1/1 + audit PASS**,
    actual system Bold text on. Protected profile files identical across the entire session;
    no reverse mappings or owner-recovery copies left. BUG-092/093 Verified/Closed;
    BUG-077 remains Open, next free **BUG-094**. Original width trigger remains unattributed;
    no application-layout fix claimed. Next agreed feature: Slice 10 download choices.
    The ensuing docs commit leaves a clean tree.

- **2026-10-30 night — Claude Code: BUG-091 fix, then Slice 8** (owner: "Fix BUG-091 then do
  Slice 8"). Branch `main`.
  - BUG-091 fix: `8fe9a0a`. Now Verified/Closed by the full run.
  - Slice 8 request inspector: **`1b1805c`**.
  - Debug full **225/225, 25/25 audits, restart 1/1**; protected profile unchanged.
  - The first full run (187/225) failed because the phone had Bold text on and font size 1.3.
    The committed tree without Slice 8 failed the same way, so it is environmental; logged as
    **BUG-092** (Open). It passed after the owner turned Bold text off.
  - Daily release 0.1.6 unchanged. Next free BUG-093. The ensuing docs commit leaves a clean
    tree.

- **2026-10-30 evening — Claude Code: review of Codex Slice 6b, then Slice 9** (owner: "Go
  over codex last session work. then continue onto the next slice"). Entered clean `main` at
  `8202300`. Codex's `7e39958`/`8520d31`/`8202300` reviewed. The import tokenizer is bounded
  and fails closed; there is no defect in the import code. New **BUG-091** (low, Open): the
  bookmark test guard keeps the only owner copy in `cacheDir` while the originals are deleted
  for the run. Slice 9 third-party cookies **`645bc51`**: owner decisions are to keep
  isolation as the default, with an opt-in switch that also covers private tabs. Debug full
  **218/218, 24/24 audits, restart 1/1**, profile unchanged. Daily release 0.1.6 is unchanged.
  Next free BUG-092. The ensuing docs commit leaves a clean tree.

- **2026-10-30 — Codex review + Slice 6b complete in debug:** entered clean `main` at
  `449ec1b`. Reviewed Claude's `5b7467f` (suggestions/Bing), `7bab509` (folders/export),
  `e4fb8c8` (0.1.6) and their local reports: full 203/203 then 207/207 with 22 audits
  and restart PASS. Bing/local-suggestion owner decisions are already settled.
  New BUG-087: fixture cleanup can remove colliding owner bookmarks/folders; now
  isolated with a recoverable two-file hash guard. BUG-088: 40 folders hide the
  list; reproduced on Pixel (`phone-review6a-before`, 2 guard cases pass, UI case
  FAIL), changed to horizontal folder chips. After-fix review **3/3 PASS**, profile
  unchanged. BUG-089: migration wrote directly to the final recovery filename and
  trusted any existing copy; now staged/synced/atomic, with invalid-copy refusal.
  Slice 6b inert UTF-8 HTML import, preview/confirmation and atomic merge are
  implemented. Focused import **5/5 + audit PASS**, profile unchanged. Final local
  gates: JVM **119/119**, host **162/162**, Shield 17+63, lint/debug/merged-release
  audit PASS. The intermediate `logs/phone-slice6b-full` has **213/215**, FAIL:
  LocationPermissionsTest and MediaControlsTest had targeted taps refused outside
  the app UID; attribution unknown, not established product defects. Profile hashes
  unchanged. Owner then confirmed readiness for an idle run. Final hardening:
  normalized URL length guard, BUG-089 and pre-JUnit `ProfileSafeRunner` gate.
  Synthetic refusal probe PASS, 5 files/absence unchanged, no tests started.
  Final idle gate `logs/phone-slice6b-final` **PASS: 215/215, 23/23 audits,
  restart 1/1 + audit**, protected profile unchanged. Implementation `7e39958`.
  BUG-090 (own test-runner integration) fixed in `8520d31`: legacy wrappers use
  ProfileSafeRunner and staged session tests get bookmark-only cleanup. Separate
  no-Activity lifecycle probe **1/1 PASS**, refusal before JUnit PASS, five protected
  files/absence unchanged and recovery removed. This extra test was not part of the
  215-test main batch; the later restart compiled/installed the auxiliary test code.
  BUG-087/088/089/090 Verified/Closed. Personal release 0.1.6 remains unchanged;
  next free BUG-091. Next agreed slice is 9 (owner cookie-default choice).

- **2026-10-30 midday — Claude Code: Slice 6a + personal release 0.1.6** (owner: "Do Slice 6a
  and then rebuild the app"): Slice 6a bookmark folders + HTML export **`7bab509`**; version
  **`e4fb8c8`** (0.1.6 / versionCode 7; latest implementation and the release source). Debug
  full **207/207, 22/22 audits, restart 1/1**, profile unchanged. 0.1.6 built, signed with
  the same key, CLEAN, preflight PASS, canary 5/5, installed over 0.1.5 with the profile
  kept; Shield active (owner's saved Strict carried over). No new bug; next free BUG-087.
  The ensuing docs commit leaves a clean tree.

- **2026-10-30 — Claude Code: review of Codex Slice 7c, then Slice 5** (owner: "Go over
  Codex last session work. Track any new bugs. Then lets continue on to the next slice"):
  entered clean `main` at `6de328d`; identity verified; Gecko pinned = latest 159.
  Review of `b5cabe5` (per-list controls, BUG-084/085) and `22220bb` (BUG-086): **no new
  defect**; next free stays **BUG-087**. Owner decisions (2026-10-30): local suggestions
  **on by default**; **Bing** added as a search choice. Slice 5 implementation **`5b7467f`**
  (latest implementation). Full **203/203, 22/22 audits, restart 1/1**, profile unchanged.
  Debug app only; personal release 0.1.5 unchanged. The ensuing docs commit leaves a clean
  tree.

- **2026-10-29/30 — Codex resuming interrupted Slice 7c:** entered `main` at `f2fcf67`
  with the previous session's uncommitted BUG-084 tracker/update fix, patch/regression
  and list-selection helper. Preserved and completed those inputs. Fixed per-list
  recipes/controls, saved INIT, per-recipe update/rollback slots, exact fixture audit
  and tests are implemented in **`b5cabe5`**. Focused Pixel
  **4/4 + selection audit PASS**, protected profile unchanged; host **155/155**,
  Shield **63/63 + 17 legacy checks**, baseline/follow-up lint/JVM/debug PASS.
  First full run `logs/phone-slice7c-full` failed 1/197 (196 passed): startup expected
  Balanced but inherited saved Strict; separate update audit failed for the same
  reason. BUG-085 adds a recoverable run-level choice guard; focused guard **4/4
  device PASS**, original choices and protected profile restored. Corrected full
  run `logs/phone-slice7c-full2`: **201/201**, 20/21 audits; selection media audit
  failed because the new test stopped after 3 seconds but needs two 2-second
  evidence ticks. BUG-086 (`22220bb`, latest implementation) lengthens only the
  test observation to 6 seconds; full3's selection audit now PASSes.
  `logs/phone-slice7c-full3` is **PASS: 201/201, 21/21 audits, restart 1/1 + audit**;
  protected profile and original filter choices restored. Slice 7c is complete in
  debug. The ensuing docs commit records the gates and leaves a clean tree.
  Final lint/JVM **92/92**/debug build,
  merged-release audit (all six recipes), offline notices check and host **155/155**
  PASS. Lint: 0 errors, 13 warnings, 2 hints (includes two now-unused historical
  Shield mode strings; retained, not a runtime defect). Personal release 0.1.5
  unchanged. See SHIELD-LIST-SELECTION.md.

- **2026-10-29 late night — Claude Code: Slice 7b Strict + BUG-082/083 + personal release
  0.1.5** (owner: "approved, bundle Fanboy's list for Strict and then rebuild daily app"):
  Fanboy's Annoyance List bundled (easylist.to, pinned), Strict engine, Protection level in
  the panel. Two older Shield-status bugs found by full runs, reproduced first and fixed:
  BUG-082 (never-bound tabs filled the 128 page states) and BUG-083 (after Gecko restarts
  Shield, open tabs rejected newer pages). Implementation **`5228da3`**; version **`25eccf3`**
  (latest implementation). 0.1.5 built/signed/clean/preflight/canary PASS and installed over
  0.1.4 (profile kept). The ensuing docs commit leaves a clean tree.

- **2026-10-29 night — Claude Code: review of Codex Slices 3/4 + BUG-081, then Slice 7a**
  (owner: "Go over Codex recent work. Track any new bugs. Then move on to the next slice"):
  entered clean `main` at `bf7f08a`; identity verified; Gecko pinned = latest 159.
  Review of `7384720` (sharing), `eff5cae` (BUG-081) and `757968b` (reopen tabs): **no new
  defect**; next free stays BUG-082. Slice 7 split: **7a Use previous lists** delivered in
  **`c67d669`** (latest implementation); **7b Strict** prepared in `41eee78`
  (`docs/SHIELD-STRICT.md`, `tools/shield/measure-strict.mjs`) and gated on the owner (§6).
  Daily release 0.1.4 untouched. The ensuing docs commit leaves a clean tree.

- **2026-10-29 — Slice 4 complete (Codex):** owner "Lets continue on" after Slice 3.
  Entered clean `main` at `f60b1fc`. Reopen queue is URL-only, max 25, process-local,
  normal only; private tabs cannot view/consume it. Tab-sheet Undo close / Recently closed
  controls and Clear implemented. Full 184/184, 20/20 audits, restart 1/1 + audit,
  protected profile unchanged. Release 0.1.4 untouched. Implementation **`757968b`**;
  the ensuing docs commit leaves a clean tree.

- **2026-10-29 — Codex review + Slice 3 complete:** entered clean `main` at
  `1ed7ef0`. Reviewed Slice 2 source, tests and full5 report (174/174, 18 audits,
  restart 1/1; owner-confirmed real sites). Found BUG-081 in fixture acknowledgement;
  BUG-080's transient-process explanation is a hypothesis, not proof of no leak.
  The owner's 0.1.4 acceptance report exists and PASSes; no repeat needed.
  Slice 3 is `7384720`; fixture fix `eff5cae`. Full phone suite and focused sharing
  checks PASS below. The ensuing docs commit leaves a clean tree. Daily 0.1.4 unchanged.

- **2026-10-29 evening — personal release 0.1.4 installed** (owner: "confirmed and private tab
  copy and paste image link works … No gemini in private tabs. rebuild daily app next"):
  - `f7d0be4`: no Android text actions in private tabs.
  - `1ee40c3`: version 0.1.4 / versionCode 5; latest implementation and the release source.
  - The release was signed with the same key, passed preflight, was CLEAN with canary 5/5,
    and was installed over 0.1.3 with the profile kept; Shield was active on first launch.
  - Release acceptance on the owner's profile was not run (§6).
  - The ensuing docs commit leaves a clean tree.

- **2026-10-29 afternoon — Claude Code, desktop-parity Slice 2 (long-press menu)** (owner:
  "confirm for both. drop down works so far! Upload works too! lets move on"): BUG-078 closed
  in `9a350d0`. Implementation **`abcbda3`** (`feat: long-press menu for page links and
  images`). Test-tooling fixes **`878a4db`** (BUG-079, BUG-080; latest implementation). The
  ensuing docs commit leaves a clean tree. The personal release 0.1.3 was not rebuilt and has
  neither Slice 1 nor Slice 2.

- **2026-10-28/29 — Claude Code, desktop-parity plan + Slice 1 (BUG-078)** (owner: "Get
  caught up. Then … do a read only view in the Void Horizon repo for Windows … draft a
  feature plan to be implemented in slices", then "Lets start with slice 1"): entered clean
  `main` at `2aa06ed`; Gecko pinned = latest 159.0.20261022150525. The desktop repo
  `C:\Void Horizon` was only read. The slice plan is in §7. Implementation **`5f691af`**
  (`fix: BUG-078 page dialogs, form pickers, file upload and HTTP sign-in`; latest
  implementation). The ensuing docs commit (README, tracker, HANDOFF) leaves a clean tree.
  The personal release 0.1.3 was not rebuilt and does not have this fix yet.

- **2026-10-27 night — personal release 0.1.3 installed** (owner: "Install newer version on
  the pixel"): version bump `5a11e09` (Python patch `version-0.1.3.py`; latest
  implementation commit), R8 release signed with the same key (cert `d520df8c…`),
  `check_release_clean.py` CLEAN, preflight PASS, installed over 0.1.2 with the profile kept,
  Shield active on first launch. Then, on the owner's "yes run the acceptance checks on my
  profile": release acceptance **PASS** (10/10 controls, 0 unapproved endpoints); release UI
  smoke **FAIL** from a tooling assumption, tracked as **BUG-077** (Open). Details:
  `docs/PERSONAL-APK.md`. The ensuing docs commit leaves a clean tree.

- **2026-10-27 evening — Claude Code catch-up after a closed window** (owner: "Get caught up
  from last session that wasn't done. accidentally closed out the window. lets continue with
  the testing"): entered on `main` at `79c67a7` with the earlier 2026-10-27 session's work
  **uncommitted** (Gecko 159 bump, BUG-073..076, YouTube regression checks + canary).
  HANDOFF had not been updated for it. The window closed during a canary run whose tap fix
  was untested. Finished the testing, then committed:
  **`972530c`** (`chore: bump GeckoView to 159.0.20261022150525; fix BUG-073..076`) and
  **`7875253`** (`feat: YouTube ad regression checks … canary`; latest implementation).
  `BrowserEngine.kt` was split between them by staging a blob without the two
  `VariantHooks` lines for `972530c`. That intermediate commit was not built on its own;
  the verified build is `7875253`. The ensuing docs commit (README, tracker, HANDOFF)
  leaves a clean tree.

- **2026-10-25 evening — Claude Code, BUG-035/045 closed** (owner: "Get caught up. Lets see
  if we can close out Open bugs; BUG-035/045. Do the tests to get it done."): entered clean
  `main` at `12755d5`; local identity verified; Gecko pinned = latest. Implementation
  **`2878aa3`** (test/tooling only: BUG-045 regression, `FramePageStopProbeTest`,
  `verify_frame_probe.py` + host tests, two Python patches). No app, build, engine,
  Shield, artwork or release change. This ensuing docs commit (tracker, README, HANDOFF)
  leaves a clean tree. No owner edits were present.

- **2026-10-25 final — Codex:** `main`; entered clean at `e84a9bf`. BUG-072
  implemented in `a86db9a`, then corrected for AGP's aggregate XML in `8182b16`
  (latest implementation). Owner BUG-005 closure is
  `f937e0e`. All intended source/tool/test/docs changes are local. Full phone
  **143/143 + 15 audits + restart 1/1/audit**, fixed-runner follow-ups **6/6,
  4/4, 1/1/audit**, host **143/143**, lint/68 app JVM/debug and Shield checks PASS.
  No application/build/engine/Shield/artwork or release APK change. Final docs
  commit leaves a clean tree; no owner edits were present or overwritten.

- **2026-10-25 owner confirmation:** BUG-005 closed for usual YouTube videos on
  personal release 0.1.2: no pre-roll, audible playback and Stop work. No broader
  screen-off/interruption or every-video claim. Latest implementation `a86db9a`
  fixes BUG-072's phone-suite result validation; phone follow-up in progress.

- **2026-10-25 — Codex catch-up / BUG-072:** entered clean `main` at `e84a9bf`;
  local identity verified. Gecko checker reports pinned = latest
  `158.0.20261021001945`; Mozilla advisory index and Android compatibility docs
  rechecked. Fixed host runner accepting absent/stale instrumentation results;
  new XML validator + 14 regressions + exact-anchor/idempotent Python patch.
  Host **139/139**, lint/JVM/debug baseline PASS. Full phone verification is in
  progress; keep BUG-035/045 Investigating and BUG-005 owner verification pending.
  Application/build inputs, personal release, signing material and artwork unchanged.
  Intended edits: runner/validator/test/patch, README, tracker, this handoff.

- **2026-10-23 night — personal release 0.1.2** (owner: "rebuild"): version bump `692b2a8`
  (Python patch), R8 release signed with the same key (cert `d520df8c…`), preflight PASS,
  installed over 0.1.1 (profile kept), release acceptance + UI smoke PASS, portrait Tools
  row confirmed in the shrunk build by UI dump. Details: `docs/PERSONAL-APK.md`. The
  "rebuild" gate below is resolved. Owner look at the Tools menu remains. This docs commit
  leaves a clean tree.

- **2026-10-23 evening — Claude Code catch-up + portrait Tools menu** (owner: "Get caught up.
  Track any new bugs. … I want the shield details, bookmarks section, etc in a tools drop
  down menu on top, like how it is in landscape mode … more viewing space in portrait
  mode"): clean `main` at `eee1261` on entry, identity verified, Gecko up to date. No new
  bug (crash buffer = pre-fix BUG-066 only). Implementation **`dcce26b`**: portrait uses
  the compact Shield row + **Tools ▾** (now also listing **Shield details**); Python patch
  `tools/patches/portrait-tools-menu.py`. Debug build installed over by connected tests;
  **personal release APK not rebuilt** (owner's daily app is still 0.1.1 without this).
  This ensuing docs commit leaves a clean tree.

- **2026-10-23 — Claude Code personal release 0.1.1** (owner: "Yes: rebuild the personal
  release APK with the existing key, run the preflight and release acceptance, and install it
  over the current one."): version bump `a0fd708` (Python patch), R8 release signed with the
  existing key (same cert `d520df8c…`), preflight PASS, installed over 0.1.0 (profile kept),
  release acceptance + UI smoke PASS, engine check verified in the shrunk build. Details and
  hashes: `docs/PERSONAL-APK.md`. Device left on the release app's New Tab, not playing.
  Owner checks still open (audio, real sites, TalkBack). This docs commit leaves a clean tree.

- **2026-10-23 — Claude Code engine update check** (owner chose "Android: engine check in
  menu" after clarifying there is no Electron here; this approves `maven.mozilla.org` as a
  tap-only host, recorded in AGENTS.md/CLAUDE.md). New Tab panel shows the bundled GeckoView
  version and **Check for engine update** (`docs/ENGINE-UPDATE-CHECK.md`). Debug build
  installed over by connected tests; personal release APK not rebuilt. Implementation
  **`e88ee46`**; this ensuing docs commit records the hash and leaves a clean tree.
  Next: owner sensory look at New Tab → Check for engine update (TalkBack announces the
  result); rebuild/sign the personal APK when wanted (`docs/PERSONAL-APK.md`, install over).

- **2026-10-23 — Claude Code audit of Codex `05a1696`…`036832e`** (owner: "Go over Codex
  work, track any bugs. Also want to see if we can add a check electron update…"): clean
  `main` at `036832e`. Reviewed the Gecko 158.0.2 bump, SnakeYAML keep rule, personal
  signing helper, phone-suite runner, harness changes and tests. Fixed BUG-069/070/071 via
  Python patches (tooling only; no app, build, dependency or notice change; nothing
  re-signed or reinstalled). Phone not touched: the personal release app was running with
  a media session. Implementation **`2142e26`**; this ensuing docs commit records the
  hash and leaves a clean tree. The "Electron update" request is pending clarification
  (this repo has no Electron).

- **2026-10-23 final evidence:** personal signed R8 APK installed, bounded production
  acceptance PASS (BUG-066 startup fixed). Full debug **135/135**, corrected **15/15**
  server audits, separate HTTP restart **1/1 + audit PASS**, four profile files unchanged.
  **119/119 host tests**, lint/JVM/debug and R8 builds PASS. BUG-023/029 now have
  direct phone evidence for notification identity/rapid seeks; BUG-035/045 remain
  non-reproducing test investigations, live YouTube ads/audio retain sensory limits.
  Implementation commits 05a1696, 68a9524, c00b605, 5ef1917. Tree clean after
  implementation; this ensuing docs commit records the final fixing hash. Device
  remains connected (Pixel 9a / Android 17 SDK 37, USB powered); personal release
  installed and left on New Tab. Signing material stays outside the repository.

- **2026-10-23 personal APK audit:** owner requests all open/new bugs, phone suites,
  automated release testing and an installable APK for own devices. Treat this as
  signing/build authorization; keep existing Play services, no public publishing.
  Clean main at baa2554 on entry. Baseline and updated lint/JVM/debug build PASS;
  112 host tests PASS outside sandbox (native gpgv restricted inside sandbox).
  BUG-063 Gecko security update applied; 24/24 prefs, identical POM dependencies.
  R8 release built and signed with unique persistent key outside repo; phone suite
  running. BUG-062 rejects missing release metrics. Detailed final evidence to follow.

- **2026-10-19 — Claude Code release acceptance harness** (owner: "Do this task here:
  Release-specific phone test harness (dry mode)", then "Lets continue"): clean `main` at
  `1c9ab78`. New `release_acceptance.py`, `release_fixture_server.py`,
  `release_shield_controls.mjs`, 14 tests and `docs/RELEASE-ACCEPTANCE.md`; README/
  RELEASE-PLAN/tracker updated. No app/build/dependency/profile change; no key or release
  build. Implementation **`bdb41cc`**; this ensuing docs commit records the hash and
  leaves a clean tree.

- **2026-10-19 — Claude Code Maven/Gecko source provenance** (owner: "Continue with the
  next slice: bounded Maven source-artifact acquisition and mapping the pinned Gecko SCM
  revision to engine source provenance."): clean `main` at `850a43f` on entry. New host
  tools `upstream_fetch.py`, `acquire_maven_sources.py`, `gecko_provenance.py`, 22 tests,
  three public Mozilla fixtures (+ `.gitattributes` binary rule via Python patch) and
  `docs/MAVEN-GECKO-SOURCES.md`; README/RELEASE-PREPARATION/THIRD-PARTY/tracker updated.
  No app/build/dependency/notice/profile change. Implementation **`ed78a41`**; this
  ensuing docs commit records the hash and leaves a clean tree.

- **2026-10-19 later — Claude Code full-suite proof of BUG-061** (owner: "Do this task
  here: Full connected suite run proving BUG-061 end-to-end"): clean `main` at `de840b3`
  on entry. Docs-only milestone: full suite **135/135**, 15/15 audits, restart 1/1 +
  audit, profile unchanged. No source change; this ensuing docs commit leaves a clean tree.

- **2026-10-19 — Claude Code full audit of Codex work** (owner: "Do a full audit on
  Codex work since you last touched it. Track any new bugs, fix them. Lets continue."):
  clean `main` at `8ee19c6` on entry; local identity verified. Audited the 12 Codex
  commits `3099e4a`…`8ee19c6` (app: BUG-054/055/056; tests; release/source tooling).
  Found and fixed **BUG-060** (candidate preflight would reject every real minified
  release APK's AGP baseline profile) and **BUG-061** (landscape fixture occupied the
  reserved never-listened port 8719). Both via Python patches, verified. App code is
  unchanged. Fix commit **`a480887`** (patches, tests, docs); this ensuing docs commit
  records the hash and leaves a clean tree. Git-ignored local files only:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.

- **2026-10-18 npm upstream acquisition:** clean `main` at `2ff9546` on entry;
  local identity verified. Added the host-only archive collector/inspector and
  29 regressions, acquisition guide and current README/source/licence/tracker
  records. Six archives retained locally; 17 manifests/16 licence files match,
  25 source-content checks match. Full index offline repeat PASS; host tooling
  **75/75 PASS**, debug baseline PASS. App/build/dependencies/notices/profile
  unchanged; no install, launch, source execution, signing or publishing.
  Acquisition implementation **`56fc5dd`**; final review found host-tooling
  BUG-059 (hard-link normalization), reproduced and fixed with a Python patch in
  **`e6fd6e6`**. Tree clean after that fix; this ensuing docs commit records its
  hash and leaves a clean final tree.

- **2026-10-18 source provenance / candidate preflight:** clean `main` at `5cbddb9`
  on entry; repository-local identity verified. New dependency inventory, explicit
  npm metadata collector, read-only candidate preflight and 22 tests; new release
  preparation guide and README/release/source/third-party/tracker/handoff updates.
  BUG-058 fixes a documentation-only module/licence tally. App/build/dependency/
  notices assets/profile unchanged. Host tests 46/46, debug baseline, metadata audit,
  notice check and real-debug negative integration PASS. Implementation **`4d59f85`**;
  final inventory binds that exact commit (details in §4). Tree clean after the
  implementation commit; ensuing docs commit records the final evidence/hash.

- **2026-10-18 owner confirmation:** on installed `6436554`, audible playback
  continues through portrait → landscape → portrait: **owner-confirmed PASS**.
  This docs-only milestone records that exact scope; no new test/install or app
  change. Broader private/screen-off/interruption checks are not upgraded.

- **2026-10-18 landscape fix — BUG-056:** user supplied two landscape screenshots
  showing oversized chrome. Clean `main` at `e34ad87` on entry; identity verified.
  Changes: BrowserScreen/strings, exact-anchor Python patch, five landscape phone
  regressions, local scroll fixture, README/accessibility/architecture/tracker and
  this handoff. No engine/build/dependency/profile/artwork change. Related fullscreen
  fixture safety defect BUG-057 also fixed. Final phone **20/20**, two server audits,
  lint/64 JVM tests/debug build PASS; four profile hashes unchanged. Implementation
  commit **`6436554`** contains the verified implementation/tests/docs. Tree clean
  after that commit; this ensuing docs commit records the hash and leaves it clean.

- **2026-10-18 later — Codex local build-input/source bundle:** clean `main` at
  `25db62f` on entry; local identity verified. New `source_bundle.py`,
  `rebuild_source_bundle.py`, 17 tooling regressions and `docs/SOURCE-BUNDLE.md`;
  README/THIRD-PARTY/RELEASE-PLAN/Bug Tracker/HANDOFF updated. No app/build/engine/
  Shield input change. Host tests 24/24 (17 new + 7 release policy); prototype
  archive/offline rebuild PASS. Implementation commit **`dd948ee`**; final archive
  from that commit verified/rebuilt offline (details in §4). The ensuing docs
  commit records results; the tree is clean after that commit. No app change.

- **2026-10-18 — Codex full audit and continuation:** clean `main` at `2830ecb` on
  entry, local identity verified. BUG-054 startup permission failure fix plus four
  phone regressions/fixture auditor, and BUG-055 queued-address fix with a fifth
  regression. Two source Python patches; intermediate untracked test-edit scripts
  consolidated before commit (the new test files need no baseline patch).
  Focused runs 4/4 and 1/1 PASS. Release metadata auditor/tests and `docs/RELEASE-PLAN.md` prepared.
  No owner edits at entry. Latest implementation **`3099e4a`** (BUG-054/055).
  Final verification: **130/130 + 15 audits**, restart **1/1** and audit PASS,
  four profile hashes unchanged. This handoff, README/ARCHITECTURE, tracker hash
  references and release plan/auditor form the ensuing documentation/tooling commit;
  working tree clean after that commit. No other edits or publishing.

- **2026-10-15 night — Claude Code catch-up, BUG-052 closed, BUG-053** (owner: "Get caught up.
  Track any new bugs. lets continue"): clean `main` at `b4b4675` on entry; local identity verified.
  Implementation commits **`cef2e84`** (BUG-053 test-guard fix), **`f64f2a0`** (runtime licence
  reconciliation + `tools/licenses/list_runtime_licenses.py`) and **`2cd5e3a`** (offline Licences &
  notices screen, Phase 4 preflight). Working tree clean after the ensuing docs commit.
  Git-ignored local files only: `local.properties`, `logs\`, `tools\shield\node_modules\`.

- **2026-10-15 afternoon — Claude Code catch-up + BUG-052** (owner: "Get caught up. Go over
  Codex work. Track new bugs. Tell me what is left for manual checks. Lets continue on"):
  clean `main` at `7840916` on entry; local identity verified. Audited Codex `7b9192f`
  (BUG-049 tooling) and `11d77db` (HTTP exceptions). Found and fixed **BUG-052** (regression
  in `11d77db`): implementation commit **`b785292`**. Working tree clean after the ensuing
  docs commit (HANDOFF + Bug Tracker hash). Git-ignored local files only: `local.properties`,
  `logs\`, `tools\shield\node_modules\`.

- **2026-10-15 — Codex HTTP exception implementation** (owner: "approved lets continue"):
  clean `main` at `5756d5c` on entry; repository-local identity verified. Delivered
  normal-tab session HTTP warning/action, insecure indicator, disabled anonymous
  HTTP timeout probes, private transport guard, BUG-050/051 fixes and regressions.
  Source/assets/tests, 14 Python patch scripts, fixture/auditor and current docs
  form this milestone, committed as **`11d77db`**. Tree clean after implementation;
  only HANDOFF/Bug Tracker are updated by the ensuing docs commit to record that
  hash, leaving a clean tree. No owner edits were present at entry.
  Earlier snapshots below are historical.

- **2026-10-15 — Codex HTTP exception API audit** (owner: "lets gooo"):
  clean `main` at `3b9aaad` on entry; branch/local identity verified. Browser
  implementation remains `5dcb198`, latest tooling fix `7b9192f`. Docs-only
  findings: new `docs/HTTP-EXCEPTIONS.md`, GAP-GK-7/8, README/ARCHITECTURE and
  this handoff. No application, test, prefs or build edits. Owner scope choice
  pending; the button is not implemented. No owner edits on entry.

- **2026-10-15 — Codex BUG-049 fix** (owner: "lets continue"):
  clean `main` at `87b34c7` on entry, local identity verified. Focused tooling
  implementation: `Measure-Performance.ps1`, new `OwnerSession.ps1`, two fake-ADB
  test scripts, Python patch, README/PERFORMANCE/Bug Tracker and this handoff.
  No browser/engine/build changes; latest browser implementation remains `5dcb198`.
  Fixing commit **`7b9192f`**; tree clean after the ensuing docs commit records
  this hash. No owner edits on entry.

- **2026-10-15 — Codex catch-up** (owner: "Get caught up. Track any new bugs. What is next"):
  clean `main` at `82b2ca1` on entry; local identity verified. Latest implementation
  remains `5dcb198`; latest test fix `fe17fcf`. Tracking/docs only: BUG-049 added,
  README/PERFORMANCE safety note and current next task updated. These four docs
  are committed in the ensuing docs commit; no application/tool implementation changed.

- **2026-10-15 — Claude Code (owner: "Get caught up. Audit Codex work. Track any new bugs
  and then continue on to the next slice"):** clean `main` at `823f993` on entry; local
  identity verified. Implementation commits **`fd3b609`** (BUG-047), **`fe17fcf`** (BUG-048,
  test tooling) and **`5dcb198`** (measured performance baseline).
  Working tree clean after the ensuing docs commit. Git-ignored local files only:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.

- **2026-10-15 — Codex accessibility layout slice, verified:**
  clean `main` at `a8aa9b2` on entry; local identity verified. Latest implementation
  **`fb0a3d3`**: BrowserScreen/FindBar/TabsPanel, new ResponsiveToolbar, accessibility
  tests/auditor, BUG-042..046 Python patches and documentation. After implementation
  commit only HANDOFF was dirty; the ensuing docs commit adds handoff/bug hashes,
  leaving a clean tree.
  No owner edits existed at entry. Focused run 6/6; final full suite 114/114 plus
  all 13 server audits PASS.

- **2026-10-14 — Codex, downloads-list milestone verified:** entered on clean
  `main` at `e7c17ed`; repository-local identity verified. Latest implementation
  commit **`effc7f1`** (download journal/file actions/panel, test cleanup and owner
  journal guard, regressions, Python patches and docs). After that commit, only
  HANDOFF was dirty; the ensuing docs commit includes this handoff and bug fixing
  hashes, leaving a clean tree. No owner edits were present at entry.
  Final verification **108/108 + 12 audits PASS**.
  Historical snapshots below are retained.

- **2026-10-14 ~18:50 — Claude Code:** latest implementation commit **`1898ac1`** (find in
  page). Working tree clean after the ensuing docs commit. Owner confirmed sharing from a
  real app works (screenshot 18:33).

- **2026-10-14 late night — Claude Code:** `main`; latest implementation commits
  **`de7576d`** (links and shared text from other apps, first Phase 3 slice) and **`f2d751d`**
  (BUG-037 patch tooling). Working tree clean after the ensuing docs commit.

- **2026-10-14 night — Claude Code (session end):** branch `main`; latest implementation
  commit **`656aebc`** (location consent + BUG-036). Working tree clean after the ensuing
  docs commit (README, Bug Tracker, SITE-PERMISSIONS, HANDOFF). Git-ignored local files
  only: `local.properties`, `logs\`, `tools\shield\node_modules\`. **Phase 2 deliverables
  are now all on the phone** (private tabs, permissions, bookmarks/history/restore,
  filter updates); site notifications stay blocked by design.

- **2026-10-14 evening — Claude Code:** clean `main` at `5b7ed79` on entry; identity
  verified; installed APK byte-identical to the HEAD build (SHA-256). Owner gate for
  camera/microphone grant/revocation answered ("go") → **owner-confirmed PASS**
  (normal + private). Docs-only commit; latest implementation commit still `57ecb10`.

- **2026-10-14 afternoon — Codex continuation:** clean `main` at `13c1ee7` on
  entry; local identity verified. Camera/microphone permission slice verified and
  committed as **`57ecb10`**. Working tree clean after the ensuing docs commit
  (HANDOFF plus fixing commit references). Changes are app permission/lifecycle/UI code, new permission tests,
  loopback fixture/auditor, Python patches and documentation. No owner edits at entry.
  Permission controls are a bounded Phase 2 slice: location and site notifications
  stay blocked, Android grant/revocation checks need the owner. Historical notes follow.

- **Date:** 2026-10-14, midday (Claude Code). Owner: "Get caught up. Track any new bugs. Lets continue."
- **Branch:** `main` (local only; no remote, never pushed)
- **Latest implementation commits:** `76cb79a` (in-app EasyList/EasyPrivacy updates, Shield 0.5.0),
  `798af1b` (BUG-031 socket-check fix + `easylist.to` approved). Working tree clean after the
  ensuing docs commit. Git-ignored local files: `local.properties`, `logs\`, `tools\shield\node_modules\`.
- **Catch-up findings:** no crash/ANR entries for the app, no stray files, no owner-reported bug in
  this request. The app had been running since 08:14; its media session was **paused** (owner's
  YouTube video, position kept by the page), and it was checked paused again before installing.
- **Phase:** 2 — safe filter updates + rollback delivered (Phase 2 deliverable). Previous Phase 2:
  private tabs (`a100041`), history, session restore.

Previous snapshot (2026-10-13, evening, Codex):
- **Latest implementation commit:** `a100041` — isolated private tabs and BUG-030 session cleanup.
  **Previous milestone:** `b902076`. Late afternoon: `7586c94` (BUG-027 Clear
  keeps keyboard down), `2c93696` (BUG-028 test runs restore owner's tabs), `b902076`
  (BUG-029 stale position after seek). Afternoon: `f178bca` (BUG-024
  history from committed location), `7a483a3` (BUG-025 + BUG-026 media),
  `d5f6088` (YouTube 10 s skips + seek bar, Shield 0.4.3), `62545b0` (input guard).
  Morning: `f1f4720` (BUG-023 notification glyph), `d6b7b9a` (history),
  `f1a2d17` (media controls). Previous: `f1df08a` (BUG-020 test readiness),
  `54ca204` (normal session restore + BUG-019/022),
  `4cf0d9e` (BUG-021 bookmark validation). Previous milestone: `12bd958` (downloads).
  Earlier: `eaec5ed` (bookmarks), `e67f591` (tabs), `5cea647` (BUG-017), `3140bc9` (BUG-016),
  `c681f75` (BUG-005), `78565f9` (BUG-014/015).
- **Working tree:** clean after the ensuing docs commit. Git-ignored local files:
  `local.properties`, `logs\`, `tools\shield\node_modules\`.
- **This session added:** YouTube lock-screen skips/seek bar (owner-confirmed),
  BUG-024/025/026/027/028/029 fixes. Morning: history (Phase 2), lock-screen previous/next/skip/Stop
  controls, notification glyph.
- **Phase:** 1 in progress — browser shell + Shield panel/site controls + DuckDuckGo
  + load-error notices + YouTube scriptlets + background media + fullscreen +
  **tabs** + **basic downloads** delivered; **bookmarks** (Phase 2 item,
  owner-requested) and **normal session restore** delivered. All Phase 1 deliverables now exist on the phone;
  downloads await the owner's Files-app check.
  Launcher icon: **owner-confirmed** on the home screen (2026-10-12); themed
  icons are off on that phone, so the monochrome layer is unconfirmed.

- **Current milestone:** private tabs delivered on the phone (`a100041`), with real
  cookie/localStorage isolation, private popups, no History/session persistence,
  protected screenshots/task previews and private media cleanup. BUG-030 closed.
  Current working tree after implementation commit: clean; HANDOFF and bug commit
  reference are updated in the ensuing docs commit. Earlier session bullets above
  are historical; audible private-media confirmation remains pending.

## 2. Device

- **2026-12-26:** Pixel 9a and Pixel 10 (Android 17 / SDK 37): daily app **0.1.20/21**, installed over 0.1.19, profiles kept.

- **2026-12-25 night:** Pixel 9a: debug app installed over (0.1.20-debug), profile unchanged; canary app data cleared; no
  `adb reverse` mappings. Pixel 10: not used.

- **2026-12-25 evening:** Pixel 9a: debug app installed over (0.1.19-debug with BUG-124), profile unchanged, no `adb
  reverse` mappings. Pixel 10 not used. The suite no longer needs the phone upright for the date picker.

- **2026-12-25 later:** same two phones on USB. Pixel 9a: debug app installed over (0.1.19-debug with BUG-125), profile
  unchanged, 76 %, no `adb reverse` mappings. Pixel 10: status read only, nothing installed or driven.

- **2026-12-25:** USB **Pixel 9a** and **Pixel 10** together, both Android 17 / SDK 37. Pixel 9a: debug app installed over
  (0.1.19-debug), profile unchanged, 80 %, no `adb reverse` mappings; its History holds a YouTube visit from the check.
  Pixel 10: read only; 0.1.19 from 2026-12-21 18:15, no debug or canary app. Hold the 9a upright during the suite (BUG-124).

- **2026-12-21 late:** USB **Pixel 10**, Android 17 / SDK 37, 59 %, USB powered. Daily **0.1.19/20** installed 18:15,
  launched once and left in front, nothing playing. No debug or canary run on it.

- **2026-12-21:** USB **Pixel 9a**, Android 17 / SDK 37, 80 %, USB powered, the only device connected. Debug app
  installed over by `run_phone_suite.py` (0.1.19-debug, GeckoView 162.0.2), profile unchanged; no `adb reverse`
  mappings left; canary data cleared. Daily **0.1.19/20** installed 17:56 (firstInstallTime 2026-10-23 15:42:09
  unchanged), launched once and left in front, nothing playing. Pixel 10 not connected (still 0.1.18).

- **2026-12-16:** USB **Pixel 10** (owner's main phone), Android 17 / SDK 37, arm64-v8a, 100 %, USB powered, the
  only device connected. Daily **0.1.18/19** freshly installed 17:17 (no debug or canary app on it), launched once
  and left in front, nothing playing. No `adb reverse` mappings. The **Pixel 9a** (media phone,
  where the debug/canary test packages live) was not connected this session. Next session: check which phone is
  plugged in before any test run; the phone suite and canary expect the 9a's debug/canary setup.

- **2026-12-15:** USB Pixel 9a, Android 17 / SDK 37, 80 %, USB powered. Debug app installed over by
  `run_phone_suite.py` (GeckoView 162.0.1), profile unchanged; no `adb reverse` mappings left. Daily **0.1.18/19**
  installed 16:34 (firstInstallTime 2026-10-23 15:42:09 unchanged), launched once and left in front, nothing
  playing. Canary data cleared after the canary and the self-traffic watch. `ANDROID_SERIAL` set only in the
  session shell.

- **2026-12-08:** USB Pixel 9a, Android 17 / SDK 37, 73–76 %, USB powered. Debug app installed over by
  `run_phone_suite.py` (GeckoView 162), profile unchanged every run; no `adb reverse` mappings left. Daily
  **0.1.17/18** installed 11:41 (firstInstallTime 2026-10-23 15:42:09 unchanged), launched once and left in front,
  nothing playing. Canary data cleared after the canary and the self-traffic watch. `ANDROID_SERIAL` set only in
  the session shell.

- **2026-12-05 later:** USB Pixel 9a, Android 17 / SDK 37, 80 %, USB powered. Debug app installed over by
  `run_phone_suite.py`, profile unchanged every run. Daily **0.1.16/17** installed 11:18 (firstInstallTime
  2026-10-23 15:42:09 unchanged), launched once and left in front, nothing playing. Canary data cleared after the
  canary and the self-traffic watch. Android's print spooler still holds one never-printed "VOID HORIZON selected
  text" job (created 10:26, HP print service) from manual use; not touched. `ANDROID_SERIAL` set only in the
  session shell.

- **2026-12-05:** USB Pixel 9a, Android 17 / SDK 37, 76–80 %, USB powered. Debug app (0.1.15-debug + this
  branch) installed over by `run_phone_suite.py`, profile unchanged after every run. Daily 0.1.15 untouched.
  No reverse mappings left; the two test screenshots were pulled to `logs/` and removed from the phone.

- **2026-12-02:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Debug app on GeckoView 161.0.1 installed
  over by `run_phone_suite.py`, profile unchanged. Daily **0.1.15/16** installed 10:18 (firstInstallTime
  2026-10-23 15:42:09 unchanged), launched once and left running in front, nothing playing. Canary data cleared
  after the canary and the self-traffic watch. `ANDROID_SERIAL` set only in this session's shell.

- **2026-12-01 night:** USB Pixel 9a, Android 17 / SDK 37, USB powered. Debug app installed over by
  `run_phone_suite.py`, profile unchanged every run. Daily 0.1.14 untouched. Canary data cleared by the canary
  tool. No reverse mappings left.

- **2026-12-01 final:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Debug app installed over by
  `run_phone_suite.py` (source `9e2a02a`), profile unchanged every run. Daily **0.1.14/15** installed 12:40
  (firstInstallTime 2026-10-23 15:42:09 unchanged), launched once and left running in front, nothing playing.
  Canary data cleared after the canary and the self-traffic watch. `ANDROID_SERIAL` was set only in this
  session's shell. No reverse mappings left.

- **2026-12-01 evening:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Debug app (0.6.0 Shield source)
  installed over by `run_phone_suite.py`, profile unchanged every run; debug Appearance left on **Dark**. The
  first YouTube canary run was stopped by Claude Code for low PC memory; the owner-approved rerun completed
  (the canary app's own data is cleared by the script before and after). No reverse mappings left. Daily
  0.1.13 untouched.

- **2026-12-01:** USB Pixel 9a, Android 17 / SDK 37, 78–80%, USB powered, on the owner's home Wi-Fi with the
  home router at `192.168.88.1`. Debug app (0.1.13-debug, source `29288bc` plus tests) installed over by
  `run_phone_suite.py`, profile unchanged. The owner granted the debug app **Nearby devices**
  (`ACCESS_LOCAL_NETWORK` granted, `USER_SET`). Debug has extra tabs/history for `192.168.88.1` from the
  checks. Daily 0.1.13 untouched. No reverse mappings left.

- **2026-11-26 final:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Debug app installed over by the
  phone suite (source `2af6af7`), profile unchanged. Daily **0.1.13/14** installed 17:54 (firstInstallTime
  2026-10-23 15:42:09 unchanged), launched once and left running in front. Canary data cleared after the
  canary and the self-traffic watch. No reverse mappings left.

- **2026-11-26:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered; keyboard Gboard. Debug app
  installed over by the phone runner (built from `1e47b42`'s source), profile unchanged after every run. Daily
  0.1.12 not touched. Another app's paused media session was present and was not touched. No reverse mappings
  left.

- **2026-11-24:** USB Pixel 9a, Android 17 / SDK 37, 53% → 66%, USB powered. Debug app on 161 (installed over by
  the phone suite), profile unchanged. Daily **0.1.12/13** installed at 09:39 (firstInstallTime 2026-10-23
  15:42:09 unchanged), launched once, then the launcher was put in front. Canary data cleared by its script and
  again after the self-traffic watch. No reverse mappings left by this session.

- **2026-11-19:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered (not charging). Phone and PC were
  restarted by the owner before this session; no reverse mappings were left from the earlier runs, and none
  are left now. Debug app on 160.0.1, profile restored to its exact pre-run hashes (BUG-108) and unchanged by
  the final suite. Daily **0.1.11/12** installed at 19:43 (firstInstallTime 2026-10-23 15:42:09 unchanged),
  launched once and left open in front on New Tab (1 tab). Canary data cleared by its script. Old `*.xml` UI
  dumps from earlier sessions remain in `/data/local/tmp`; not created by this session, left alone.

- **2026-11-10 final:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Daily **0.1.10/11** installed
  over 0.1.9 at 09:54 (firstInstallTime 2026-10-23 15:42:09 unchanged), launched once and left open in
  front with its restored tabs, Shield Strict, no media service. Debug on 160 with the "Void Horizon Debug"
  name. Canary data cleared by its script. No reverse mappings or `/data/local/tmp` files left.

- **2026-11-10 later:** USB Pixel 9a, Android 17 / SDK 37, 77%, USB powered. The phone suite installed
  debug over (GeckoView 160; profile `compatibility.ini` `LastVersion=160.0_20261104181552`). Canary
  APK installed and its data cleared after the canary and self-traffic runs. Daily 0.1.9 untouched
  (lastUpdateTime 2026-11-04 20:01). No reverse mappings or `/data/local/tmp` files left.

- **2026-11-10:** USB Pixel 9a, Android 17 / SDK 37, 61%, USB powered. Debug 0.1.9-debug with the new
  label installed over by `adb install -r` at 09:06. firstInstallTime is unchanged (2026-10-12), and it
  launched with its 4 tabs restored. The daily release app 0.1.9 was not touched. The debug app was
  left open in front. No reverse mappings and no temp files left.

- **2026-11-05:** USB Pixel 9a, Android 17 / SDK 37, portrait. Daily 0.1.9/10 and debug both installed, no
  new install this session. The daily app's sheets and Tools are closed, no media service.

- **2026-11-04 final:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered. Daily release 0.1.9/10
  installed over 0.1.8 at 20:01 and left open in front. Debug matches `a2a7c85`. Canary data cleared by
  its script.

- **2026-11-04 night:** USB Pixel 9a, Android 17 / SDK 37, 80%, USB powered at session end. Clean
  debug installed over by the phone suite, source matching `9173a43`. Daily 0.1.8/9 not touched.

- **2026-11-04:** USB Pixel 9a, Android 17 / SDK 37, 78–79%, USB powered.
  Existing GeckoView 159.0.20261102144711 remains latest per the session checker.
  Short baseline background/screen-off and host-driven countdowns passed, so they
  do not reproduce the owner's particular stall. Accelerated independent-idle
  baseline stalled. Four protected profile hashes unchanged in each completed run.
  Owner noted automatic screen locking; subsequent tests are background-only.

- **2026-11-03 close:** USB Pixel 9a / Android 17 / SDK 37, powered. Release 0.1.8/9 unchanged by this
  work. Debug and canary carry `913c484`'s code, debug still labelled by its version; canary data
  cleared. Launcher in front, 0 started players, no reverse mappings.

- **2026-11-03 final:** USB Pixel 9a / Android 17 / SDK 37, powered, 80% at install. Release **0.1.8/9**
  installed over 0.1.7/8; firstInstallTime unchanged 2026-10-23 15:42:09; launched and left resumed,
  Shield panel closed, 0 started players. Debug has 159.0.1 and the refreshed rules at 0.1.7-debug
  (built before the version bump). No reverse mappings, temp captures or settings changes.

- **2026-11-03 (earlier):** USB Pixel 9a / Android 17 / SDK 37, powered, 77%. Debug 0.1.7-debug installed
  over with GeckoView 159.0.1 (profile `compatibility.ini`:
  `LastVersion=159.0.1_20261102144711`). Release package untouched: 0.1.7, installed 2026-11-01.
  Canary APK installed, data cleared. Phone left at the launcher, 0 started players, no reverse
  mappings, no settings changed.

- **2026-11-01 daily update:** 0.1.7/8 installed over 0.1.6/7 on USB Pixel 9a / Android
  17 / SDK 37, 80%. Same certificate; first install remains 2026-10-23 15:42:09. Release
  app was not running before install; launched once and left resumed, idle media.
  No settings changes, fixture browsing, reverse mappings or temporary canary captures.

- **2026-11-01 final:** USB Pixel 9a / Android 17 / SDK 37, powered, 80%. Final
  debug/test install-over and restart PASS; APKs retained. Release package still reports
  0.1.6. No project reverse mappings or owner recovery copies left; phone settings unchanged.

- **2026-11-01 Slice 12:** one authorized USB Pixel 9a, Android 17 / SDK 37,
  71%, charging. Explicit selected-device commands; no phone settings changed.

- **2026-10-31 Codex PDF batch:** USB Pixel 9a / Android 17 / SDK 37, 80%, powered.
  Debug install-over/profile-preserving focused batches; owner confirmed phone idle.
  PDF notice and native viewer screenshots inspected. No phone settings changed.
  Full/restart batches also PASS with APKs retained; final USB check 80%. No reverse
  mappings or owner-recovery copies left. Personal release 0.1.6 untouched.

- **2026-10-31 late evening:** Pixel 9a, Android 17 / SDK 37, USB powered, 80%. Debug/test APKs
  of the uAssets tree, then of the 10b tree, installed over via `run_phone_suite.py`; the canary app built, installed
  and cleared by its own script. No reverse mappings left. Release 0.1.6 untouched.

- **2026-10-31 evening:** Pixel 9a, Android 17 / SDK 37, USB powered, 79–80%. Debug/test APKs
  of the `e768bbe` work installed over via `run_phone_suite.py` (leave-installed flag). The
  canary app (`com.voidhorizon.browser.canary`) was built, installed and cleared by its own
  script twice. At the start the debug app held a **paused** media session (not playing); the
  install restarted that process. No reverse mappings left. Release 0.1.6 untouched.

- **2026-10-31 afternoon:** Pixel 9a, Android 17 / SDK 37, USB powered, 80% at start and end.
  Debug/test APKs on the `0295a84` tree installed over via connected tests, with the
  leave-installed flag. Font/Bold settings not touched. No reverse mappings left. Release 0.1.6
  untouched.

- **2026-10-31:** one authorized USB Pixel 9a, Android 17 / SDK 37; USB powered,
  charging, 65% at startup. Read-only settings: font scale **1.15**, Bold text adjustment
  **300**; neither setting changed. Debug/test APKs installed over via connected tests,
  always with `leaveApksInstalledAfterRun=true`. Latest test implementation `65f1e8d`.
  Personal release **0.1.6 unchanged**. Final full run/restart PASS; final USB power true,
  battery 80%. Font scale/Bold text still 1.15/300. No reverse mappings or guard copies left.

- **2026-10-30 night:** Pixel 9a, Android 17 / SDK 37, USB powered, 80%, portrait. Debug app
  on the `1b1805c` tree via connected tests, with the leave-installed flag. Release 0.1.6
  untouched.
  - Text settings: the owner turned Bold text off and set font size 0.85 for the run (gate A).
    Whether to turn Bold text back on is the owner's choice.
  - No reverse mappings left; no `vh-owner-*` guard copies left in `cache` or `no_backup`.

- **2026-10-30 evening:** Pixel 9a, Android 17 / SDK 37, USB powered, 80%. Debug app on the
  `645bc51` tree via connected tests, with the leave-installed flag. Release 0.1.6 untouched.
  The tests restored the owner's saved third-party-cookie choice (off). No reverse mappings left.

- **2026-10-30 midday:** Pixel 9a, Android 17 / SDK 37, USB powered, 80%. Personal release
  **0.1.6** installed over 0.1.5 (firstInstallTime unchanged 2026-10-23 15:42:09), launched
  once, left on MainActivity, nothing playing. Debug app on the `7bab509` tree via connected
  tests. Canary app data cleared by its script. No reverse mappings left.

- **2026-10-30 Slice 5:** one authorized USB Pixel 9a, Android 17 / SDK 37, USB powered,
  80%. Debug app `5b7467f` tree via connected tests (install-over); 0.1.5-debug. Personal
  release 0.1.5 untouched. No reverse mappings left. The debug app's search settings are
  back to DuckDuckGo with suggestions on (the default). Phone storage still holds two fixture
  screenshots from an earlier Codex run in the debug app's external files
  (`vh-reopen-fixture.png`, `vh-share-fixture.png`); left in place.

- **2026-10-30 Slice 7c:** one selected USB-authorized Pixel 9a, Android 17 / SDK
  37, awake with no playing media before batches; USB powered, battery 66% at the
  corrected full-run start (charging). Targeted install-over debug tests only;
  GeckoView 159.0.20261022150525, version 0.1.5-debug. Personal release 0.1.5
  unchanged. Debug APK 223,944,335 B, SHA-256
  `37acfd70b8ee32d7ff6234e52f59b198161ab2241124aee14f1915e69b878025`.

- **2026-10-29 late night:** one authorized USB Pixel 9a, Android 17 / SDK 37, USB powered,
  80%. Personal release **0.1.5** installed over 0.1.4 (firstInstallTime unchanged), launched
  once, left on its MainActivity, nothing playing. Debug app: `5228da3` tree via connected
  tests; its saved Shield level verified back to Balanced after the restart test. The canary
  app (`com.voidhorizon.browser.canary`) remains installed with its data cleared by the script.

- **2026-10-29 night:** one authorized USB Pixel 9a, Android 17 / SDK 37, USB powered, 80%.
  Release 0.1.4 (owner's daily app) untouched; debug `c67d669` tree installed over by
  connected tests (leave-APKs-installed). Nothing playing before/after; launcher in front at
  entry. Profile files unchanged per runner.

- **Slice 4 (2026-10-29):** USB Pixel 9a, Android 17 / SDK 37, powered at 80%.
  Debug installed over by guarded tests. Release remains 0.1.4 with update time 13:36:15.

- **2026-10-29 Codex Slice 3:** one explicitly selected USB Pixel 9a, Android 17 / SDK 37,
  USB powered, 80%. Debug install-over only; personal release 0.1.4 remains unchanged.

- **2026-10-29 evening:** Pixel 9a, Android 17 / SDK 37, USB powered, 80%. **Release 0.1.4 /
  versionCode 5** was installed over 0.1.3 (`firstInstallTime` 2026-10-23 15:42:09
  unchanged). It runs in front on the owner's restored tab, with no media session. The debug
  build is of `f7d0be4` (connected tests). The canary package was used by the YouTube canary,
  which clears its data. No reverse mappings.

- **2026-10-29 afternoon:** same Pixel 9a, Android 17 / SDK 37; one authorized USB device,
  USB powered, 80%. The debug build of `878a4db` was installed over by connected tests
  (leave-APKs-installed). Release 0.1.3 untouched. At the end there were no reverse mappings
  and no fixture listeners on 8711–8724. This session's screenshots were removed from the
  app's external files folder.

- **2026-10-29:** Pixel 9a, Android 17 / SDK 37; one authorized USB device, USB powered, 80%.
  The debug build of `5f691af` was installed over by connected tests (leave-APKs-installed;
  no uninstall or clear). Release 0.1.3 untouched. At the end there were no reverse mappings
  and no fixture listeners on 8711–8723.

- **2026-10-27 night:** same Pixel 9a / Android 17 / SDK 37, USB powered 80% (the transport ID
  changed once, so the cable was probably replugged; still one authorized device). **Release
  0.1.3 / versionCode 4 installed over 0.1.2** (`firstInstallTime` 2026-10-23 15:42:09
  unchanged). It runs in front on the owner's restored YouTube tab, nothing playing.

- **2026-10-27 evening:** Pixel 9a, Android 17 / SDK 37; one authorized USB transport, USB
  powered, 80% throughout, awake and unlocked. At entry: the interrupted run's canary process
  was alive, its media session inactive, and there were no reverse mappings. Debug build
  (GeckoView 159) installed over by the full suite (leave-APKs-installed). Canary package
  installed with its data cleared at the end. **Personal release 0.1.2 untouched (still
  GeckoView 158).** `/data/local/tmp` holds about 60 stray `*.xml` UI dumps from earlier
  sessions (not this one); left in place.

- **2026-10-25 evening:** Pixel 9a, Android 17 / SDK 37; one authorized USB transport,
  USB powered, 80% throughout. Debug build of `2878aa3` installed over by connected tests
  (leave-APKs-installed). Personal release 0.1.2 untouched. `adb`/`java` are not on this
  shell's PATH; use the SDK `adb.exe` and Android Studio JBR as the runner does.

- **2026-10-25:** Pixel 9a, Android 17 / SDK 37; one authorized USB transport
  selected explicitly by the runner. USB powered, 70% at entry / 79% at exit.
  ADB 37.0.1; Android Studio JBR 25.0.3, Gradle 9.6.1, AGP 9.4.1,
  Kotlin/Compose compiler 2.4.21, BOM 2026.09.00, GeckoView
  158.0.20261021001945. Debug install-over/test batches succeeded. Personal release
  remains installed as 0.1.2 / versionCode 3; firstInstallTime still 2026-10-23.
  No release install, signing, or release-profile operation in this session.

- **2026-10-23 evening:** one authorized USB Pixel 9a, Android 17 / SDK 37, USB powered,
  80%. Release 0.1.1 installed (untouched); debug `dcce26b` tree installed over by
  connected tests (leave-APKs-installed; debug APK 211,269,457 bytes). Profile hashes
  unchanged per runner. The owner was using the phone at the end (notification shade
  open during the last run); a test capture that showed private notifications was
  deleted from the PC and the app's test folder. No input sent after that.

- **2026-10-19 audit:** one authorized Pixel 9a, Android 17 / SDK 37, USB powered,
  battery 80% (held at 80%, not charging). ADB 37.0.1, JBR 25.0.3, Gradle 9.6.1; Gecko
  158.0.20261007201254 still latest. Debug build of the unchanged app code installed
  over by connected tests (leave-APKs-installed; **211,728,316 bytes**), no clear or
  uninstall. No owner media session before/after. End: app process gone, 0 reverse
  mappings, no listeners on 8711/8712/8719/8720, test screenshot removed from the
  app cache, four profile hashes identical to entry.

- **2026-10-18 npm acquisition (read-only):** one authorized Pixel 9a, Android 17,
  SDK 37; USB powered/charging, battery 80%. Explicit target selected. No profile
  reads, inputs, install, instrumentation, fixture process or reverse mapping.
  Installed browser remains `6436554`; rotation audio is owner-confirmed from the
  prior milestone. This host slice adds no phone runtime evidence.

- **Source/provenance slice:** one authorized USB-powered Pixel 9a / Android 17 /
  SDK 37, battery 80%, charging at read-only startup check. ADB 37.0.1, JBR 25.0.3,
  Gradle 9.6.1; pinned Gecko still current. Last installed app remains `6436554`.
  No install/launch/input/instrumentation, profile access, fixture or mapping.

- **Landscape slice:** authorized USB Pixel 9a, Android 17 / SDK 37, battery 80%
  at startup; ADB 37.0.1, JBR 25.0.3. Debug update (`6436554`) installed over, preserving APKs
  and saved profile. Tests request/restore only this Activity's orientation policy;
  no Android rotation/display/font settings changed. Sensory checks remain owner-only.

- **2026-10-18 source-bundle slice:** one authorized USB-powered Pixel 9a /
  Android 17 / SDK 37, battery 74% at read-only check. ADB 37.0.1. No install,
  launch, stop, input, instrumentation, profile access, fixture server or mapping.
  Last installed app remains `3099e4a`; this slice builds debug locally only.

- **2026-10-18:** one authorized USB-powered Pixel 9a, Android 17 / SDK 37,
  battery 100%. ADB 37.0.1, JBR 25.0.3. Debug update installed over through
  connected tests with leave-APKs-installed; no clear/uninstall. Debug APK
  **211,517,740 bytes** installed. Every completed run restored session/bookmarks/
  downloads/history byte-for-byte. No app playback was active before the first install.
  End: USB connected/configured, powered, battery 89%; app process gone, no recovery
  copies/test captures, no mappings/listeners on 8711–8718; all five helpers stopped.

- **2026-10-15 night (Claude Code):** one authorized USB Pixel 9a / Android 17 / SDK 37, USB powered
  75 % → 80 %, awake/unlocked throughout. Installed APK was byte-identical to the `b4b4675` build at
  entry; the `2cd5e3a` debug build (**211,314,268 bytes**, +3,628) is installed, over the old one by
  connected tests (leaveApksInstalledAfterRun), no clear/uninstall. Entry observation (not a bug): Android's low-memory killer ended Gecko child
  processes (media/tab/crash helper 18:27, GPU 20:26) while the main process lived; the audio
  service shows no app playback then, crash buffer has no app entries. End: launcher in front, app
  process gone, no app media session, 0 reverse mappings, 0 listeners on 8711–8718, no `vh-` files
  in the app cache.

- **2026-10-15 afternoon (Claude Code):** one authorized USB Pixel 9a / Android 17 / SDK 37,
  USB powered 80%. Debug build of the `b785292` tree (Shield 0.5.1) installed over by connected
  tests with `leaveApksInstalledAfterRun=true`; no clear/uninstall. A full connected run was
  stopped on the PC side (Claude Code low-memory reaper); the phone's instrumentation ended on
  its own and its guards restored session/bookmarks/downloads (hashes identical to entry, no
  `cache/vh-owner-*` backups left). End: launcher in front, app process gone, an idle cached
  `…debug.test` process; the only media session is **Amazon Music** (owner's, untouched).
  All eight mappings 8711–8718 removed, five fixture servers stopped, Gradle daemons stopped.

- **2026-10-15 HTTP implementation:** one authorized USB Pixel 9a / Android 17 /
  SDK 37, USB powered 80%. GeckoView 158.0.20261007201254. Debug APK
  **211,310,640 bytes**, installed over by connected tests with
  `leaveApksInstalledAfterRun=true`; no wipe/uninstall/signing change.
  Final full suite 122/122 and restart check 1/1 PASS. End: app stopped, launcher
  focused, eight project reverse mappings removed and five verified fixture
  servers stopped; zero listeners on 8711..8718. No performance recovery files.

- **2026-10-15 HTTP API audit:** one authorized USB Pixel 9a / Android 17 / SDK 37,
  USB powered 80%, unlocked, launcher focused. Read-only checks only; no installs,
  launches, stops, input, media/profile operations or mappings. Last successful
  install/build remains the unchanged 211,514,622-byte debug APK from prior work.

- **2026-10-15 BUG-049:** one authorized USB Pixel 9a / Android 17 / SDK 37,
  USB powered 80%. Existing debug APK (211,514,622 bytes, GeckoView
  158.0.20261007201254) reused; no install or APK change. Media stopped at entry.
  Successful short performance run restored saved tabs, with all four profile-file
  hashes unchanged. End: app stopped, launcher focused, unlocked, USB 80%, no
  reverse mappings or performance recovery files. No settings/other-app input.

- **2026-10-15 Codex catch-up:** one authorized USB Pixel 9a, Android 17 / SDK 37,
  USB powered, battery 80%, USB connected/configured. App process present; no
  launch/install/input/media or profile operation performed. No ADB reverse mappings
  listed. Last successful install remains the previous session's debug performance build.

- **2026-10-15 Claude Code:** one authorized USB Pixel 9a, Android 17 / SDK 37, USB powered,
  80 % throughout. adb/java are not on PATH in this shell: adb from
  `%LOCALAPPDATA%\Android\Sdk\platform-tools`, `JAVA_HOME` = Android Studio's `jbr` (JBR 25.0.3).
  Installed APK was byte-identical to the `823f993` build at entry. Debug builds installed over
  by connected tests (leaveApksInstalledAfterRun); debug APK 211,514,622 bytes. No clear/uninstall.
  End: app stopped (left so by the perf script), launcher in front, no app media session.

- **2026-10-15 accessibility:** one authorized USB Pixel 9a, Android 17 / SDK 37,
  USB powered 80%. `fb0a3d3` debug APK 211,514,407 bytes installed over through connected tests
  with leaveApksInstalledAfterRun=true. App-level landscape exercised and original
  Activity orientation restored. Phone display/font/accessibility settings untouched.
  End: launcher in front, USB powered 80%, no app media session; all five fixture
  mappings removed, four verified fixture server children/launchers stopped.

- **2026-10-14 — Codex downloads list:** one authorized USB Pixel 9a,
  Android 17 / SDK 37, USB powered 80%. Install-over focused tests ran with
  `leaveApksInstalledAfterRun=true`; no profile clear or uninstall. Initial
  focused run 6/7 (BUG-040), fixed rerun 7/7. Saved normal-session SHA-256
  identical before/after the initial run and both full runs. Final debug APK
  211,508,487 bytes (`effc7f1`) installed over; final suite 108/108. End: launcher in front,
  USB powered 80%, no app media session, zero fixture mappings/listeners.

- **2026-10-14 ~18:50:** Pixel 9a, Android 17 / SDK 37, USB 80 %. Debug build of `1898ac1`
  (APK 211,304,136 bytes) installed over by connected tests. End: the owner is using another
  app (not touched); VOID HORIZON backgrounded, nothing playing, 0 mappings, servers stopped.

- **2026-10-14 late night:** same Pixel 9a, Android 17 / SDK 37, USB powered 80 %. Debug
  build of `de7576d` (APK 211,140,852 bytes) installed over by connected tests; no clears.
  End state: VOID HORIZON running with the owner's restored tabs (session.json hash
  unchanged before/after), nothing playing, 0 mappings, servers stopped, no phone temp files.

- **2026-10-14 night (Claude Code):** one authorized USB Pixel 9a, Android 17 / SDK 37,
  USB powered, 80 % throughout. Debug build of `656aebc` (APK 211,138,612 bytes) installed
  over by connected tests with leaveApksInstalledAfterRun; no uninstall or data clear.
  **End state:** VOID HORIZON in front, nothing playing (media session inactive), 0 reverse
  mappings, all fixture servers stopped, no phone temp files. The owner granted the debug
  app CAMERA, RECORD_AUDIO and location (Precise) in Android during the gates.

- **Codex afternoon:** one authorized USB Pixel 9a, Android 17 / SDK 37, battery
  80%. USB data `connected=true/configured=true`; initially battery USB power was
  false, then USB powered true during the phone suite. Existing debug app installed
  over using connected tests with leaveApksInstalledAfterRun=true. No data clear.
  Final current debug APK installed; native Permissions panel captured and inspected
  at the phone's current font scale (logs/permissions-panel.png). Original saved
  normal tab restored on launch; no actual capture authorized. Panel closed,
  no app media session, USB powered 80%. At the final read-only focus check,
  Android's screensaver (`com.android.dreams.basic`, DreamActivity) was in front;
  the app's normal page is behind it. No input was sent to the screensaver.
  All project mappings/fixture listeners removed; no screenshot/UI temp files remain.

- **2026-10-14 (Claude Code):** one authorized USB Pixel 9a, Android 17 / SDK 37; USB powered,
  59 % → 78 %. Debug build of `76cb79a` installed over (connected tests, leaveApksInstalledAfterRun);
  no uninstall or data clear. **End state:** phone awake, unlocked, **notification shade open**
  (not opened by the agent; agent input stopped). VOID HORIZON running behind it with the owner's
  restored m.youtube.com tab, nothing playing. Live lists active: EasyList 202610141911, EasyPrivacy
  202610141903. 0 reverse mappings, all fixture servers stopped, no phone temp files.

- **Earlier Codex session:** one authorized USB Pixel 9a, Android 17 / SDK 37,
  USB powered at 80%. `a100041` debug APK installed over; final test APK includes the
  process-death verifier. No uninstall or data clear. Final app is in front on the
  normal tab switcher, showing New private tab; nothing playing/no media service.
  Existing saved normal tab is the earlier BUG-028 fixture page, preserved rather
  than silently replaced. Mappings 8711–8713 removed; project fixture helpers stopped
  at cleanup. APK 211,127,995 bytes.

- **Model / Android / SDK:** Pixel 9a, Android 17, SDK 37 (`sdk_full` 37.2),
  build DP11.260918.006 (`tegu_beta`), user build.
- **2026-10-13 afternoon session (Claude Code):** start: one authorized USB device,
  USB powered, 80 %, launcher in front (not the other app). The cable was pulled once
  by accident mid-session (owner told us); `adb reverse` mappings were restored.
  End: USB, authorized, awake, VOID HORIZON in front, nothing playing, no media
  service, 0 reverse mappings, fixture servers stopped. **Installed:** debug build of
  `62545b0` with Shield 0.4.3 (installDebug over; no clears).
- **2026-10-13 morning session start:** one authorized USB device, USB powered, battery
  75 %; app not running; no VOID HORIZON entries in the crash log buffer.
- **2026-10-13 session end:** USB, authorized, awake, unlocked, USB powered, 80 %.
  **Another app (`com.alarm.alarmmobile.android`, login screen) is in front** —
  see Safety notes. Installed: a **diagnostic** debug build of the `f1a2d17` tree
  plus one temporary `VHHistoryProbe` log line in `onVisited` (no URLs; the source
  change was reverted, not committed). Reinstall with `.\gradlew.bat installDebug`
  before owner testing. Last full suite ran on the clean `f1a2d17` code.
- **Connection at session end (2026-10-12):** USB, authorized; USB powered; battery 80 %;
  touch mode true. No lock-screen blocker in this Codex milestone. Historical
  Claude milestone: the phone locked twice; the owner unlocked it each time.
- **Installed:** `com.voidhorizon.browser.debug` 0.1.0-debug from the current
  `54ca204`/`4cf0d9e`/`f1df08a` working tree, Shield **0.4.1**,
  its test APK, and the two spike apps. Installed over by
  `connectedDebugAndroidTest` with `leaveApksInstalledAfterRun=true`; no clears or
  uninstalls this session.

## 3. What changed

- **2026-12-25, 0.1.20:** the app's own licence (GPL-3.0-or-later) and source address come first in **Licences & notices**
  (`ui/LicencesPanel.kt`, `strings.xml`).

- **2026-12-25, BUG-124:** the date dialog's calendar scrolls, so every day can be reached sideways. One line in
  `ui/PagePromptDialog.kt`.
- **2026-12-26, public-release decisions of 2026-12-25 withdrawn:** the owner made them in the wrong repository. This is a
  clear-web browser. There is no I2P release, no planned public 1.0 and no standing rule about Google developer
  verification; that question is simply undecided, not approved. The plan file and its rule in AGENTS.md §15 are removed.
  Unchanged: the public GPL-3.0 source on GitHub, APKs for the owner's own devices only, the licence notice in 0.1.20, and
  the `.onion`/`.i2p` separate-network message, which is older and unrelated.

- **2026-12-25, BUG-125:** `MediaPlayback.endedAsPause` starts the BUG-105 wait when a hidden page pauses itself within 1 s
  of its media's end, because Gecko may report the end only as a pause. Pauses the app asked for never count. Decision:
  handled in the app from the reported position; no page script, engine preference or native bridge. Not reported to
  Mozilla. `docs/YOUTUBE-BACKGROUND.md`.

- **2026-12-25, BUG-122 (`846227f`):** `tools/device/phone.py` picks the phone by model. Test packages only go to the Pixel
  9a; daily-app tools need a choice when both are connected. A Gradle guard refuses install and connected-test tasks
  without `ANDROID_SERIAL`. AGENTS.md §6.
- **2026-12-25, BUG-123:** `PagePrompts.onSharePrompt` opens Android's share sheet with the page's text and link. Decisions:
  no dialog of our own; the link stays as the page gave it (YouTube's `si=` included), like **Share via Android**; works
  in private tabs; no files; dropped after 5 s; the page never learns which app was chosen. `docs/PAGE-PROMPTS.md`.

- **2026-12-21, GeckoView 162.0.2 and 0.1.19 candidate:** catalog pin, notices (git `240969af…`), ARCHITECTURE row,
  ENGINE-UPDATE-CHECK version and version 0.1.19/20 (`gecko-bump-162.0.2.py`, `-docs.py`, `release-0.1.19.py`). No app
  code change. The engine's cubeb AAudio backend changed (Bug 2099037), hence the owner audio check before install.
  BUG-120: `INSTALL.md` added to the reviewed root files plus a test over all tracked paths. BUG-121: a YouTube hide
  case may name its list's exact replacement rule (EasyList `e006d4e4e9c8`); never accepted for the bundled set.

- **2026-12-15, GeckoView 162.0.1 and 0.1.18 (`b96a716`):** catalog `geckoview = "162.0.20261214154921"`
  (`gecko-bump-162.0.1.py`), notices pinned to git `ce6adfe3…`, ARCHITECTURE toolchain row and ENGINE-UPDATE-CHECK
  version (`gecko-bump-162.0.1-docs.py`), version 0.1.18/19 (`release-0.1.18.py`). No code change. Firefox 162.0.1 =
  MFSA 2026-142 (High, one layout fix). Delta: POM deps, `api.txt`, AAR manifest/proguard identical; `omni.ja` pref
  defaults change only for WebRTC SDP parsing and old `setParameters`; OneCRL dump refreshed. Decision: E: install
  kit skipped (owner answer "Skip E: entirely"; it is the desktop Electron kit).

- **2026-12-05 later:** Print is offered in private tabs too (owner decision), still with no other apps' text
  actions there (`print-selection-private.py`). BUG-117: `PrintSelectionTest` ignores spooler jobs it did not
  create and presses Back only with its own dialog in front (`print-selection-test-jobs.py`, `-nullable.py`).
  Version 0.1.16/17 (`release-0.1.16.py`). Details: `docs/PRINT-SELECTION.md`, `docs/PERSONAL-APK.md`.

- **2026-12-05, Print for selected text (`3491092`):** new `print/` package. `PrintSelectionDelegate` extends
  GeckoView's `BasicSelectionActionDelegate` and adds **Print** right after Select all. `TextPrintAdapter`
  renders the selection's plain text to a PDF for Android's `PrintManager` (`StaticLayout` + `PdfDocument` on a
  worker thread; 11 pt, half-inch margins, page numbers). `SelectionPrint` holds the unit-tested rules. The
  GeckoView host attaches the delegate to the shown session and detaches it on switch/release (patch
  `print-selection.py`). Fixtures `/password.html` and `/printmedia.html` (`print-selection-fixtures.py`).
  Decisions: plain text only, no page styles; >100,000 characters prints the start with a note; **not in private
  tabs**, the same switch as the owner's 2026-10-29 rule for other apps' text actions (easy to change if the
  owner wants Print there); never for password fields or where Copy is refused. No permission, dependency,
  engine pref or network change. Details `docs/PRINT-SELECTION.md`.

- **2026-12-02, GeckoView 161.0.1 and 0.1.15 (`9443ef6`):** catalog `geckoview = "161.0.20261130185826"`
  (`gecko-bump-161.0.1.py`), notices for `FIREFOX_161_0_1_BUILD1`, ARCHITECTURE toolchain row
  (`gecko-bump-161.0.1-docs.py`), version 0.1.15/16 (`release-0.1.15.py`). No code change.

- **2026-12-01 night, BUG-114/115/116 and Shield 0.7.1:**
  - BUG-115 (private tabs): new `browser/RefusedWindow.kt`, a hidden private throwaway `GeckoSession` that denies
    every load and window and closes after its load stops or fails (max 3 s). `BrowserTab.onNewSession` returns
    it in private tabs for external schemes, and for `.onion`/`.i2p` while Shield is active; `onLoadRequest`
    no longer denies `TARGET_WINDOW_NEW` in private tabs for those cases. Normal tabs unchanged. Engine bug kept
    upstream; draft `docs/UPSTREAM-BUG-115.md`.
  - BUG-114: an empty new-window address is `about:blank` (opens; Shield judges its later navigation).
  - BUG-116: only `VoidHorizonApp.tabs()` registers `closeRefusedPopup` (a test's second `TabManager` took over
    the app-wide callback and refused pop-ups stayed open as empty tabs).
  - Shield: `separateNetworkTarget` cancels `.onion`/`.i2p` in fresh page-opened tabs (defense in depth). Debug
    BLOCK report `type=separate-network` (normal tabs only).
  - Refresh: `@ghostery/adblocker*` 2.20.1 → **2.20.3** (`ghostery-bump-2.20.3.py`; lockfile: only the five
    Ghostery packages changed; no new hosts in the bundle URL list); uBlock filters at uAssets
    **`00e7663ed6f1`** (resources.json unchanged); YouTube case origins follow moved lines
    (`youtube-cases-uassets-00e7663.py`); Horizon Shield **0.7.1**; notices regenerated; docs versions.
  - Tests: `PrivateWindowRefusalTest` (7), `verify_private_refusals.py` audit, popup fixture cases
    intent/onion/i2p/hopi2p; `RequestInspectorTest` private case waits for its allowed sub-resources (timing race
    that failed the `request_inspector` audit once).
  - Patch scripts: `BUG-115-{private-refusals,private-fixtures,separate-network-evidence,https-i2p-fixture}.py`,
    `BUG-116-popup-close-owner.py`, `ghostery-bump-2.20.3{,-docs}.py`, `youtube-cases-uassets-00e7663.py`,
    `shield-0.7.1.py`, `request-inspector-private-wait.py`.

- **2026-12-01 final, BUG-113 pop-up rules (`9e2a02a`) and daily 0.1.14 (`ab90d45`):**
  - `tools/shield/src/popup-filters.js` (port of desktop `popup-filters.ts`): the lists' `$popup` rules
    (~2,870 with EasyList, ~100 from uBlock filters) become a second network-only engine per recipe, rewritten as
    `$subdocument` so `third-party`/`domain=` apply to the opener. Bundled `popup*.txt` (SHA-256 in
    `engine-info.json`); rebuilt and stored by list updates (each list keeps ≥ half of its bundled pop-up rules).
    Horizon Shield **0.7.0**.
  - App: `BrowserTab.onNewSession` asks Shield (`POPUP`, `ShieldController.popup`, 3 s) before a tab exists;
    a match or no answer completes with null. In a fresh page-opened tab, the extension refuses a listed first
    navigation or redirect hop against the opener (`originUrl`) and calls `tabs.remove` →
    `SessionTabDelegate.onCloseTab` → `TabManager.closeRefusedPopup` (page-opened tabs before their first page
    only). Off for the opener's site allows pop-ups.
  - **Private tabs skip the pre-check** (BUG-115): refusing a private tab's window outright keeps Gecko's private
    context alive after the last private tab closes (proved with a temporary probe class, not committed). In
    private tabs the refused pop-up appears briefly as a tab and Shield closes it.
  - Fixtures `tools/fixtures/popup_fixtures.py` (direct/link/blank/redirect/ok cases), audit
    `verify_popup_rules.py` (in the phone suite), `PopupRulesTest` (4 tests), release audit checks each recipe's
    pop-up file. Patch scripts `BUG-113-popup-{rules,app,fixtures,release,private,release-audit}.py`.
  - `ab90d45`: version 0.1.14/15 (`release-0.1.14.py`); list-selection audit host test updated for the always-on
    uBlock filters download (`shield-ublock-selection-audit-test.py`).

- **2026-12-01 evening, Appearance (`5853496`):** **Appearance** button in the top bar → Dark (default) / Light /
  System default (`engine/AppearanceSettings.kt`, `ui/AppearanceButton.kt`, light palette in `Theme.kt`, window
  and system bars follow). Gecko's `preferredColorScheme` switches open pages live; GeckoView ignores the
  builder value at startup, so `attach()` re-announces the saved choice. Patch `tools/patches/appearance-theme.py`.
- **2026-12-01 evening, Horizon Shield 0.6.0 (desktop BUG-142/143 parity; BUG-111, BUG-112):**
  - **uBlock filters** (`tools/shield/lists/ublock-filters.txt`, uAssets `filters.min.txt`, GPL-3.0) in every
    Balanced/Strict set, updated in the app from `ublockorigin.github.io` (**new self-initiated host**, added on
    the owner's request; release audit, `Watch-UidSockets.ps1` and notices updated). Version = `! Last modified:`.
  - One list recipe `src/list-text.js` (`list-text-1`) for build and updater: `!#if` resolved (Firefox Android),
    `#?#` → extended `##`, `##^`/`$replace=` dropped, scriptlet args percent-encoded (Ghostery backtick
    hardening), `trusted-` only from uBlock's own list, uBlock filters' YouTube rules removed.
  - Site scriptlets: `background.js` registers a host's scriptlets at its main-frame request (MAIN world,
    document_start, per cookie store, LRU 64, not YouTube/static hosts/Off sites).
  - BUG-112: per-list update canaries (`listCanaryFailures`), because uBlock filters masked a gutted EasyList.
  - YouTube Layer 1 attribution judged on the EasyList family + subset (as desktop); the shipped engine must
    still block every case. Engines grew ~29 → ~40 MB (debug APK 226.5 MB). Manifest 0.5.1 → 0.6.0.
  - Patches: `shield-ublock-filters.py`, `shield-list-canaries.py`, `shield-ublock-filters-app.py`,
    `shield-procedural-fixture.py`, `shield-ublock-selection-audit.py` (apply in that order; each replays clean
    on its own, but `shield-ublock-filters.py` no longer replays after `shield-list-canaries.py` changed one of
    its lines).
  - Not done: `$popup` rules (BUG-113), a switch for uBlock filters.

- **2026-12-01 later:** **Paste and go** (desktop `76d2d83`). `Modifier.appendTextContextMenuComponents` on the
  address field adds the item to Android's text toolbar (Compose foundation 1.12.1, new context menu on by
  default) only while the clip description has `text/*`; the clip is read only after the tap (item text, or
  its URI; never `coerceToText`). New `browser/PasteAndGo.kt` cleans like desktop/Chromium and limits 4,096
  chars; `BrowserTab.pasteAndGo` submits through `AddressInput`; new `TabNotice.PasteTooLong`. The first phone
  run crashed: Android's ICU regex rejects `(?U)`, which the JVM accepts; the whitespace class is now spelled
  out (caught before commit, so no tracker entry).

- **2026-12-01:** desktop parity check, then BUG-110. Desktop features since late October that Android lacks:
  Paste and go (agreed next), Shield pop-up rules / `:has-text` / uBlock filters list in Balanced and Strict
  (BUG-141/142/143; needs an audit of what the Ghostery engine on Android already covers, owner approval of
  list changes and a canary), and Dark/Light theme with forced dark websites (Gecko has no built-in forced
  dark; research first). Already on Android: Downloads Open, reopen closed tabs, link menu, image actions,
  history completion, bookmark folders/export. Not applicable: Web Serial, Google sign-in UA, Electron
  bumps, install kits.
  BUG-110: Android 17 local network protection blocked every local address (error 195, after a ~40 s TCP
  timeout); Gecko's own LNA was not the cause (top-level navigations are exempt). The app now declares
  `ACCESS_LOCAL_NETWORK`, explains a 195 and asks only after the user taps **Allow**, then retries. Like
  desktop BUG-136, a local address that refuses HTTPS offers **Open over HTTP** (normal tabs; never after
  certificate errors or for public hosts). Key files: new `browser/LocalNetwork.kt`, `BrowserTab.kt`,
  `LoadFailure.kt`, `ui/BrowserScreen.kt` (notice buttons now wrap in a FlowRow), manifest, strings.
  Decision: no pre-check before loading, so a first try on an ungranted install still waits ~40 s.

- **2026-11-26:** inline address completion, as in Brave (details: `docs/ADDRESS-SUGGESTIONS.md`). Typing
  `yo` shows `youtube.com` with the added part highlighted; Go opens the matching bookmark/history address
  exactly; typing over it or Backspace ignores it. Completion = the first local suggestion row, so the Slice 5
  rules apply (bookmarks first, 90 days, site first, addresses only, never private). Decisions: only a single
  typed character at the end completes (pastes, swipe words, `.com` key and middle edits never do, as
  Brave/Chrome treat pastes); a stale tail Gboard leaves while re-composing is dropped; the rows follow the
  typed part; own switch **Complete addresses as you type** (`inlineAutocomplete`, default on like Brave).
  Files: new `browser/InlineAutocomplete.kt`; `ui/BrowserScreen.kt`, `browser/SearchSettings.kt`,
  `ui/SearchOptions.kt`, `strings.xml` via `tools/patches/inline-autocomplete.py`; new phone test, audit
  `tools/fixtures/verify_inline_autocomplete.py` registered by `tools/patches/inline-autocomplete-phone-audit.py`.
  Test-writing notes: a key sent in the same frame as the focusing tap reaches the field before BUG-014's
  select-all, and a tab opened in code leaves the address field focused; the phone test waits for idle and
  uses the Tabs/Search options buttons, as a person would. No product bug found.

- **2026-11-24:** GeckoView 161 via `tools/patches/gecko-bump-161.0.py` (catalog only). Delta read: POM
  dependency set and `api.txt` identical to 160.0.1; changelog adds only `ScrollCaptureCallback`. AAR manifest
  drops the non-exported `socket` child-process service (socket process removed upstream); the reviewed
  `GeckoClipboardContentProvider` is unchanged, so `audit_release.py` needed no change. New ANGLE native
  libraries ship but are off on Android by default. `network.http.dictionaries.enable` is now true in release.
  No new self-initiated host (device socket check agrees). `notices.json` GeckoView lines, ARCHITECTURE
  toolchain row, ENGINE-UPDATE-CHECK version. Version 0.1.12/13 via `tools/patches/version-0.1.12.py`.
  Notices tooling note: Gradle keeps only `.module` metadata for most AndroidX modules, so
  `list_runtime_licenses.py`/`make_notices.py` find no POMs. Fix used: a throwaway Gradle init script (outside
  the repo) whose `fetchReleasePoms` task runs `ArtifactResolutionQuery` for `MavenPomArtifact` over
  `releaseRuntimeClasspath` and parent POMs. A committed helper would be a small follow-up.

- **2026-11-19:** GeckoView 160.0.1 via `tools/patches/gecko-bump-160.0.1.py` (catalog only; POM dependency
  set, `api.txt`, manifest identical to 160.0). `notices.json` GeckoView lines, ARCHITECTURE toolchain row,
  ENGINE-UPDATE-CHECK version. Version 0.1.11/12 via `tools/patches/version-0.1.11.py`. BUG-108 recorded with
  the recovery used: `resolve_bookmark_guard.py --choice restore`, a history cleanup that drops only test-host
  entries (`localhost`, `*.invalid`, `example.com`) visited since the interrupted run's start, checked by
  SHA-256 against the pre-run file, and one focused `HistoryStoreTest` run to restore the session.

- **GeckoView 160 (`30d5986`, `tools/patches/gecko-bump-160.0.py`):** Firefox 160, MFSA 2026-125 (57
  high, 0 critical). Delta read: POM rev `d84e7a69…` = `FIREFOX_160_0_BUILD1` (hg json-rev). POM:
  androidx.collection 1.6.0 → 1.7.0, kotlin-stdlib 2.4.20 → 2.4.21, nothing else. `api.txt`: experimental
  picture-in-picture API added (not used), `IPProtectionController.SERVICE_STATE_OPTED_OUT` removed
  (not used). Changelog: `onExternalResponse`'s `content-disposition` now carries a file name Gecko has
  validated with desktop's download rules. `DownloadNames` still sanitizes it; the download tests pass.
  Pref check: `network.captive-portal-service.enabled` reported MISSING in `all.js`. It moved to
  `StaticPrefList.yaml` with the same name and default `false` (only desktop `firefox.js` enables it).
  `engine-prefs.json` now names that file, and the check shows 26/26. Device evidence that it stays
  off: no captive-portal host in the fresh-profile socket check. AAR −3,666 bytes (91,494,920).
- **Worktree setup notes:** Gradle needs `ANDROID_HOME` (there is no `local.properties`) and
  `JAVA_HOME`. `npm ci` in `tools\shield`. The phone suite needs `logs\http-fixture-cert.pem` and
  `-key.pem`, copied from the main checkout's `logs`. The current-lists YouTube case needs
  `tools\canary\Update-ListCache.ps1` first. Stop Gradle daemons before the canary if PC memory is low
  (3.9 → 9.2 GB free this session).

- **2026-11-05 BUG-077:** `tools/release/ui_smoke_flow.py` holds the steps, `release_ui_smoke.py` is a thin
  main, `test_release_ui_smoke.py` has 20 host tests. The smoke opens and closes only its own New Tab,
  selects the original tab first, and detects sheets by `Drag handle` because a portrait sheet has no
  `Close sheet` node. New: `--no-fixture-tab`, `--package`.
- **2026-11-05 lists:** owner-requested **Check for updates** on the daily app installed newer lists.
  No source or bundled list changed.
- **2026-11-05 roles:** daily (`com.voidhorizon.browser`) holds the owner's real browsing and is the
  profile to protect most. Debug is the owner's test app; install over it and do not wipe it without a gate.

- **2026-11-04 BUG-107 and 0.1.9:** the Save-as expiry timer re-arms for the time left, because
  `postDelayed` and `elapsedRealtime` round separately. No other timer has this pattern. Version
  0.1.9/10.

- **2026-11-04 BUG-106:** `media/MediaPlayback.kt` makes the waiting page's session active for the
  handoff only, so a site's countdown timers run. Chosen over global timer prefs, which would let
  every hidden tab run timers. `setPriorityHint(HIGH)` was tried first and failed on the phone, so
  it was removed. New `--heavy` chain check; `watch_media_handoff.py` now streams its kept log lines
  because the phone's 256 KB buffer overflows within minutes. Details: `docs/YOUTUBE-BACKGROUND.md`.

- **2026-11-04 BUG-105 candidate:** `youtube-background.js` captures real engine
  visibility before its existing page override and remembers observed playing videos
  weakly. At trusted finite natural end while hidden, it refreshes YouTube's existing
  idle guard once. Pause/Stop/unload remove eligibility. Site autoplay/Cancel and
  other guards remain site-owned. A speculative native service timeout was never
  applied. Added accelerated idle/chain fixture, debug-only registration, four offline
  regressions, phone tests and host-driven profile-preserving diagnostic.

- **BUG-104 (`913c484`):** `FilterUpdateRules.due` ignores a completed check older than the package's
  `lastUpdateTime`; `appUpdateToApply` keeps the normal schedule when **Use previous lists** was chosen
  since that update (new pref `lastPreviousChoice`). New tool `tools\canary\Test-ListFallbackAfterUpdate.ps1`,
  canary package only. The first patch alone broke the choice; caught on the phone before commit.
- **Owner-confirmed PASS:** YouTube on 0.1.8, no ad or refusal while switching several videos.
- **uAssets `36fc9f83ebcf` (`e7f524e`):** 49 YouTube rules, +5/-5, all `www.youtube.com`: attestation
  rules swap uBO's `instream` marker for `inline` and add `yaf4`; `rpnt` reorders its markers.
  `m.youtube.com` rules unchanged. Upstream maintenance, not a fix for a seen failure. Resources stay
  Ghostery v2.20.1; Ghostery v2.20.3 not taken (resources unchanged, separate dependency work).
- **Daily 0.1.8 (`325f1f0`):** version-only commit packaging the two changes above. Hashes and limits
  in `docs/PERSONAL-APK.md`.
- **`docs/YOUTUBE-CANARY.md`:** a trailing note stranded appended rows outside the runs table; notes
  now sit above it.
- **GeckoView 159.0.1 (`eed5abe`):** fixes high-impact CVE-2026-120572 (Layout: Block and
  Inline), plus passkey related-origin and tzdata fixes. Delta read: POM dependencies identical;
  `api.txt`, GeckoView's manifest and build file, and all six pref source files byte-identical to
  159.0. The 27 commit titles show no media change. GitHub's compare lists only its first 300
  files, so file-level claims are limited to the files named here. POM revision `7b34a03a…` =
  `FIREFOX_159_0_1_BUILD1` = git `6181e6b5…` (hg-edge and lando agree). AAR +59,856 bytes.
- **BUG-103 (tooling):** the pref check silently read the 159.0 source for a dot release; it now
  refuses without `--ref`. AGENTS.md/CLAUDE.md step 4 updated in sync.
- **Owner report 2026-11-03 (recorded, nothing changed for it):** "So far, I haven't seen 1
  single youtube ad on the Android version"; "On Android, not one refusal play." Also recorded
  in `docs/YOUTUBE-VIDEO-ADS.md`. Owner aims to keep Android matching desktop where possible.
- **Not taken (rule change, owner's choice, see §6):** uAssets moved to `36fc9f83ebcf` (YouTube
  subset +5/-5) and Ghostery v2.20.3 (resources unchanged). The Shield rules are unchanged.

- **Daily 0.1.7 (`00fce2c`):** only the version bump is new code in this rebuild;
  existing verified HTML import, cookie controls, inspector, image/save-as choices,
  PDF tabs, text/zoom and YouTube work now reach the personal app. Existing signing
  identity retained; R8 archived with this APK. See PERSONAL-APK.md for hashes/limits.

- **Final Slice 12:** native text-only scaling (Follow Android or 75–200%) and optional
  force zoom, scrollable Reset/Done panel, no automatic reload/session replacement.
  `browser.display.os-zoom-behavior=2` corrects Gecko 159's default full-page interpretation.
  Normal/private share an explicit local preference, with no stored site/private URL.
  Seven new device tests, three JVM cases, six host-audit cases and recoverable owner
  settings guard. Test-only lifecycle/generation/geometry hardening preserves accessibility
  thresholds. App `e77904c`; tests `15556e9`; details in PAGE-DISPLAY.md.

- **Slice 12:** `PageDisplaySettings`, scrollable accessible radio/switch dialog,
  three JVM policy cases, native rendering/gesture/media scenarios, recoverable
  owner preference guard and strict server audit. See PAGE-DISPLAY.md. Existing
  source changes use three exact-anchor Python patches with verified no-op support.
  Follow-up patches record BUG-098/099/100 and the nontext geometry assertion.

- **2026-10-31 Slice 11:** native PDF recognition with bounded event-driven checks,
  stale-callback guards, explicit PDF Shield status; inert two-page fixture, seven phone
  cases and strict server audit. Attachment headers use confirmed download via the
  Firefox-159-verified preference. Strict NavigationPolicy unchanged. See PDF-TABS.md.
  Final implementation `df7a8de`; PDF fixture now marked binary in Git to preserve bytes.

- **Slice 10b, Ask where to save each file** (`docs/DOWNLOADS.md`; patch
  `slice10b-ask-where-to-save.py`):
  - Downloads → **Ask where to save each file**, off by default (`DownloadSettings`,
    `download-settings` prefs, excluded from backup). On: Download in the prompt makes the offer
    the one open save-as choice (`SaveAsGate`, JVM-tested); `DownloadSaveAsPicker` opens
    `ACTION_CREATE_DOCUMENT` once (`SaveAsDocument`) with the cleaned name and type.
  - A picked document receives the response through the normal save path (progress, Cancel,
    partial document deleted on cancel/failure; `"wt"`, then `"w"`). Listed by its picked name,
    without Open/Delete (no lasting document permission). Status "Saved where you chose".
  - Picker Cancel: response closed, nothing saved or listed. 5-minute limit: response closed,
    listed as cancelled. A late answer (after the limit or after the last private tab closed)
    deletes the empty document the picker created. Private tabs follow the switch.
  - Debug seams `pickerForTesting`, `pickerLimitMsForTesting`. Run guard
    `OwnerDownloadSettingGuard` starts every phone run with the switch off and restores the
    owner's value. Fixture `/download/held.bin` logs complete/aborted; audit `verify_save_as.py`
    is the suite's 28th.
  - Finding: GeckoView suspends an unread response's channel until the app reads. The 25 s
    time-limit run stopped at 7.7 MB of a 16 MiB, ~19 s transfer (earlier 8 MiB runs: 6.1 and
    7.3 MB, too close to the total, hence `slice10b-held-fixture-margin.py`), so a response
    waiting on the picker stays held.
  - Review fix before commit (`slice10b-expire-before-answer.py`): `chosen()` runs the expiry
    check before taking an answer, so an answer arriving after the 5-minute limit but before
    the timer fired can no longer drop the choice without closing the response.

- **uBO filter files from uBlockOrigin/uAssets** (`9ba2c65`) (owner decision 2026-10-31;
  `docs/YOUTUBE-VIDEO-ADS.md` Y3, `docs/FILTER-ENGINE.md`):
  - `update-ubo.ps1 -FiltersCommit` (default: current uAssets master via `git ls-remote`, printed)
    fetches the filter files from `raw.githubusercontent.com/uBlockOrigin/uAssets/<commit>/filters`.
    `resources.json` stays Ghostery's conversion at the engine release. `SOURCES.json` carries a
    `filters` block (source + commit); the quick-fixes/unbreak titles are now read as UTF-8.
  - `ubo-scriptlets.mjs` (new) splits scriptlet arguments like uBO's ArglistParser and
    percent-encodes each, the form Ghostery's mirror uses. Checked against the mirror:
    8,125/8,403 uAssets scriptlet rules byte-identical, 0 encoding-only differences.
  - `youtube-subset.mjs` converts selected scriptlet rules and leaves out `replace=` and `##^`
    (HTML filtering is off). `build.mjs` refuses a subset calling a scriptlet the resources lack;
    the list version is now `uAssets <12hex> · resources v2.20.1`.
  - Subset: **49 rules** (was 39). New: `trusted-edit-inbound-object` player-request rules,
    `trusted-replace-xhr-response`/`trusted-rpfr` fallbacks (www/tv), `json-edit-fetch-response`
    on m.youtube.com, two toast-hiding rules, `||ads.youtube.com^$badfilter` (no-op here).
    Dropped upstream: `trusted-json-edit-xhr-request`, `trusted-prevent-dom-bypass`, two
    `EXPERIMENT_FLAGS` sets. Layer 1 case origins moved; one case's rule changed upstream.
  - `ubo-freshness.mjs` compares the pinned uAssets commit with master (and still reports a
    newer Ghostery release). Notices list the uAssets subset as its own GPL-3.0 component; the
    source bundle requires a pinned uAssets commit and its notice.
  - Patches: `ubo-uassets-source.py`, `ubo-uassets-cases.py`.

- **YouTube Y1–Y3 (`e768bbe`)** (`docs/YOUTUBE-VIDEO-ADS.md`):
  - **Why:** desktop BUG-128. With its own player-data pruning on, YouTube refused signed-in
    playback; desktop moved that pruning to an off-by-default setting. Android uses uBO's YouTube
    scriptlets instead, and owner-confirmed signed-in playback (BUG-005). But it had no way out
    short of "Off for this site", its canary could not see a refusal, and its rules are pinned.
  - **Y1, canary:** `probe.js` reports `refusal` signal names (`enforcement-element`,
    `ad-blocker-text`); `canary_report.py` turns any into **FAIL "REFUSED: …"**.
    `VariantHooks.sanitize` (canary only) now relays those two names. The first live run showed
    that this whitelist was dropping the field (`youtube-refusal-canary-relay.py`), and
    `RelayTests` keeps the three files in step.
  - **Y2, setting:** Shield panel → YouTube → **Remove YouTube video ads**, on by default.
    - Off registers no MAIN-world scriptlets (`src/youtube-ads.js`). The registered hosts are
      YouTube's only, enforced by `youtube-ads.test.mjs`. Network and cosmetic rules are unchanged.
    - Saved as `youtubeAds` in `shield-sites-v1` (absent = on) and sent in INIT before READY. A
      panel change sends `YOUTUBE_ADS` and gets `YOUTUBE_ADS_RESULT`, which is saved only when
      applied. It shares the updater's one-at-a-time guard; a failed registration keeps the
      previous state. No reload or media change. Private tabs follow it read-only.
    - The BUG-085 run guard also keeps the owner's `youtubeAds` key. Old 4-field recovery copies
      are read as "absent".
  - **Y3, freshness:** `tools/shield/ubo-freshness.mjs` (developer tool; the npm registry plus the
    existing Ghostery mirror) reports the pinned inputs' age and a newer release's YouTube rule
    diff. First run: Ghostery **2.20.3** exists, with **+0/−0 YouTube rules and identical
    resources**, so an engine bump brings nothing for YouTube today.
  - AGENTS.md §10B and CLAUDE.md now carry the refusal verdict, the setting and the freshness
    check, kept in sync.

- **Slice 10a (`0295a84`), Download image / Copy image** (`docs/IMAGE-ACTIONS.md`):
  - The long-press image menu now offers Open image · **Download image** · **Copy image** ·
    Copy image address, in normal and private tabs.
  - GeckoView has no save-image API, so the app fetches the picture again through
    `GeckoWebExecutor`. Before that, Shield receives a new port command
    **`CHECK {request, tabId, generation, private, url}`** and answers `CHECK_RESULT`
    (`tools/shield/src/fetch-check.js`). The decision is the one the page's own image request
    would get: private transport, Off for this site, then the active engine with the page as
    the source. A `$redirect` result counts as blocked; no rules means unavailable.
  - On the app side, `FetchCheck.parse` accepts only that vocabulary and the asked URL or its
    HTTPS upgrade. Open checks time out at 5 s, at most 4 are open, and a port change answers
    them Unavailable.
  - `ImageFetch`:
    - anonymous fetch with no redirects (`FETCH_FLAGS_ANONYMOUS | NO_REDIRECTS`, plus
      `PRIVATE` in private tabs); the app follows each hop itself after a fresh CHECK, at most
      5;
    - no downgrade to plain HTTP (`ImageRules.schemeAllowed`);
    - one fetch at a time, 45 s overall.
  - Download hands the response to `DownloadController.offer`, which now returns false when
    another offer is waiting.
  - Copy reads at most 10 MiB, recognizes PNG/JPEG/GIF/WebP by their first bytes, and writes
    `cache/copied-images/{normal,private}/image-<uuid>.<ext>` (`CopiedImages`). It is shared
    through a non-exported FileProvider `<applicationId>.images`. A private copy is marked
    sensitive. The private directory is deleted when the last private tab closes
    (`DownloadController.endPrivateSession`) and when the process starts.
  - Outcomes show as `TabNotice.Image(ImageNotice)`, which go away after 8 s.
  - No dependency, permission or endpoint was added. The manifest gains only the provider.
  - Patches: `slice10a-image-check-shield.py`, `slice10a-image-actions-app.py`,
    `slice10a-image-fixtures.py`, `slice10a-image-audit-runner.py`. Fixture: `/pic/…` and
    `/beacon.js` on `context_server.py` (8724). Audit: `verify_image_actions.py`, the 26th.
  - Not included: request-inspector rows for app fetches; Slice 10b "Ask where to save".

- **2026-10-31, interrupted BUG-092 session completed in source:** `3a71948` retains
  Claude's per-test private-tab cleanup and explicit download/frame-probe ownership,
  adds a contained JUnit-failure regression, pins geometry font resolvers and exercises
  regular/300 weight at 280dp/2x, and scrolls lazy tab rows before selected assertions.
  `65f1e8d` hardens BUG-093's HTTP test: read the complete redirect-error state on the
  UI thread, exact HTTPS target and failure-kind assertions. No application/build,
  dependency, engine, Shield asset, permission, endpoint or artwork change.
  Reviewed Claude's Slices 8/9 and BUG-091 guard integration; no new product defect
  established. The old width failure's exact trigger is still unattributed; current
  unchanged and expanded tests pass with Bold text on. Temporary diagnostic preserved
  outside discovery in ignored `logs/claude-TempBoldDiag.kt.txt`.

- **Slice 8 (`1b1805c`), request inspector:**
  - Shield panel → **Open request inspector**: Shield's decision for each request of the
    current tab while it is open. Decisions: blocked, replaced, allowed, off for site,
    private-tab upgrade/block, unavailable. Newest first, at most 200 rows, with a discarded
    count.
  - **Redaction in the background script** (`tools/shield/src/inspector.js`): scheme plus
    registrable site, or a label (IP address, local name, separate network, unlisted site,
    data, blob, other scheme). The app accepts only that closed vocabulary
    (`InspectorBuffer.parse`).
  - **Opt-in, one tab:** the `INSPECT {tabId, on}` command over the existing port. It stops on
    close, tab switch, tab close and port disconnect. Opening never reloads; **Reload page**
    is explicit. Pause keeps Shield protecting.
  - **Storage:** in memory only, private tabs included; nothing saved or logged.
  - **Layout:** the sheet is a single LazyColumn, so rows keep their room in landscape
    (checked by screenshot).
  - **Not included:** rule attribution, cosmetics, tab-less requests. Also no network
    request, dependency, permission or manifest change.
  - **Files:** patches `slice8-request-inspector-shield.py` and `slice8-request-inspector-app.py`;
    the 25th audit is `request_inspector`; doc `docs/REQUEST-INSPECTOR.md`.
- **BUG-091 (`8fe9a0a`):** owner test copies live in `no_backup`. A stale bookmark copy
  makes the runner refuse until `tools/release/resolve_bookmark_guard.py` is run (details in
  Bug Tracker).

- **Slice 9 (`645bc51`), third-party cookies:**
  - **Before:** GeckoView 159's default was already cookie isolation
    (`ACCEPT_FIRST_PARTY_AND_ISOLATE_OTHERS`, 5, confirmed from `ContentBlocking.java` at
    `FIREFOX_159_0_BUILD1`), and the app set nothing.
  - **Owner decisions (2026-10-30):**
    - keep isolation as the default;
    - add the Shield panel switch **Block all third-party cookies** (`ACCEPT_FIRST_PARTY`, 1),
      off by default;
    - use the same choice for private tabs.
  - **`engine/CookiePolicy`:**
    - applies the stored choice to `cookieBehavior` and `cookieBehaviorPrivateMode` in
      `BrowserEngine.create`, before the runtime starts;
    - updates the live settings on toggle, so pages loaded afterwards use the new choice; an open
      page keeps its rules until reloaded.
  - **Not included:** per-site exceptions, network requests, dependencies and manifest changes.
  - Storage-access requests stay denied by the existing permission rules.
  - Desktop parity: desktop also has an opt-in switch, but its default (Chromium's) is weaker.
  - **Fixtures:** `cookie_fixtures.py` serves `/cookies/top.html` on localhost, which embeds
    `/ok/cookie3p.html` from 127.0.0.1. The server logs only the run's synthetic cookie, as
    `tp_cookie`.
  - **Audit:** `third_party_cookies` (24th), 15 phases plus a check for stray requests.
  - **Doc:** `docs/THIRD-PARTY-COOKIES.md`.

- **Slice 6a (`7bab509`), bookmark folders + HTML export:** `BookmarkFolder` and an optional
  `folderId` per bookmark; one level, max 200, names 1–80 code points with the desktop
  cleaning rule, unique ignoring case. Delete folder → its bookmarks become Unfiled.
  `bookmarks.json` stays schema 1 until a folder exists; the first schema-2 write copies the
  schema-1 file to `bookmarks-v1-backup.json` once. Writes now fsync before the atomic move.
  Damaged folder records are dropped on load; a missing folder → Unfiled. Manager: New folder,
  Export…, All/Unfiled/folder chips, Rename/Delete folder, ✎ now edits title + folder.
  `BookmarkExport` builds escaped Netscape HTML (Unfiled first, then folders, oldest first,
  32 MB cap); `BookmarkExportFile` writes it with mode `wt` to the document picked through
  `ActivityResultContracts.CreateDocument("text/html")`, off the UI thread. Doc:
  `docs/BOOKMARK-FOLDERS.md`. Patches `slice6a-bookmark-folders.py`, `slice6a-bookmarks-panel.py`.
- **Personal release 0.1.6 (`e4fb8c8`):** Slices 7c, 5 and 6a reach the daily app.
  `docs/PERSONAL-APK.md` has the build record.

- **Slice 5 (`5b7467f`), local address-bar suggestions + Bing:** while editing a normal
  tab's address, up to five rows under the bar: bookmarks first (HTTPS, shorter), then
  normal-tab history from the last 90 days, newest first; site roots only until the input
  passes the host (desktop BUG-123 rule). Addresses only, never titles; host without case,
  the rest exact; no `.onion`/`.i2p`/credentials. A tap opens the row; Go still means what
  was typed. Never in private tabs. Switch "Suggest from bookmarks and history" in Search
  options (pref `localSuggestions`, default true). `SearchProvider.BING` →
  `https://www.bing.com/search?q=` on Go only. Rows instead of the desktop's inline
  completion: rewriting the field while Gboard composes is fragile, and a row shows the
  full address first. Files: `browser/AddressSuggestions.kt`, `ui/AddressSuggestionRows.kt`,
  `SearchSettings`, `SearchProvider`, `SearchOptions`, `BrowserScreen` (Toolbar takes the
  bookmark and history stores). Doc: `docs/ADDRESS-SUGGESTIONS.md`.
- **Review of Codex Slice 7c:** read the production diff (`ListSelection`, INIT/selection,
  `background.js` startup and `runMode`, per-recipe update keys, bundled digest checks) and
  the test guard. No defect found. Notes, not bugs: the engine now waits for INIT before
  loading (was parallel); the four extra binaries add ~15.8 MB of assets (documented);
  stored update records can now exist for up to six recipes.

- **Slice 7c (`b5cabe5`):** fixed EasyList/EasyPrivacy/Fanboy toggles with at least
  one core list on; Fanboy off makes Strict unavailable and returns to Balanced.
  Native choice saved atomically with the level after apply; sent in INIT before
  the selected engine's first READY. Private follows the global choice but cannot
  edit it. Four extra binaries per variant, separate per-recipe update/rollback
  records; no disabled-list download or activation. UBO stays included. Actual
  selected list names appear in site status. No new endpoint/dependency/licence.
  BUG-084 validates bundled digest/canaries; BUG-085 protects owner choice keys
  while testing a deterministic baseline. [Details](docs/SHIELD-LIST-SELECTION.md).

- **Slice 4:** `ClosedTabRules` + `TabManager.recentlyClosed` keep max 25 normal URLs
  in memory. Reopen creates a fresh protected normal session; private UI and API cannot
  consume the list. `TabsPanel` has Undo close / Recently closed / Clear in one scrollable
  sheet. No forms, credentials, session objects or titles retained. Instrumentation
  cleanup clears its ephemeral fixture entries. Three patch scripts include exact
  preflight/no-op refusal; disposable baseline/application/no-op/mismatch checks PASS.

- **2026-10-29 Codex Slice 3:** local `browser/PageShare` validation/cleaning and
  `ui/PageShareButton` (Tools → Share). Native chooser gets the original HTTP(S) address
  and sanitized subject; copies include original/clean/title + link. Private disclosure
  precedes sharing and copies are sensitive. No new dependency, endpoint or permission.
  Integrations use `slice3-page-share.py`; share server audit uses `slice3-share-audit.py`.
  BUG-081 `eff5cae` replaces ambiguous image-error completion in both fixtures with HTTP 204.
  Review also corrected overstated BUG-080 no-leak claims and recovered 0.1.4 acceptance.

- **2026-10-29 evening — private tabs lose Android text actions (`f7d0be4`); release 0.1.4
  (`1ee40c3`):**
  - GeckoView's view installs its own `BasicSelectionActionDelegate` for the shown session.
    `GeckoHost` now calls `enableExternalActions(!tab.isPrivate)` on every update, because one
    view is reused for every tab. Patch `private-no-text-actions.py`.
  - Version bump patch `version-0.1.4.py`. Release record: `docs/PERSONAL-APK.md`.

- **2026-10-29 — Slice 2, long-press menu (`abcbda3`), and test tooling (`878a4db`):**
  - **Repro first** (temporary test, deleted):
    - Text selection already worked through GeckoView's built-in toolbar: Copy, Select all,
      Android text actions, and Paste for page clipboard reads.
    - A long-press on a link or image did nothing, because there was no `onContextMenu`.
    - So Slice 2 became just the link and image menu. Selection is unchanged.
  - **What was added:**
    - `browser/LinkMenu.kt` (pure rules; opening goes through `AddressInput`)
    - `ui/LinkMenuDialog.kt`
    - `TabManager.openInBackground`: an unselected tab after the current one, using the same
      `prepareRestore` path as restored tabs, so it loads only when selected
    - a notice with Switch (`TabNotice.OpenedInTab` / `OpenTabLimit`)
    - patch `slice2-link-menu.py`
  - **Decisions:**
    - Lazy background tabs: no network, playback or history until you switch.
    - No Referer.
    - Private tabs open only private tabs, and their copies are marked
      `EXTRA_IS_SENSITIVE` (Android 13+).
    - `javascript:`, `data:` and similar get no menu; `.onion`/`.i2p` are copy-only.
    - Download image and Copy image are deferred to Slice 10, because they need a fetch path
      through Shield.
    - A page that cancels `contextmenu` gets no menu (GeckoView's behaviour, tested).
  - **New tooling:**
    - fixture `tools/fixtures/context_server.py` on **8724**
    - audit `verify_link_menu.py` (full-run audits now total 18)
    - the copy tests save and restore the phone's clipboard
  - **BUG-079** (fixture report race) and **BUG-080** (tab-churn guard sampled a transient
    spike) are test-tooling fixes, explained in the tracker.

- **2026-10-29 — Slice 1, page dialogs and form pickers (BUG-078, `5f691af`):**
  - Root cause: no `PromptDelegate`, so GeckoView 159 dismissed every prompt
    (`sendSuccess(null)`). It is now set in `BrowserTab.newSession()` through
    `prompts/PagePrompts.kt`.
  - Dialogs (`ui/PagePromptDialog.kt`):
    - alert / confirm / prompt (with **Don't allow more dialogs from this page** from the
      second dialog)
    - select / multiple select
    - date, month, week, time and datetime-local pickers, and a colour picker
    - file upload, using the system picker and an app-cache copy
    - Stay/Leave and Send the form again?
    - HTTP sign-in, never saved
  - The app names the site from the committed address. Page titles and HTTP realms are not
    shown.
  - Decisions:
    - Uploads are copied into the app cache because `FilePrompt.confirm(Context, Uri[])`
      turns documents into storage paths the app can't read (the same approach as
      android-components).
    - Folder upload, proxy auth and cross-site sub-resource auth are dismissed.
    - Time-picker colours are set locally, because the theme has no container roles.
  - New tooling:
    - fixture `tools/fixtures/prompt_server.py` on port **8723**
    - audit `verify_page_prompts.py`, now in the runner's full-run audits (17 in total)
    - a debug-only test seam, `PagePrompts.pickerForTesting`
  - Limit: a background tab's prompt can arrive only once that tab is selected again.

- **2026-10-27 — GeckoView 159 + YouTube ad regression checks (`972530c`, `7875253`):**
  - Gecko **159.0.20261022150525** (MFSA 2026-118). BUG-073: a 158 profile came up with the
    built-in Shield `userDisabled` (GAP-GK-10). `ShieldRecovery` clears only USER/APP flags;
    others fail visibly. BUG-074 (download-name test), BUG-075 (fixture report cache
    busting), BUG-076 (stale disconnect notice; new `ShieldReconnectTest`).
  - YouTube checks per `docs/YOUTUBE-CANARY.md` and AGENTS.md §10B: Layer 1 in `npm test`,
    Layer 2 `Invoke-YouTubeCanary.ps1` on the separate `canary` build type.
  - **Canary fix this session (in `7875253`):** earlier runs were INCONCLUSIVE because the
    probe's play-button coordinates were page-relative. The tap landed on the chrome's
    Shield row and opened the Shield panel over the player. The script now adds the
    GeckoView holder's screen bounds from a UI dump; the first run after that was 5/5 PASS.

- **2026-10-25 evening — BUG-035/045 closure (Claude Code, `2878aa3`):**
  - **BUG-045 root cause, from `ui-test` 1.12.1 bytecode:** roots register on
    `ON_RESUME` and unregister on any other event, so a paused Activity has "no compose
    hierarchies". `AccessibilityLayoutTest.bug045RenderWaitsForAPausedActivityToResume`
    reproduces the exact exception with the old sequence and proves `render()` waits.
  - **BUG-035 mechanism, from the retained server log:** the failing load's cross-site frame
    document was served, but its `frame-inner.gif` was never requested (the frame was
    never parsed). Shield (synchronous `onBeforeRequest` only; no `StreamFilter` path)
    and the freezer are ruled out. Engine residue is GAP-GK-9.
  - **New probe:** `FramePageStopProbeTest` (5 process scenarios: once each in full runs,
    stress when selected) plus `tools/fixtures/verify_frame_probe.py`, now in the
    runner's full-run audits (patch `BUG-035-frame-probe-audit.py`).
  - **Lesson:** an `assumeTrue` in `@Before` is written as `<failure>` in AGP's XML (first
    full run refused, 144 real passes + 5 assumption entries). Do not gate androidTests
    with assumptions; the probe uses repeat counts instead.

- **2026-10-25 — BUG-072 (host tooling):** `phone_results.py` requires fresh XML,
  validates bare suites and AGP aggregate wrappers against actual testcases,
  rejects failed/empty/mismatched focused results and aggregates all classes/files.
  `run_phone_suite.py` applies this to both batches, retains automatic restart
  XML separately, and records PASS/FAIL/failure details. Eighteen regressions and
  two exact-anchor/idempotent Python patches. No browser behavior change.
  BUG-005 is owner-confirmed closed for usual-video no-pre-roll/audible play/Stop
  on the installed personal 0.1.2; broader sensory claims are not inferred.

- **Maven/Gecko provenance (2026-10-19, Claude Code).** Details and numbers:
  `docs/MAVEN-GECKO-SOURCES.md`. `gecko_provenance.py`: POM revision `eb9a6e3a…` → git
  `3c71aeac…` confirmed by hg json-rev, lando hg2git and GitHub `FIREFOX_158_0_BUILD2`;
  6/6 Mozilla signatures verified with `gpgv` (isolated home/keyring) against the
  primary+subkey pinned from Mozilla's 2026-08-10 security post — POM, module, sources
  JAR, the cached shipped AAR, `SHA256SUMS`, the 815 MB source tarball; 314/317 GeckoView
  Java sources byte-identical in the signed tree, 0 different. `acquire_maven_sources.py`:
  122 modules classified, 72 source JARs bound to cached binaries by repository SHA-1
  (KMP file names from Gradle module metadata), class `SourceFile` correspondence
  4,498/4,830 exact path, gaps itemized. `upstream_fetch.py`: shared bounded fetcher,
  host allowlist, one reviewed redirect (hg → hg-edge).
  Decisions: Maven PGP signatures retained but not verified (no pinned signer keys);
  the full tarball is opt-in (`--engine-source`); Git for Windows' `gpgv` needs relative
  `./` paths (it reads `C:\` as a URL scheme).

- **2026-10-19 audit (Claude Code).** Reviewed: BUG-054 fail-closed startup permission
  check (`BrowserEngine`, `StoredSitePermissions`; late results ignored, retry only
  after failure, debug-only fault hook), BUG-055 queued-address guard (`BrowserTab`),
  BUG-056 compact landscape chrome (`BrowserScreen`; tools Back handler is composed
  after page Back, so it wins), their tests/fixtures, and all release/source tooling
  (`source_bundle`, `rebuild_source_bundle`, `collect_npm_metadata`,
  `acquire_npm_sources`, `dependency_sources`, `audit_release`, `candidate_preflight`).
  The preflight's aapt2/apksigner parsers were re-checked against real SDK output
  from the debug APK — they hold. Two defects fixed:
  - **BUG-060:** `candidate_preflight.apk_assets` allowed only app assets + `omni.ja`;
    `:app:mergeReleaseArtProfile` shows 3,007 library rules, so AGP packages
    `assets/dexopt/baseline.prof` + `.profm` in release. Now exactly that pair is
    accepted (both or neither, ≤ 4 MiB, ART magic). Patch
    `tools/patches/BUG-060-release-art-profile-assets.py`; docs/RELEASE-PREPARATION.md.
  - **BUG-061:** `landscape_server.py`/`LandscapeLayoutTest` moved 8719 → **8720**;
    8719 stays never-listened (LoadErrorTest, HistoryTest). Patch
    `tools/patches/BUG-061-landscape-fixture-port.py`; docs/ACCESSIBILITY.md commands.
  - Note: a multi-class `-Pandroid.testInstrumentationRunnerArguments.class=A,B` ran
    only the first class here; run classes one per invocation (or the full suite).

- **Pinned npm upstream sources:** `tools/release/acquire_npm_sources.py` checks
  a trusted inventory SHA against committed lock/SRI tarballs, fetches six GitHub
  commit archives with explicit bounds, and inspects paths/links/licences/build
  recipes/manifests/source maps without extraction or upstream execution. New
  output only under ignored logs; completion index last. Offline repeat requires
  both trusted inventory/index hashes and preserves all evidence. See
  `docs/NPM-SOURCE-ACQUISITION.md` for archive hashes, findings and limitations.

2026-10-18 — release source/candidate preparation:
- Inventory derives 122 Maven modules, three metadata-only BOMs, 119 Maven notice
  components and 17 npm inputs from committed files and verified caches. Preserves
  exact Gecko POM SCM and cached artifact checks; full source/friendly-tag mapping
  remain unverified. Maven source-JAR candidates are explicitly unverified; none cached.
- Thirteen npm tarballs include gitHead. Explicit host-only metadata collection
  on registry.npmjs.org resolves the other four after exact lock identity/URL/SHA-512
  reconciliation: 17/17 declared commits, six repositories. No repository code
  downloaded/executed. Original source/build correspondence remains pending.
- Candidate preflight uses the existing SDK/JBR, trusted APK and certificate hashes,
  actual binary manifest/resources, committed main assets/pinned Gecko omni.ja,
  ABI/DEX and R8 evidence files. Debug certificate/fixture assets fail closed.
  `PREFLIGHT_PASS_DEVICE_NOT_RUN` is intentionally separate from runtime acceptance.
- BUG-058: corrected historical prose tally to 117 Apache + 1 MPL + 4 proprietary
  modules, including three Apache metadata platforms; 119 notice components are
  114 Apache + 1 MPL + 4 proprietary. Generated in-app notices already match.

2026-10-18 — BUG-056 landscape viewing:
- Available windows at least 480dp wide, wider than tall and under 480dp high start with secondary
  tools collapsed. Address/navigation stays; compact Shield status opens details,
  Tools expands the existing labeled actions. Hide tools/Back restores page space.
- Fullscreen/Find retain Back priority. Expanded tools/large text keep the existing
  scroll cap; startup permission failures, Shield errors and HTTP warnings remain.
  The same address editor and GeckoHost stay in place across reflow/rotation.
- New `LandscapeLayoutTest` covers geometry, tools, scrolling, engine retention,
  local 2x text/address edits and media state/stop. Dedicated loopback scroll fixture
  uses port 8719; media uses the established 8711/8712 quiet-tone fixture.

2026-10-18 later — Codex source-bundle preparation:
- Deterministic ZIP from an explicit Git commit's blob objects, never working
  files. Safe-path/private-file policy, per-file SHA-256, no-overwrite/idempotent
  publication under ignored logs. Internal hashes are not authenticity proof;
  optional against-Git validation and a trusted whole-ZIP hash bind provenance.
- Filter/uBO input hashes, 17 npm tarball SHA-512/name/version records, offline
  notices and Gecko catalog/POM/module/AAR reconciled. Exact POM SCM revision
  retained; friendly notice tag-to-SCM mapping explicitly unverified. Full upstream
  sources/toolchains/Maven binaries are not bundled; distribution gates unchanged.
- Offline replay extracts into a new scratch directory, uses fresh npm cache and
  empty npm config, suppresses lifecycle scripts/audit/funding/update checks,
  rebuilds Shield and compares every output before engine/Node tests. No Gradle
  or phone command is present in the replay tool. Original source/assets untouched.

2026-10-18 — Codex:
- BUG-054: startup permission errors/timeouts previously called the success-only
  completion callback. Now fail closed, show a bounded failure/retry, ignore late
  results, and release queued pages only after a successful real query. No new
  endpoint, dependency, permission or engine change. Four fault-injection cases
  use synthetic pages, never grant owner capabilities, and prove server ordering.
- BUG-055: the real initial-blank callback erased a queued submission's address.
  Reproduced 1/1 on the phone, then fixed by extending BUG-022's restored-address
  guard to pending submissions. Focused rerun 1/1 PASS. Screenshot QA also corrected
  the permission-wait placeholder so it does not blame a ready Shield.
- Release preflight: fresh merged manifest/resources/assets audited; Gecko AAR's
  consumer R8 rules inspected. Corrected the old "only MainActivity exported"
  claim: AndroidX ProfileInstallReceiver is exported with privileged DUMP permission.
  New `docs/RELEASE-PLAN.md` and read-only `tools/release/audit_release.py` cover
  backup/profile paths, fixture isolation, signing, release acceptance and rollback.
  Release packaging and R8/runtime testing still require owner decisions.

2026-10-15 night — Claude Code, Phase 4 preflight (`f64f2a0`, `2cd5e3a`; no signing/release build):

- **Runtime reconciliation:** `releaseRuntimeClasspath` = 122 Maven modules; every POM declares a
  licence (116 Apache-2.0, GeckoView MPL-2.0, **4 Google Play services client libraries under the
  proprietary Android SDK License**: `play-services-fido` → `-base`/`-basement`/`-tasks`, pulled by
  GeckoView's POM for WebAuthn). Also Media3 (HLS), SnakeYAML, Guava, JSpecify. Merged release
  manifest: Play services adds only a non-exported `GoogleApiActivity` + version meta-data (no
  self-starting component). Shield npm bundle matches the record. New offline
  `tools/licenses/list_runtime_licenses.py`. `docs/THIRD-PARTY.md` updated.
- **Licences & notices screen:** New Tab → **Licences & notices** (bottom sheet, same style as
  History) lists 137 components by licence with version/source/attribution; **Licence text** opens
  the full Apache-2.0 / MPL-2.0 / MIT (tldts) / GPL-3.0 / CC BY-SA 3.0 text (reflowed paragraphs,
  selectable); Play services terms by URL only. All from `assets/notices/` — no network, no link
  opening. `notices.json` generated by `tools/licenses/make_notices.py` (aborts on unknown
  licence/missing text/Gecko version ≠ catalog; `--check` for staleness). Gecko bump routine
  (AGENTS §10A + CLAUDE.md, in sync) now regenerates it. Wiring via `tools/patches/licences-panel.py`;
  new `notices/Notices.kt`, `ui/LicencesPanel.kt`, `LicencesTest` (2). Toolbar untouched.

2026-10-15 night — Claude Code (BUG-052 closed, BUG-053 `cef2e84`):

- **BUG-052 Verified/Closed:** the pending full regression run completed (see §4).
- **BUG-053 (low, test tooling, found by the post-run profile hash check):** every connected run's
  first Activity restored the owner's saved tabs, so the selected real tab (signed-in
  `m.youtube.com`) loaded with the owner's cookies and gained a History visit; the opt-in real-site
  test's `example.com` visits were never cleaned. `OwnerSessionGuard` now writes a synced, verified
  cache copy and removes `session.json` for the run (tests start on a blank tab), restoring exact
  bytes at the end without creating the engine (`VoidHorizonApp.tabsOrNull()`, `mediaOrNull()`).
  `FixtureHistoryCleanup` also removes run-time `example.com` visits. Patch
  `tools/patches/BUG-053-owner-tabs-set-aside.py`. README test-run notes updated. No product
  behavior, dependency, network policy or engine pref changed (`tabsOrNull` is unused by the app).

2026-10-15 afternoon — Claude Code (audit + BUG-052, `b785292`):

- **Audit of Codex work:** `11d77db` HTTP exceptions reviewed (trusted error page: hashed CSP,
  `isTrusted` tap, exact-origin escape, no bridge; warning/History guards; debug-only `.invalid`
  DNS). `7b9192f` OwnerSession.ps1 reviewed: rejected backups never restore, staged hash-checked
  rename. One defect found: BUG-052.
- **BUG-052 (medium, regression):** BUG-050's guard denied every non-loopback private
  `http://` request natively and in the extension, before HTTPS-only could upgrade it, so
  `http://` links to HTTPS sites no longer opened in private tabs ("HTTP exceptions are
  unavailable"). Reproduced on the phone with a new opt-in real-site test. Fix: Shield 0.5.1
  **redirects** private `http://` → `https://` for all request types (cancels `ws://`), also
  when a normal tab holds an exception; native navigation refuses private `http://` only while
  Shield is not Active. A failed upgrade still shows the (reworded) private HTTP notice: the tab
  remembers the upgraded host:port until a web page commits. A phone trace showed a late
  `about:blank` page-stop clearing it in a second private session; fixed before commit.
  No new host, dependency, permission or engine pref. Docs: README, HTTP-EXCEPTIONS, PRIVATE-TABS.
- New opt-in test argument `vhRealSites=true` (PrivateHttpUpgradeTest loads `example.com`, IANA).

2026-10-15 — HTTP exceptions delivered:

- Owner approved the supported session-scoped origin exception. On a normal tab's
  HTTPS-only error with active Shield, `HttpErrorPage` shows only the exact origin,
  a local unencrypted warning and **Allow HTTP until browser restart (normal tabs)**.
  A trusted touch invokes Gecko's documented error-document method; fixed hashed
  CSP, no native bridge or certificate bypass. Same-origin normal tabs/reload share
  consent; other origins/ports require their own. Committed HTTP gets an insecure
  banner. Warning/error callbacks do not create visits or rename previous History.
- **BUG-050:** phone/source exposed Gecko's forced sharing across private AND
  container contexts. Tried context separation, measured failure, removed it.
  The action is normal-only. Native private HTTP/WS navigation plus the extension's
  pre-readiness/pre-site-Off all-request guard prevent private inheritance. HTTPS,
  WSS, existing loopback fixtures and native private cookie/storage isolation stay.
- **BUG-051:** failed warning-state mitigations based on page-start/request/location
  callbacks are superseded by buffering the HTTP location until a successful engine
  page-stop; a title guard prevents renaming the preceding real History entry.
- Engine timeout-probe pref now false, global HTTPS-only still true. Debug-only
  instrumentation DNS mappings use exact `.invalid` hosts; no normal-startup or
  release override and no persisted DNS/LNA test prefs. Temporary LNA hypothesis
  removed: the original pixel-named control matched a real filter; `photo.gif`
  provides the established allowed control without bypassing security.
- New deterministic HTTP/TLS fixtures, private transport JVM/Node regressions,
  trusted-touch phone tests and server auditor. All existing-source changes are
  reproduced by the committed Python patch sequence; API history retained in
  `docs/HTTP-EXCEPTIONS.md`. No dependency/list source/approved host changes.

2026-10-15 — HTTP exception preparation:

- Pinned Gecko 158 source audit found no public one-navigation HTTPS-only flag.
  The documented custom-error-page API adds a session-scoped exact-principal
  permission; public ContentPermission mapping does not expose it for removal.
  This does not meet the recorded one-navigation scope (GAP-GK-7).
- Found conditional anonymous origin-root HTTP probes during slow HTTPS upgrade
  failure, enabled by engine default (GAP-GK-8). Not phone-observed this session.
  Zero-HTTP-before-consent acceptance needs the helper disabled and phone-tested.
- Wrote evidence, supported alternatives and explicit normal/private/multi-tab/
  restart/server-audit acceptance plan in `docs/HTTP-EXCEPTIONS.md`. Asked the
  owner to choose native session-scoped origin exception (recommended, honest
  warning), isolated temporary-tab prototype (separate cookies), or defer.
  Existing authorization for an HTTP button remains; only broader scope is gated.

2026-10-15 — BUG-049 performance backup safety:

- `OwnerSession.ps1` owns explicit validated-backup/absent-original/removal state.
  Rejected backups never restore; failure before removal leaves the original intact.
  Recovery revalidates the backup and a same-directory staged copy before rename,
  checks the final hash, then removes the backup. Failed recovery keeps evidence.
- Every ADB call now uses a captured explicit target and checked native exit status.
  File probes return explicit PRESENT/ABSENT, never treating transport failure as
  absence. Primary and recovery errors are reported together. Restore does not need
  the screen unlocked and will not stop owner-started media. Package input restricted
  to this project's app IDs. No engine/profile-format/network-policy change.
- `tools/perf/tests/Test-PerformanceSafety.ps1` runs the actual script with fake ADB
  and synthetic bytes: no sleeps, reports or device operations. 25 failure/success
  scenarios PASS. Python patch reruns as a verified no-op.

2026-10-15 — Codex catch-up:

- Reviewed current docs/Git, recent private-download fix and performance code/tests.
  Found BUG-049 in performance backup rejection: cleanup restores even an unvalidated
  backup. Reproduced by running the actual script against an isolated fake ADB with
  synthetic in-memory files; no real device commands. Logged Open, high/tooling.
- Documented the script's current failure-path risk. No browser fix/new feature,
  dependency, network policy, artwork or release change this session.

2026-10-15 — Claude Code (audit + BUG-047 + performance baseline):

- **Audit of Codex `effc7f1` (downloads list) and `fb0a3d3` (accessibility):** product code
  reviewed (ledger bounds/atomic writes, exact MediaStore ownership checks, confirm-before-delete,
  owner-journal guard drains writes before restoring, ResponsiveToolbar's five-child invariant holds).
  **Patch-script provenance:** replaying each commit's scripts on its parent in a throwaway
  worktree reproduces the committed source (only residue: hunks a later script made on a file
  the commit created). At HEAD four scripts ABORT without writing (`downloads-list`,
  `BUG-039-download-test-exact-cleanup`, `BUG-042-responsive-browser-controls`,
  `BUG-045-layout-test-root-readiness`) because later scripts refined their output — expected,
  safe, and disclosed by Codex for the accessibility ones. No Codex defect found.
- **BUG-047 (`fd3b609`, found in the audit, predates the downloads list):** the normal-tab download
  status card showed a private download's name, also after the last private tab closed (when
  FLAG_SECURE lifts); a pending private offer outlived its session. Status card now filters by the
  selected tab's mode; `TabManager.close` → `DownloadController.endPrivateSession()` declines a
  pending private offer, drops finished private items, forgets running private ones when they end.
  `PrivateDownloadsTest` (2). Docs: DOWNLOADS, PRIVATE-TABS, README.
- **Performance baseline (Phase 3 "measured performance"):** `MainActivity` reports Fully drawn via
  `ReportDrawnWhen { engine.navigationAllowed }` (patch `perf-report-fully-drawn.py`; no new
  dependency). New `tools/perf/Measure-Performance.ps1` (cold/hot start, ready time, PSS, idle CPU;
  sets the owner's `session.json` aside in cache, restores it SHA-256-identical, app left stopped;
  refuses while media plays / another app is in front / a backup exists) and
  `PerformanceBaselineTest` (tab-churn memory with per-process breakdown; media continuity
  while address bar, Find, Shield, Downloads and tab switcher are used). Results in
  `docs/PERFORMANCE.md`: cold first frame median 712 ms, ready 1685 ms, hot 34 ms; blank New Tab
  658 MB PSS; ~100 MB per open tab (one Gecko content process each); churn −11 MB after warm-up;
  idle CPU 0.28 s/min foreground, 0.38 s/min background.
- **BUG-048 (`fe17fcf`, test tooling):** the final full run's private-tabs audit failed once
  (`recover: documents=2`). Recovery reloads in a new session by design; the test raced it. Test now
  waits for the reload; the auditor requires 2 documents, the second without the private cookie.

2026-10-15 — Codex, `fb0a3d3` (owner: "lets continue"):

- Responsive browser controls: stable five-child toolbar measurement switches
  between one/two rows; secondary tools wrap; glyph padding no longer squeezes
  scaled text. Find query is full width; count/actions wrap and IME brings the
  group into view. Chrome scrolls within 65% of usable height; page keeps 35%.
  New-tab explanation/version scrolls. Tab switcher exposes Role.Tab/Selected and
  a heading. No engine/media/profile/network/artwork/dependency change.
- BUG-042 (narrow/large-text input clipping) and BUG-043 (missing tab selection)
  reproduced on phone before fixes; corrected regressions PASS. BUG-044 fixes test
  orientation restoration. BUG-045 tracks a cold replacement-composition root
  registration failure; bounded readiness mitigation added, cause unconfirmed.
  BUG-046 fixes the test's confusion between clipped visible bounds and measured
  touch-target size; IME insets are explicitly dismissed before geometry fixtures.
  See docs/ACCESSIBILITY.md. Actual TalkBack speech is still owner-dependent.

2026-10-14 — Codex, `effc7f1` (owner: "Get caught up. Track any new bugs. Lets continue to the next slice"):

- **Downloads list:** Downloads beside Find; active normal Cancel plus 100 terminal
  records with name, bytes received, start time and status. Schema v1 at
  `files/profile/downloads.json`; bounded atomic worker writes, damaged copies
  retained/newer schema protected. No private record, source URL or site persisted.
- **File actions:** explicit Open prepares ACTION_VIEW/read grant for an exact
  still-owned MediaStore row; recognized program files cannot open. Remove entry
  keeps the file. Delete file confirms its name first. Ownership, name, size,
  creation time and MediaStore database version checked on a worker before action.
  Missing/changed/no-viewer failures are visible. No new dependencies, permissions,
  endpoints, engine prefs, services, release work or artwork changes.
- **Limits:** earlier files are not scanned; Android 8–9 keeps app-folder saves and
  metadata without Open/Delete controls. Active transfers are not resumed/restored;
  keep app open for long transfers. Existing response streaming/Shield/authentication
  remains the mechanism. See `docs/DOWNLOADS.md`.
- **Bugs:** BUG-038 active-card eviction; BUG-039 filename-prefix test deletion;
  BUG-040 active/completed duplicate lazy key found on phone; BUG-041 fixture journal
  eviction at capacity. All patched and device-verified. Exact file
  test cleanup plus recoverable byte-for-byte owner-journal guard added.

2026-10-14 ~18:50 — Claude Code (owner: "share works. Now lets continue!"):

- **Find in page (`1898ac1`):** `browser/FindInPage` (Gecko `SessionFinder`, generation
  guard against late results, 256-char bound, highlight-all + link outline) and `ui/FindBar`
  (field, "n of m"/No matches with polite live region, ↑ ↓, Aa match case, ✕). Find button
  beside Permissions. Closes on page start, reload, tab switch/new tab/page-opened tab, tab
  close, crash, and Back (BackHandler before fullscreen's). Fixture `find_fixtures.py`
  mounted in `shield_fixture_server.py`. Finding: Gecko 158 counts matches in same-origin
  **and cross-origin** frames. Docs: `docs/FIND-IN-PAGE.md`.

2026-10-14 late night — Claude Code (owner: "go ahead with share/VIEW intents"):

- **Incoming links (`de7576d`):** `VIEW` http/https + `SEND` text/plain filters on
  `MainActivity`. New `browser/IncomingLinks` (pure parser + Intent adapter) re-validates
  everything (explicit intents bypass filters), ignores extras/clip data/component/selector,
  Recents relaunches and recreated activities. `TabManager.openIncoming`: links → new normal
  tab via `submit()` (address rules, waits for Shield + stored-permission check); shared text
  → `TabNotice.Shared` card with Open/Search, nothing sent until tapped; tab limit →
  `TabNotice.TabLimit` on the current tab. Never private, never replaces the current page.
  Docs: `docs/INCOMING-LINKS.md`. Patch scripts: `incoming-links.py`, `-tab-limit-wording.py`
  (lint PluralsCandidate), `-no-setintent.py` (setIntent removed: unused, and it broke
  ActivityScenario teardown).
- **BUG-037 (`f2d751d`):** `patch_support.apply` reported a pending deletion as applied
  (silent no-op). Fixed detection; read-only harness showed no other script's state changed.
  **Caution:** while building that harness, executing the old *non*-`patch_support` spike
  scripts appended duplicates to two files; restored to HEAD. Never run old patch scripts in
  bulk.
- Finding (tests): `startActivity` from an instrumentation test creates a second
  `MainActivity` (the rule's instance lives in the test package's task). Tests deliver via
  `callActivityOnNewIntent`; real routing is checked with `adb shell am start`.

2026-10-14 night — Claude Code (owner: "Get caught up. Lets continue"; "go" on both gates):

- **Camera/mic gate closed** (docs `9c01f33`): owner-confirmed grant + Block-and-reload in
  normal and private tabs; camera service CONNECT/DISCONNECT and appops logs match.
- **Location consent (`656aebc`):** same per-document model as capture. Gecko asks the site
  permission first (with the top-level URI); the app validates the requester's origin
  (`thirdPartyOrigin`, private `^…` suffix stripped) against the tab's exact origin, prompts
  "Allow location?", then opens Android's dialog (FINE+COARSE requested together; either is
  enough). Gecko's following `onAndroidPermissionsRequest([FINE])` is granted once, via a
  per-document token. Research: GeckoView 158 uses only `AndroidLocationProvider` →
  `LocationManager`; network provider only with `geo.provider.use_mls/testing` (now pinned
  false in engine-prefs.json). **No new self-initiated host**, so no network gate was needed.
- **BUG-036 (found during research, fixed in `656aebc`):** GeckoView stores every
  content-permission answer (`EXPIRE_NEVER`) and honours a stored ALLOW without asking.
  New `permissions/StoredSitePermissions` removes app-answered records at startup
  (navigation now also waits for this, bounded 5 s), after each answer and on page
  commit. Removal uses value 0 (UNKNOWN_ACTION); GeckoView's documented `VALUE_PROMPT` re-adds
  a record (found on the phone in the first fixed run). This relies on Gecko internals;
  `LocationPermissionsTest` guards it at every bump. Storage-access/autoplay/DRM/tracking
  records untouched.
- Files: `permissions/{CapturePermissions,CaptureRuntime,StoredSitePermissions}.kt`,
  `engine/BrowserEngine.kt`, `browser/BrowserTab.kt`, `ui/SitePermissions.kt`,
  `MainActivity.kt`, manifest (+2 permissions, hardware features not required),
  `engine-prefs.json`, fixture `kind=location`, `verify_location_permissions.py`,
  `LocationPermissionsTest` (6 tests), FoundationLaunchTest reviewed set. Three patch
  scripts: `location-permissions.py`, `-uri-nonnull.py`, `-reviewed-set.py`.

2026-10-14 afternoon — Codex:

- Camera/microphone blocked by default; Permissions → Ask for this page enables
  exact secure-origin consent in the live selected foreground tab. Android app
  capability preparation is clearly separate from site consent because Gecko's
  Android callback has no requesting URI. Android authorization and later actual
  media-origin validation must both succeed. Camera/mic hardware only; other
  privileged requests denied, autoplay/DRM policy preserved.
- Consent is in memory per document, including private mode, and resets on
  navigation/recovery/restart. Switch/background/close cancel pending prompts;
  explicit Block-and-reload ends that page's streams. No endpoint/dependency,
  engine version/pref, Shield asset, profile format or artwork change.
- Bugs allocated: BUG-032 queued-navigation consent race, BUG-033 report-fetch
  acknowledgement race in the new fixture, BUG-034 Android-stage callback lifetime;
  all three fixed and device regressions pass. BUG-035 tracks one unexplained
  shared search-fixture ready timeout in a full run (isolated 4/4 passed).
  See Bug Tracker and docs/SITE-PERMISSIONS.md; verification in progress below.

2026-10-14 — Claude Code (owner gate answered: **"Automatic + Check now"** for `easylist.to`):

- **In-app list updates (`76cb79a`, Shield 0.5.0):** EasyList/EasyPrivacy download from `easylist.to`
  in the Shield background (HTTPS, no cookies/referrer/redirects, 8 MiB/60 s bounds). Validation and
  parsing run in a Worker (strict UTF-8, title/version, no downgrade, trusted scriptlets stripped,
  rule-count bounds, canaries). One atomic `storage.local` write `{current, previous}`, then the engine
  swap. Startup chooses stored current → previous → bundled. Automatic only while the app is open
  (startup + foreground) when lists are older than their Expires period, with backoff; **Check for
  updates** and an **Automatic updates** switch in the panel, with a network disclosure. Full design:
  `docs/FILTER-UPDATES.md`.
- **Shared engine recipe** `tools/shield/src/engine-compose.js`: the build output is byte-identical,
  and `update.test.mjs` proves the runtime recipe rebuilds both committed engines from the shipped inputs.
- **Test tooling:** debug-only fixture channel `http://localhost:8714/lists/{scenario}/…`
  (`tools/fixtures/list_update_server.py`), `verify_filter_updates.py`, `FilterUpdateTest`,
  `tools/shield/explain.mjs` (which filter blocks a URL). Instrumented runs suspend automatic checks.
- **Approved host recorded:** AGENTS.md §10A, CLAUDE.md, ARCHITECTURE, README, `Watch-UidSockets.ps1`.
- **BUG-031 (`798af1b`, test tooling):** socket check missed the short list download; it now samples on
  the phone about every 0.1 s.
- Finding (fixture only, fixed before commit): EasyPrivacy's generic `/m.gif?` rule blocked the first
  marker image name. Same class as the earlier `/pixel.gif?` finding: fixture image names must avoid
  tracker-pixel patterns (check with `node tools\shield\explain.mjs`).

Codex slice — 2026-10-13 (`a100041`):

- Native `usePrivateMode(true)` tabs; immutable mode inherited by popups and recovery.
  Tab switcher and browser show Private tab. Normal cookie/storage preserved; private
  tabs share temporary data until the last private tab closes. No private addresses,
  titles or selection in session.json/History; last normal close saves a blank session.
- `PrivateTabNotice.kt`: disclosure and app-window FLAG_SECURE while any private tab
  is alive. Bookmark page-toggle disabled in private; manager/history new-tab actions
  follow the current mode. User-saved downloads remain on disk, as disclosed.
- Gecko DNS/HTTP file logging disabled in every build; previous project net.log*
  files removed on startup. Engine prefs/dependencies/Shield assets/artwork unchanged.
- Private Android media metadata is generic. Closed-session media callbacks are ignored;
  late window/navigation callbacks cannot create another tab. Private media tab close
  releases its service/controller; no stream extraction or second player.
- BUG-030: recovery left the replaced GeckoSession open. Phone regression using a
  simulated crash callback failed before, passed after close-before-replace.
- Four preflighted/idempotent Python scripts, PrivateTabsTest, synthetic storage/cookie
  fixtures, server auditor and Test-PrivateTabs.ps1. Details: docs/PRIVATE-TABS.md.

Late afternoon — 2026-10-13, Claude Code (owner: "go ahead with BUG-027"; confirmed
YouTube 10 s skips + Stop on the lock screen, History lists YouTube; #9 "clean"):

- **BUG-027 (`7586c94`):** captured on the phone with new `FailureCapture` (screenshot,
  semantics, keyboard state): Cancel on the Clear dialog returned focus to the search
  field, the keyboard slid back up mid-tap and the tap became a drag. Clear now clears
  focus with the **sheet's own** `LocalFocusManager` (first attempt used the activity's
  and failed 3/3 — the sheet is its own window).
- **BUG-028 (`2c93696`):** tests navigate/close the owner's real tabs; the last fixture
  page reloaded on next launch and entered History (owner's 1:11 PM "newtab tabpop").
  `OwnerSessionGuard` (called by the one listener, `FixtureHistoryCleanup`) snapshots
  `session.json` at run start and restores it at run end after
  `SessionStore.stopSaving()`. Two failed attempts first: (1) late tab saves overwrote
  the restore — **this replaced the owner's open YouTube tab with a fixture page**
  (owner told; page is in History); (2) a comma-separated second `listener` never ran.
- **Finding:** in this AGP/UTP setup a comma-separated runner argument keeps only its
  first entry (`class=A,B` ran only A; `listener=A,B` registered only A).
- **BUG-029 (`b902076`):** a position report sent before the app's own seek could
  arrive after it; the next skip started from the old position (one ⏪ moved 20 s).
  Reports far from the target within 1.5 s of an app seek are ignored.

Afternoon — 2026-10-13, Claude Code (owner: "Get caught up, lets continue"):

- **Found at start:** an uncommitted, undocumented Codex slice (12:12–12:31): owner
  option A for Blocked #8 (YouTube page script), BUG-024 fix, BUG-025 logged and fixed,
  focus-guarded `Send-AppInput.ps1`. Unit/Node tests passed; never run on the phone.
- **YouTube 10 s skips + seek bar (`d5f6088`, Shield 0.4.3):**
  `assets/shield/youtube-media-controls.js`, MAIN world, top frame, YouTube hosts
  only, declares seek handlers and finite position for YouTube's own video. Two
  defects found on the phone before commit: (1) the debug-only fixture match carried
  a port (`localhost:8711`); Gecko match patterns cannot hold ports, so the script was
  never injected. Fixed (`youtube-controls-debug-match.py`, Node test rejects ports;
  version bump so the phone re-reads the manifest). (2) BUG-026 below. The fixture
  page now reports each handler the fallback declares (`ev=handler-*`).
- **BUG-026 (`7a483a3`):** Gecko starts each tab's media controller with default
  keys incl. seeking and GeckoView reports only *changes*; the app treated
  "unreported" as no controls. So the morning's "YouTube declares only play/pause"
  finding was really this app bug, and a plain page in a fresh tab also had no
  skips (the morning's plain-page PASS reused a tab that had reported earlier).
  Unreported sessions now have the engine defaults (`0x23f`). Found with a temporary
  URL-free log probe (reverted, never committed).
- **BUG-025 (`7a483a3`, Codex fix):** Stop publishes STOPPED/no actions/no metadata.
  Verified/Closed on the phone.
- **BUG-024 (`f178bca`, Codex fix):** history from the committed top-level location
  instead of `onVisited`; no history delegate. Why Gecko skipped `onVisited` is
  still unknown. Same-document URL changes are recorded.
- **BUG-027 logged:** one full-suite run, the History panel row tap started no load.

Implementation — 2026-10-13 morning, Claude Code (owner: "go with your recommendations;
bug first, then history, then media controls"):

- **BUG-023 (`f1f4720`):** media card / lock screen app icon is now a VOID
  HORIZON horizon glyph, derived from the existing monochrome launcher layer by
  new `tools/make_notification_icon.py` (stdlib only; launcher icons untouched;
  owner-approved). Slim at 24 dp because the artwork is a flat arc.
- **History (`d6b7b9a`):** `profile/History.kt` + `ui/HistoryPanel.kt`, fed by
  GeckoView `HistoryDelegate.onVisited` (top-level, no redirect hops / errors /
  subframes / private). One entry per address, 5,000 / 4 MiB, hostile records
  dropped, damaged file kept aside, Clear (confirmed) purges everything. History
  button beside Bookmarks ("Search: DuckDuckGo" now wraps to two lines).
  `FixtureHistoryCleanup` test-run listener removes fixture visits from the
  owner's real profile after every connected run. Details `docs/HISTORY.md`.
- **Media controls (`f1a2d17`):** ⏮/⏭ = page's tracks; else 10 s skip (owner
  choice) when the page can seek; seek bar; ■ Stop on the card; empty slots
  reserved. `media/MediaControls.kt` (pure), `Show-MediaSession.ps1`. Details
  `docs/MEDIA-CONTROLS.md`. **YouTube mobile declares only play/pause**, so the
  YouTube card has ⏯ + ■ only → Blocked on owner #8.
- **BUG-024 logged (Investigating):** a YouTube watch-page visit was not recorded.

Catch-up session — 2026-10-13, Claude Code (docs only, no code or device changes):

- **Owner request:** lock-screen / media-card **previous and next buttons**,
  "just like" the owner's separate I2P browser (Void Browser), whose card shows
  ⏮ ⏯ ⏭ plus page artwork. Queued in §7 with an API survey; not started.
- **BUG-023 logged** from the owner's lock-screen screenshot: the card's app-icon
  slot shows Android's generic play triangle (`setSmallIcon(ic_media_play)`).
- Observed in that screenshot: the card shows **only pause**. On Android 13+ the
  card is built from the MediaSession's PlaybackState actions, so the notification's
  Stop action is not drawn there (swipe-dismiss still stops). Not logged as a bug;
  folded into the §7 slice.

Previous milestone — 2026-10-12, Codex:

- **Normal session restore (`54ca204`):** app-private schema v1
  `files/profile/session.json` next to bookmarks. Addresses/titles/order/selection
  survive restart. Selected page waits for Shield then reloads; background pages
  load only when selected. No Gecko session serialization, history/forms/scroll
  restoration or media resume. Private engine sessions are excluded; private UI
  and full isolation remain later work.
- **Storage:** bounded read and URL validation, coalesced worker writes, fsync
  and atomic replacement. Damaged/unsafe files kept aside, newer schema protected,
  recovery/save errors visible. No new network dependency, permissions or engine
  prefs; artwork unchanged. Sudden kill may keep the last completed snapshot.
- **Bugs tracked and fixed:** BUG-019 blank-tab download must not become a saved
  page; BUG-022 selected restore's initial about:blank must not erase its address;
  BUG-021 malformed/encoded bookmark records refused (`4cf0d9e`); BUG-020 fixture
  gestures await actual painted controls (`f1df08a`, test tooling).
- **Tools/docs:** `SessionRestoreTest`, `SessionStoreTest`, `SessionRulesTest`,
  bookmark validation regressions, `Test-SessionRestore.ps1`, server audit and
  autoplay fixture. `docs/SESSION-RESTORE.md`, README, architecture, bug tracker
  updated. Each source change has a preflighted/idempotent Python patch script.
- No new owner decision received this turn. Existing gates below remain pending.

Previous milestone — 2026-10-12, Claude Code (historical notes retained):

Owner decisions this session (2026-10-12): BUG-005 **option A** (uBO GPL-3.0
parts approved); HTTP-only sites get a deliberate **"Open insecure site"**
button **later**; icon looks good; reported **background play does not work**
(BUG-016). Later: BUG-016 **owner-confirmed** (background play; media card and
lock-screen pause/stop, real silence); icon **owner-confirmed** on the home
screen; reported **fullscreen fills only part of the screen** (BUG-017). Then:
BUG-017 **owner-confirmed** (landscape lock until fullscreen ends accepted, "same
way as Brave"); asked for **tabs and a bookmark manager**.

- **Tabs (`e67f591`):** `browser/TabManager` owned by the app (≥1 tab, cap 32);
  `ui/TabsPanel` switcher from the count button right of the address bar;
  `target=_blank`/`window.open` → new tab (session left unopened for Gecko,
  bound to Shield first), Back with no history returns to the opener; closing a
  tab releases media, Shield binding, session and its ready-listener; one
  GeckoView shows the selected session. No tab restore after app close yet.
- **Bookmarks (`eaec5ed`):** `profile/BookmarkStore` (`files/profile/bookmarks.json`,
  version 1, atomic writes, unreadable file kept aside, newer version read-only,
  only policy-allowed http(s) URLs, bounded sizes); ☆/★ and **Bookmarks** beside
  the search setting; `ui/BookmarksPanel` (open, new tab, rename, delete, filter).
- An accidental empty Bash heredoc was typed once in this session (owner rule 1);
  it hung and was stopped without effect. Not repeated.
- **Downloads (`12bd958`):** `download/DownloadController` takes Gecko's own
  response from `onExternalResponse` (no re-fetch), asks first (one offer at a
  time), saves to the public Download folder via MediaStore (`IS_PENDING` until
  complete; no permission on Android 10+), deletes partial files on cancel or
  failure, never opens files; `download/DownloadNames` sanitizes names and flags
  apps/executables; `ui/DownloadsUi` prompt + status card. Limits: long
  downloads may pause if the app is backgrounded; no downloads list yet.
- **BUG-018 (found and fixed in this slice):** a download restores the tab's last
  committed address; a fresh tab returns to the New Tab panel.

- **BUG-017 fixed (awaiting owner check):** GeckoView's `onFullScreen` was
  ignored. Now the tab tracks it, `BrowserScreen` hides address bar, Shield
  strip, search row, progress, notices and system bars (swipe to peek), Back
  leaves fullscreen first, and a wider-than-tall video (from
  `MediaSession.Delegate.onFullscreen` metadata) turns the screen landscape.
  Fixture `/fullscreen.html`; `FullscreenTest` measures the GeckoView's real
  bounds because Gecko tells the page it has the full screen even when it doesn't.
- **BUG-005 fixed (awaiting owner confirmation):** uBO scriptlet/redirect
  resources + a 39-rule YouTube subset of uBlock filters, pinned at the Ghostery
  v2.20.1 release commit (`tools/shield/update-ubo.ps1`, `lists/ubo/`,
  `youtube-subset.mjs`), compiled into engine.bin. Shield 0.4.0 registers them
  per YouTube host as **MAIN-world `document_start`** scripts via Gecko MV2
  `contentScripts.register`. That is required because YouTube's CSP (nonce +
  strict-dynamic, allowlist, Trusted Types) and inline player data defeat
  Ghostery's `blob:` path, now disabled. Off sites are excluded in normal
  browsing; private keeps a separate registration. Details: `docs/FILTER-ENGINE.md`.
- **BUG-016 fixed (awaiting owner's ears):** two causes found on the phone:
  YouTube paused itself within 3 s (GeckoView marks the session inactive →
  page `hidden`), and Android froze all app processes 60–90 s after Home (no
  foreground service). New `media/MediaPlayback.kt` (GeckoView MediaSession →
  Android MediaSession, MediaStyle notification, audio focus forwarded to
  Gecko, becoming-noisy pause) and `media/MediaPlaybackService.kt`
  (`mediaPlayback` FGS only while media is active; paused → released after
  10 min; not sticky; swipe-away stops). YouTube-only MAIN-world
  `assets/shield/youtube-background.js` keeps the page "visible" (owner
  approved "let's get BUG-016"; separate file, easy to remove). New normal
  permissions FOREGROUND_SERVICE(_MEDIA_PLAYBACK); no notification prompt
  (media-session exemption, observed with app notifications "Off").
  Fixture `/media-bg.html` + `tools/fixtures/media_report.py`.
- The owner signed in to YouTube in the app this session; BUG-005 rechecked
  signed in (3/3 no pre-roll).
- **BUG-014 fixed:** one tap on the address bar now selects the whole URL. Compose
  applied the tap's caret after focus and undid select-all; the first
  selection-only change after focus is kept as select-all (`ui/BrowserScreen.kt`).
  Found while driving the phone: a typed address was spliced mid-URL.
- **BUG-015 fixed:** failed top-level loads showed a blank white page
  (`onLoadError` not implemented → GeckoView halts silently). New
  `browser/LoadFailure.kt` maps WebRequestError to offline / unknown host /
  connection / untrusted certificate / no HTTPS version / redirect loop / other;
  the notice card shows it with Retry (re-requests the failed http(s) address
  through `load()` and the Shield gate) and Dismiss. **No certificate or
  HTTPS-only bypass.**
- **Finding — HTTPS-only "continue to HTTP":** recorded earlier as a kept owner
  decision, but GeckoView never shows Gecko's interstitial; `ERROR_HTTPS_ONLY`
  comes to the app like any other error. HTTP-only sites cannot be opened. See
  Blocked on owner #2.
- **Docs:** Bug Tracker mojibake (`â€”` etc., 30 lines) repaired; README,
  ARCHITECTURE updated.

Previous milestone (Codex, `4c7d5d2`/`2d711c1`):

- **Shield panel:** scrolling sheet with actual site mode, bounded observed
  request count, bundled list versions and separately attributed Gecko data.
- **Off/On for this site:** persistent normal-site choices, public-suffix and
  private-hosting scope, private sessions excluded. Engine config/choices load
  before READY/first navigation. Mode changes never automatically reload;
  user chooses Reload for existing content. Same-origin SPA URL changes retain
  controls and counts. No list downloads, new engine version or media player.
- **BUG-008 … BUG-012 closed:** replacement handle, PSL flags, content binding
  permission, private count refresh and SPA URL tracking. See Bug Tracker.
- **BUG-013 closed:** independent 15-second control initialization deadline;
  startup remains gated, explicit unprotected choice works instead of hanging.
  Debug-only isolated fault variant exercises the real engine and pending page.
- **Boundaries:** new `shield/ShieldController.kt`, `ui/ShieldPanel.kt` and
  `tools/shield/src/site-policy.js`; top-frame native messaging is read-only
  and validates the actual session/sender/URL. Control messages are accepted
  only from the bundled background port. No privileged page-command bridge.
- **Tools/docs:** `shield_panel_server.py` (8713), server audit helper;
  `docs/SHIELD-PANEL.md`, README, ARCHITECTURE and FILTER-ENGINE updated.

Previous milestones retained:

- **Current owner decision:** **DuckDuckGo** search (later instruction
  2026-10-12; supersedes the earlier “no search for now”). Search text is sent
  only on Go via HTTPS; suggestions remain off. Search control offers a
  persistent local DuckDuckGo/Disabled choice without page reload.
- **BUG-006 closed:** malformed, encoded, trailing-dot and Unicode
  `.onion`/`.i2p` input stays local before any search fallback. Malformed
  explicit HTTP(S) URLs produce a local error instead of search.
- **BUG-007 closed:** opening search options dismisses the address keyboard.
- **BUG-005 open:** owner reports YouTube ads still getting through. Agent
  reproduction/format evidence pending; missing scriptlet integration is a
  candidate gap, not an established cause. Do not claim YouTube is fixed.
  *(Superseded: root cause established and fixed in `c681f75`, awaiting owner confirmation.)*
- **Historical owner decisions 2026-10-12:** filter engine **A — Ghostery adblocker**
  (MPL-2.0); originally **no search provider** for now; **keep** Gecko's HTTPS-only
  "continue to HTTP" *(superseded: GeckoView never shows it; a deliberate "Open
  insecure site" button comes later)*; one-time clear of the debug app approved and done.
- **Horizon Shield** now runs the Ghostery engine serialized from bundled
  EasyList + EasyPrivacy (`tools/shield/`, deterministic, committed output;
  release and debug engines). Cosmetic filtering works (content script +
  `tabs.insertCSS`). No runtime downloads; scriptlets, `$redirect` resources,
  CSP filters and in-app list updates not yet.
- **Fresh-profile app traffic:** approved Mozilla hosts only, plus UDP/53 to
  the phone's own resolver from Gecko's native HTTPS-record lookups → GAP-GK-6
  (possible Private DNS bypass, owner decision pending).
- **BUG-004** fixed: after Go the page takes focus (also outside touch mode).
- Tools: `tools\spike\Invoke-AppCase.ps1` (fixture case through the real
  app's address bar), `Watch-UidSockets.ps1` now lists `system-dns`
  separately, `tools\shield\update-lists.ps1`.
- Docs: `docs/FILTER-ENGINE.md` (decision, implementation, acceptance
  results), `docs/THIRD-PARTY.md` (licences), README, ARCHITECTURE.

## 4. Verification

- **2026-12-26, daily 0.1.20 on both phones:** install, matching hash, cold start, `Shield active` (Strict) and no crash:
  **device PASS (agent-observed)**. Owner checks on the daily app **NOT RUN**.

- **2026-12-25, 0.1.20:** every release gate PASS; commands and numbers in `docs/PERSONAL-APK.md`. Suite 301/301 with 33/33
  audits, YouTube canary 5/5, self-traffic 0 unapproved after attribution, preflight PASS, personal-detail scan of the APK
  clean. **NOT RUN:** install and launch on a phone.

- **2026-12-25, BUG-124** (Pixel 9a, raw output in the worktree's `logs/`):
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug`, JVM 194/194; host 231/231; `npm test` 113 (112 pass,
    1 skipped: no cached lists in the worktree); that check run separately on the main checkout's lists, 34/34.
  - **device PASS (agent-observed):** sideways test failed before the fix (`bug124-red`), class 20/20 after
    (`bug124-green`). Full suite 301/301, 33/33 audits, restart 1/1, profile unchanged (`bug124-full`).
  - **owner-confirmed PASS (debug):** BUG-125 on real YouTube (autoplay in the background, Pause stays paused) and BUG-123
    (share to a real app).
  - **NOT RUN:** YouTube canary, self-traffic, release build and release audits.

- **2026-12-25, BUG-125** (Pixel 9a, raw output in the worktree's `logs/`):
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug`, JVM 194/194; host 231/231; `npm test` 113 (112 pass,
    1 skipped: no cached lists in the worktree); that skipped check run separately on the main checkout's lists, 34/34.
    GeckoView up to date; uAssets moved to `1f3057df3f20` with no YouTube rule change.
  - **device PASS (agent-observed):** the forced case failed before the fix (`bug125-red`) and passes after. Background
    class **12/12** runs, 9/9 each (`bug125-fixed-1` to `-12`); the engine misreported a natural end 4 times in 3 of them,
    all caught. Full suite **300/300**, 33/33 audits, restart 1/1, profile unchanged (`bug125-full`).
  - **NOT RUN:** real YouTube in the background by ear (owner), YouTube canary, self-traffic, release build and audits.

- **2026-12-25, BUG-122 and BUG-123** (Pixel 9a and Pixel 10 connected; raw output in the worktree's `logs/`):
  - **automated PASS:** host 231/231; canary tools 24/24; performance safety 25/25; `npm test` 113 (112 pass, 1 skipped);
    JVM 193/193; lint 0 errors (28 warnings); `Get-GeckoRelease.ps1` up to date.
  - **device PASS (agent-observed):** tools chose the right phone with both connected. BUG-123: the test failed before the
    fix (`red-share`); real YouTube **Share** opened Android's sheet with the video's link, nothing sent.
  - **Full suite:** first run **FAIL** 296/297 (`full-share`, BUG-125; audits not reached). Rerun **PASS** 297/297, 33/33
    audits, restart 1/1, profile unchanged (`full-share-2`). BUG-125 is intermittent, so the pass does not clear it.
  - **BUG-125 comparison:** the background-chain class failed 4 of 10 runs with BUG-123 and 3 of 12 without.
  - **NOT RUN:** YouTube canary, self-traffic, release build and release audits; sharing to a real app (owner).

- **2026-12-21, GeckoView 162.0.2 / 0.1.19 candidate** (branch `claude/gecko-162.0.2`; Pixel 9a, Android 17 / SDK 37;
  details `docs/PERSONAL-APK.md`, raw output `logs\gecko1622\`):
  - **automated PASS:** prefs **26/26** at `FIREFOX_162_0_2_BUILD1`; lint 0 errors (28 warnings); JVM **191/191**;
    host **224/224**; canary tools 24/24; `npm test` **113/113** on EasyList 202612220135 (111/112 before BUG-121);
    `audit_release.py`; notices current; unsigned and signed release **CLEAN**; preflight
    **PREFLIGHT_PASS_DEVICE_NOT_RUN** on `c8c967f`. APK SHA-256
    `6a83c416f305fc2502f68da2fcee71f6dcee69bf9a5fdf881e573e53aaf9c192`, certificate unchanged.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\gecko1622-full` **293/293, 33/33 audits,
    restart 1/1**, profile unchanged; YouTube canary **5/5 PASS**; fresh-profile self-traffic (canary, 60 s) **0
    unapproved** after attributing `199.232.145.91` to the approved Mozilla settings hosts via the phone's resolver.
  - **owner-confirmed PASS:** audio check in the debug app ("audio check passed, install 0.1.19 on the 9a").
  - **device PASS (agent-observed), daily install on the Pixel 9a 17:56:** `adb install -r` Success, 0.1.19/20,
    firstInstallTime kept, installed hash = candidate; cold start 215 ms, `Shield active` (Strict, 211,020 rules,
    YouTube ads on), no crash, nothing playing.
  - **NOT RUN:** owner checks on daily 0.1.19; Pixel 10 update; Mozilla Bug 2102464 re-check.

- **2026-12-15, GeckoView 162.0.1 / 0.1.18** (branch `claude/gecko-162.0.1`; Pixel 9a, Android 17 / SDK 37, USB
  powered 80 %; details `docs/PERSONAL-APK.md`):
  - **automated PASS:** `Get-GeckoRelease.ps1` exit 2 before the bump (162.0.20261214154921); MFSA 2026-142 (High:
    CVE-2026-151049); POM revision `fdd738b6…` = `FIREFOX_162_0_1_BUILD1` = git `ce6adfe3…` (hg json-rev + GitHub);
    `check_gecko_prefs.py --ref FIREFOX_162_0_1_BUILD1` **26/26**; lint 0 errors (26 warnings); JVM **191/191**;
    `npm test` **112/112**; host **223/223**; canary tools 24/24; `audit_release.py` PASS; licences 0 undeclared;
    notices current. Release unsigned and signed **CLEAN**, canary control OK. `Void-Horizon-0.1.18-arm64.apk`
    219,479,950 bytes, SHA-256 `4d96ea5f4a983ab5ea342f3ad4fb8347958e0a87297d250f7278b5f88349aa10`, certificate
    unchanged; preflight **PREFLIGHT_PASS_DEVICE_NOT_RUN** on `b96a716`. `ubo-freshness.mjs`: uAssets moved to
    `be7916f5b3af`, YouTube +0/−0 (not taken); Ghostery 2.20.3 current.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\gecko1621-full` **293/293, 33/33 audits,
    restart 1/1**, profile unchanged; YouTube canary **5/5 PASS** (`test-results/youtube-canary/2026-12-15_1625.json`,
    row in `docs/YOUTUBE-CANARY.md`); fresh-profile self-traffic (canary, 60 s) **0 unapproved** after attributing
    `199.232.145.91` to the approved Mozilla settings hosts via the phone's resolver, delta 17,107,821 B in / 169,331
    B out, canary data cleared. Daily install: `adb install -r` Success, 0.1.18/19, firstInstallTime kept, installed
    hash = candidate; launch 319 ms, Shield active (Strict, 210,375 rules, YouTube ads on), no crash, media session
    inactive, PSS 327,905 KB.
  - Owner checks on daily 0.1.18: **owner-confirmed PASS** 2026-12-16 (Pixel 9a and Pixel 10).
  - **NOT RUN:** Mozilla Bug 2102464 re-check on 162.0.1.

- **2026-12-08, GeckoView 162.0 / 0.1.17** (branch `claude/gecko-162`; Pixel 9a, Android 17 / SDK 37, USB powered
  73–76 %):
  - **automated PASS:** `Get-GeckoRelease.ps1` exit 2 before the bump (162.0.20261204170453); MFSA 2026-136 (High:
    61 high, 0 critical, none marked exploited); POM revision `9fa68de0…` = `FIREFOX-ANDROID_162_0_BUILD2` = git
    `28eab01a…`, POM dependency set identical; `check_gecko_prefs.py --ref FIREFOX-ANDROID_162_0_BUILD2` **26/26**;
    `api.txt` delta read (nothing used changed); AAR file list and manifest identical. lint 0 errors (28 warnings:
    25 baseline + date-dependent "newer version" notices); JVM **191/191**; `npm test` **112/112**; host **223/223**;
    `audit_release.py` PASS; licences 0 undeclared; notices current (exact revision, BUG-118). Release unsigned and
    signed **CLEAN**, canary control OK. `Void-Horizon-0.1.17-arm64.apk` 219,418,510 bytes, SHA-256
    `7b8dc2ba53ef105c8c6891e7b9e1b7641803380887a18a7fd4f2758546703e3b`, certificate unchanged; preflight
    **PREFLIGHT_PASS_DEVICE_NOT_RUN** on `737fd9e`. `ubo-freshness.mjs`: uAssets moved to `f55aaaec744b`, YouTube
    +0/−0 (not taken).
  - **device FAIL → fixed:** `run_phone_suite.py --output logs\gecko162-full` (on `5e1260a`): instrumentation
    finished **293 tests, 1 failure** (`LicencesTest#noticesNameEveryShippedLicenceWithItsText` → BUG-118). The runner
    was then stopped by Claude Code for low PC memory (3.1 GB free), so its audits and summary did not run. Cleanup:
    orphan Gradle daemon stopped, our debug/test packages force-stopped, our 10 `adb reverse` ports removed; no
    interrupted-run marker or recovery copies in the debug app; the four protected profile files match the run's
    `before.json` (no `--recover` needed).
  - **After the owner's "go" (12.9 GB free PC memory, Gradle daemons stopped first):**
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\gecko162-full-2` **293/293, 33/33 audits**,
    profile unchanged (BUG-118 verified); `--restart-only` (`logs\gecko162-restart`) **1/1**; YouTube canary **5/5
    PASS** (`test-results/youtube-canary/2026-12-08_1133.json`, row in `docs/YOUTUBE-CANARY.md`); fresh-profile
    self-traffic (canary, 60 s) **0 unapproved** after attributing `199.232.145.91` to the approved Mozilla settings
    hosts via the phone's resolver, delta 16,014,250 B in / 182,360 B out, canary data cleared. Daily install:
    `adb install -r` Success, 0.1.17/18, firstInstallTime kept, installed hash = candidate; launch 311 ms, Shield
    active (Strict, 206,268 rules, YouTube ads on), no crash, media session inactive, PSS 286,537 KB.
  - **NOT RUN:** owner checks on daily 0.1.17; Mozilla Bug 2102464 re-check on 162 (needs the temporary demo build).

- **2026-12-07 later, uBlock filters refresh / Shield 0.7.2** (branch `claude/ubo-refresh`; Pixel 9a, Android 17 /
  SDK 37, USB powered 93 %):
  - **automated PASS:** `update-ubo.ps1` (uAssets master `a8a93908669f…`, resources.json unchanged); `npm run
    build`: 49 YouTube rules, every engine `.bin` byte-identical to 0.7.1 (only `engine-info.json` provenance and
    the subset's source/line comments changed); `npm test` **112/112** after `ubo-a8a9390-case-origin.py`
    (`ubo-mobile-ad-js` origin `filters-2021.txt:2234` → `:2166`; before it 33/34 bundled); `ubo-freshness.mjs`
    up to date; notices regenerated (uAssets version/source only), `--check` current; lint 0 errors (26 warnings:
    +1 toolchain "newer version available", time-dependent); JVM 191/191; debug, androidTest and canary build.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\ubo-a8a9390-full` **293/293, 33/33
    audits, restart 1/1**, profile unchanged; YouTube canary **5/5 PASS** (`test-results/youtube-canary/
    2026-12-07_1120.json`, lists report `uAssets a8a93908669f`).
  - **NOT RUN:** owner check (not needed for blocking: engines byte-identical); daily rebuild (owner's call).

- **2026-12-07, BUG-115 evidence for the Mozilla report** (Pixel 9a, Android 17 / SDK 37, USB powered 74–78 %):
  - **device PASS (agent-observed):** temporary `Bug115VideoTest` via `run_phone_suite.py --class-name`:
    `#control` 1/1 and `#bug` 1/1, profile unchanged both times (`logs\bug115-video-control3`, `-bug2`). Log:
    bug step 2 `window.open` null (`ExternalSchemeBlocked(intent)`), step 4 `cookie=secret storage=secret`; control
    step 4 `cookie=empty storage=empty`. Videos finalised (29 s each, 1.7 / 1.1 MB); screenshots inspected. First
    take discarded (step 2 result below the fold, `logs\bug115-video\`). The first attempt
    (`logs\bug115-video-control`) stopped when the phone dropped off USB before Gradle ran; profile hashes
    re-checked afterwards: unchanged.
  - Cleanup: demo switch off, temporary test removed, server stopped, `adb reverse --remove tcp:8730`, files
    deleted from the phone, normal debug build installed over (`adb install -r`, installed hash = build, first
    install date kept); `git status` clean.
  - **owner-confirmed PASS 2026-12-07:** daily 0.1.16 (see the 2026-12-05 later entry).

- **2026-12-05 later, private-tab Print and release gate 0.1.16** (details: `docs/PERSONAL-APK.md`):
  - **owner-confirmed PASS:** Print → Save as PDF in the debug app ("works well!").
  - **automated PASS:** lint 0 errors; JVM 191/191; `npm test` 112/112; host 223/223; canary tools 24/24;
    `audit_release.py` PASS; licences 0 undeclared; notices current; release CLEAN, canary control OK; preflight
    PASS_DEVICE_NOT_RUN on `77e3a48`.
  - **device PASS (agent-observed):** `PrintSelectionTest` 5/5 with an older spooler job present (BUG-117 fix;
    before it 0/5 twice), `PageContextMenuTest` 10/10 + audit, `PrivateTabsTest` 7/7; full
    `run_phone_suite.py --output logs\release-0.1.16-full` **293/293, 33/33 audits, restart 1/1**, profile
    unchanged; YouTube canary **5/5 PASS**; fresh-profile self-traffic **0 unapproved** (`199.232.145.91` =
    approved Mozilla hosts via the phone's resolver, rechecked); daily install hash matches, launch 201 ms, Shield
    active (Strict, 207,680 rules), no media session, no crash.
  - **owner-confirmed PASS 2026-12-07** on daily 0.1.16 ("go all working well!"): tabs and bookmarks kept, Print
    → Save as PDF from a normal and a private tab, usual sites, background playback.

- **2026-12-05, Print for selected text:**
  - **automated PASS:** baseline before the change lint 0 errors / 182 JVM / build OK; after: lint 0 errors (25
    warnings, as before), JVM 191/191 (`SelectionPrintTest` 9/9), `assembleDebug` + `assembleDebugAndroidTest`
    OK. `Get-GeckoRelease.ps1` up to date (161.0.1). `ubo-freshness.mjs`: uAssets moved to `cb49a9e14a80`,
    YouTube +0/−0, Ghostery 2.20.3 current (no refresh done).
  - **device PASS:** `PrintSelectionTest` 5/5 (run twice, plus once for its first method), `PageContextMenuTest`
    10/10 with `verify_link_menu.py` PASS, `TabsTest` 4/4, `PrivateTabsTest` 7/7; protected profile unchanged
    every run. First `PrintSelectionTest` run was 4/5 due to a nested `runOnIdle` in the test itself (fixed
    before commit; not a product defect).
  - **device PASS (Claude-observed screenshot):** real long-press shows **Copy · Select all · Print · ⋮**; the
    print dialog opened on the phone's saved network printer (offline then, so no preview) and Back cancelled it.
  - **NOT RUN:** full phone suite, canary, release build. **Owner check open:** Save as PDF on a real page.

- **2026-12-02, GeckoView 161.0.1 and release gate 0.1.15** (details: `docs/PERSONAL-APK.md`):
  - **automated PASS:** `check_gecko_prefs.py --ref FIREFOX_161_0_1_BUILD1` 26/26; POM deps and AAR manifest
    identical to 161.0; lint 0; 182/182 JVM; host 223/223; `npm test` 112/112; canary tools 24/24;
    `audit_release.py` PASS; licences 0 undeclared; notices current; release CLEAN, canary control OK; preflight
    PASS_DEVICE_NOT_RUN on `9443ef6`. `ubo-freshness.mjs`: uAssets moved to `8292919a4fa4`, YouTube +0/−0 (not
    taken); Ghostery up to date.
  - **device PASS (agent-observed):** full `run_phone_suite.py --output logs\gecko1611-full` **288/288, 33/33
    audits**, profile unchanged; YouTube canary **5/5 PASS** on 161.0.1; fresh-profile self-traffic **0
    unapproved** (`199.232.145.91` = approved Mozilla settings hosts via the phone's resolver); daily install hash
    matches, launch 383 ms, Shield active (Strict, 206,268 rules), media inactive, no crash.
  - **owner-confirmed PASS:** BUG-114/115/116 in the debug app ("Everything checks out and working well").
  - **NOT RUN:** owner checks on daily 0.1.15.

- **2026-12-01 night, BUG-114/115/116 and Shield 0.7.1:**
  - **automated PASS:** `npm test` 112/112 (YouTube Layer 1 bundled 34/34, cached 34/34 after the origin-line
    update; before it 4 named cases failed on moved lines only, rules unchanged); `ubo-freshness.mjs` exit 0
    (uAssets master = pinned, Ghostery 2.20.3 = pinned); lint 0 errors; 182/182 JVM; host 223/223; bundle URL list
    unchanged against `main`; notices regenerated (only Ghostery/uAssets versions changed).
  - **device PASS (agent-observed):** `PrivateWindowRefusalTest` 7/7 + `verify_private_refusals.py` PASS
    (`logs\bug116-after`); the BUG-116 test failed before its fix (`logs\bug116-before`). Full
    `run_phone_suite.py --output logs\refresh-full-4` **288/288, 33/33 audits**, profile unchanged. Earlier full
    runs: `refresh-full`/`-2` failed on BUG-116 (and once `YouTubeBackgroundChainTest#stopDuringHandoffKeepsTheNextTrackSilent`
    in `ActivityScenario.close`, a test-harness teardown NPE, passed in every other run); `refresh-full-3` 288/288
    but the `request_inspector` audit failed on the private-case timing race (test fixed, class + audit PASS
    `logs\insp-class`). YouTube canary **5/5 PASS** (uAssets `00e7663ed6f1`, resources v2.20.3).
  - **NOT RUN:** owner check in the debug app; self-traffic watch (no new host: bundle URL list unchanged; no
    release build this session); release audits (no release build).

- **2026-12-01 final, BUG-113 and release gate 0.1.14** (details: `docs/PERSONAL-APK.md`, Bug Tracker):
  - **automated PASS:** `npm test` 111/111; lint 0 errors; 182/182 JVM; host 223/223 (after the test-data fix;
    before it 1 failure, plus 2 that needed a fresh release build); canary tool tests 24/24;
    `check_gecko_prefs.py` 26/26; `Get-GeckoRelease.ps1` up to date; `audit_release.py` PASS (after the
    threshold fix); licences 0 undeclared, notices current; release unsigned and signed CLEAN, canary control
    OK; preflight PASS_DEVICE_NOT_RUN on `ab90d45`. `ubo-freshness.mjs` exit 2 (uAssets `f45385df3d73`,
    Ghostery v2.20.3; not taken).
  - **device PASS (agent-observed):** `PopupRulesTest` 4/4 + `verify_popup_rules.py` PASS (`logs\popup-phone-5`);
    full `run_phone_suite.py --output logs\popup-full-2` **281/281, 32/32 audits, restart 1/1**, profile
    unchanged. The first full run (`logs\popup-full`) **FAILED**: `PrivateTabsTest` 3 failures after
    `PopupRulesTest` → BUG-115, fixed for pop-ups as above. YouTube canary **5/5 PASS** on the release source.
    Fresh-profile self-traffic **0 unapproved** after attributing `199.232.145.91` to the approved Mozilla
    settings hosts via the phone's resolver. Daily install hash matches; launch 199 ms, Shield active (Strict,
    206,268 rules), media session inactive, no crash.
  - **NOT RUN:** owner checks on daily 0.1.14 (profile kept, Appearance, pop-ups on real sites, playback);
    release acceptance on the owner's profile.

- **2026-12-01 evening, Appearance + Shield 0.6.0:**
  - **automated PASS:** lint 0 errors; 182/182 JVM (`AppearanceThemeTest` 3 new); `npm test` 104/104 (includes
    YouTube Layer 1 on the bundled and cached lists, `list-text.test.mjs` 8 new, per-list canary test).
  - **device PASS (agent-observed):** `AppearanceTest` 1/1 (startup scheme + live Light/Dark/System without
    reload). `SiteScriptletTest` 2/2 (`logs\shield4-sitescriptlet`), `FilterUpdateTest` 8/8
    (`logs\shield3-filterupdatetest`). Full `run_phone_suite.py --output logs\shield-full-2`: **277/277**,
    30/31 audits at run time; `list_selection` failed only because its expected download plans lacked
    `ublock-filters.txt`. After `shield-ublock-selection-audit.py` it **PASS**es on the same run's server log
    (5 request scenarios, 3 exact plans). `--restart-only` 1/1. Profile unchanged every run.
  - **owner-confirmed PASS (Appearance):** "Light and system default works." **Owner decision:** "I'm happy!"
    with `ublockorigin.github.io` as the uBlock filters update host. Not yet stated: Shield 0.6.0 on the
    owner's real sites.
  - **YouTube canary (Layer 2), device PASS:** the first attempt was stopped by Claude Code for low PC memory.
    The owner said "go, rerun the YouTube canary", and the rerun at 10:30 on `e388435` gave **5/5 PASS** (0 FAIL,
    0 INCONCLUSIVE). Lists: bundled EasyList/EasyPrivacy 202612011647, uBlock filters 202612011624, YouTube
    subset uAssets `36fc9f83ebcf`; Layer 1 34/34 on both the bundled and today's cached lists. Row in
    `docs/YOUTUBE-CANARY.md`; output `logs\canary-shield060.txt`.
  - **NOT RUN:** fresh-profile self-traffic watch with the new `ublockorigin.github.io` host; release audit.

- **2026-12-01 later, Paste and go:** **automated PASS** lint 0 errors (warnings unchanged), 179/179 JVM
  (`PasteAndGoTest` 4 new), patch replay no writes. **device PASS (agent-observed):** `run_phone_suite.py
  --output logs\paste-and-go-phone-2 --class-name com.voidhorizon.browser.PasteAndGoPhoneTest` 2/2 (first run
  `logs\paste-and-go-phone` failed: the ICU regex error above), profile unchanged; real clipboard never
  touched by the agent. Toolbar with an empty clipboard showed neither Paste nor Paste and go
  (`logs\paste-and-go-menu*.png`, local only). **owner-confirmed PASS:** "Paste and go works" (position in the
  menu not stated). NOT RUN: full phone suite and audits for this branch.

- **2026-12-01, BUG-110:**
  - **automated PASS:** `Get-GeckoRelease.ps1` up to date (161.0.20261118180411); lint 0 errors, no new
    warnings; 175/175 JVM (6 new: `LocalNetworkTest` 5, `LoadFailureTest` 1); patch replay no writes.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\bug110-loaderror --class-name
    com.voidhorizon.browser.LoadErrorTest` 2/2; `... --output logs\bug110-foundation --class-name
    com.voidhorizon.browser.FoundationLaunchTest` 3/3; profile unchanged both times. Real router: the Allow
    notice after ~40 s (`logs\router-after-1.png`, local only).
  - **owner-confirmed PASS:** home router login page at `http://192.168.88.1/`, "Not secure", Shield on · Strict.
  - NOT RUN: full phone suite, audits, canary, `npm test`, release build (no Shield or engine change).

- **2026-11-26 final, release gate and 0.1.13** (details: `docs/PERSONAL-APK.md`):
  - **automated PASS:** `Get-GeckoRelease.ps1` up to date; `check_gecko_prefs.py --ref FIREFOX_161_0_BUILD1`
    26/26; lint 0 errors; 169/169 JVM; `:app:assembleRelease`, `:app:assembleCanary`; `npm test` 17 + 95
    (Layer 1 34/34 + 34/34); host 222/222; canary tool tests 24/24; `audit_release.py` PASS;
    `list_runtime_licenses.py` 0 undeclared and `make_notices.py --check` current (after a throwaway POM
    init script outside the repo); release unsigned and signed CLEAN, canary control OK; preflight
    PASS_DEVICE_NOT_RUN on `9d7ba2c`.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\release-0.1.13-phone-full`
    **271/271, 31/31 audits, restart 1/1**, profile unchanged. Fresh-profile self-traffic, canary, 60 s:
    **0 unapproved**. YouTube canary **5/5** on the release source. Daily install hash matches; launch 234 ms,
    Shield active (Strict, 181,660 rules), no app media session, no crash.
  - **owner-confirmed PASS:** inline completion with Gboard in debug ("works!!").
  - **NOT RUN:** release acceptance on the owner's profile, BUG-077 UI smoke, owner checks on daily 0.1.13.

- **2026-11-26 later, BUG-109 (`d9ecac3`):** **automated PASS** lint 0 errors, 169/169 JVM. **device PASS
  (agent-observed):** `InlineAutocompletePhoneTest` 3/3 + audit 8/8, `AddressSuggestionPhoneTest` 2/2 + audit,
  profile unchanged. Owner's debug profile: `adb shell input text you` → `youtube.com` with `tube.com`
  highlighted and `m.youtube.com` rows (screenshot local only). Full suite not rerun for this matching-only
  change (last full: 271/271 on `1e47b42`). **Open:** owner's Gboard retry.

- **2026-11-26, inline completion (`1e47b42`):**
  - **automated PASS:** baseline before edits (lint, 155 JVM, `assembleDebug`); after: lint 0 errors (no
    warning in new code), **167/167 JVM** (12 new), `assembleDebug` + `assembleDebugAndroidTest`, host
    **222/222** (2 new audit tests). Patch scripts applied, second run a verified no-op.
    `Get-GeckoRelease.ps1` exit 0 (161 is latest). `ubo-freshness.mjs` exit 2 (uAssets moved, Ghostery v2.20.3,
    see §6; not taken).
  - **device PASS (agent-observed):** focused `run_phone_suite.py --class-name …InlineAutocompletePhoneTest`
    3/3 (`logs\inline-phone-3`) and `verify_inline_autocomplete.py` 8/8; full run `logs\inline-phone-full`
    **271/271, 31/31 audits, restart 1/1**, profile unchanged. Earlier focused runs that failed on the test
    timing described in §3 are in `logs\inline-phone-1`, `-2` and the probe folders; they are not PASS.
  - **NOT RUN / owner checks:** real Gboard typing (taps, swipe, suggestion strip) and TalkBack on the
    highlighted completion; release build; canary (no Shield/engine/list change).

- **2026-11-24, GeckoView 161 and 0.1.12** (details: `docs/PERSONAL-APK.md`):
  - **automated PASS:** `Get-GeckoRelease.ps1` exit 2 before the bump (161 available); `check_gecko_prefs.py
    --ref FIREFOX_161_0_BUILD1` 26/26; lint 0 errors; 155/155 JVM; `assembleDebug`, `:app:assembleRelease`,
    `:app:assembleCanary`; `npm test` 95/95 (Layer 1: 34/34 bundled + 34/34 cached); host 220/220 and canary
    host tests OK; `audit_release.py` PASS; `list_runtime_licenses.py` 0 undeclared; `make_notices.py --check`
    current; release unsigned and signed CLEAN, canary control OK; preflight PASS_DEVICE_NOT_RUN on `2f92850`.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\gecko161-phone` **268/268, 30/30
    audits, restart 1/1**, profile unchanged. Fresh-profile self-traffic on the canary package, 60 s:
    **0 unapproved**. YouTube canary **5/5** on `0dec72f` and **5/5** on `2f92850`. Daily install hash matches,
    basic launch 214 ms, Shield active, media session idle, no crash.
  - **Host:** `ubo-freshness.mjs` exit 2 (uAssets `75d15d1703e9` YouTube +7/−6; Ghostery v2.20.3 with unchanged
    resources). Not taken (owner: "Not now").
  - **NOT RUN:** release acceptance on the owner's profile, BUG-077 UI smoke, owner sensory checks on 161.

- **2026-11-19 BUG-108:** automated PASS: host 220/220, lint 0 errors. Device PASS (agent-observed): focused
  marker 3/3 and HTTP 4/4; a deliberately force-stopped HTTP run, then normal-run refusal, then `--recover`
  with the HTTP class: 4/4 with the stale visit present, RECOVERED, all four files equal to their hashes from
  before the kill. Full suite `logs/bug108-full` **268/268, 30/30 audits, restart 1/1**, profile unchanged.
  Details in `Bug Tracker.md`.

- **2026-11-19, GeckoView 160.0.1 and 0.1.11** (details: `docs/PERSONAL-APK.md`):
  - **automated PASS:** `Get-GeckoRelease.ps1` up to date; `check_gecko_prefs.py --ref FIREFOX_160_0_1_BUILD1`
    26/26; lint 0 errors; 155/155 JVM; `assembleDebug`, `:app:assembleRelease`, `:app:assembleCanary`; `npm test`
    17 + 95 (run in the main checkout's `tools/shield`, identical to HEAD, because this worktree has no
    `node_modules`); host 214/214, canary host 24/24; `audit_release.py` PASS; release unsigned and signed
    CLEAN, canary control OK; preflight PASS_DEVICE_NOT_RUN on `42a8d79`.
  - **NOT RUN:** `make_notices.py --check`. Gradle's own cache cleanup removed the cached POMs. Equivalent
    check: same 122 modules as 0.1.10 apart from GeckoView, and only GeckoView's two lines changed.
  - **device PASS (agent-observed):** `python tools\release\run_phone_suite.py --output logs\run4-phone-full`
    **265/265** (69 suites), **30/30 audits**, restart **1/1 + audit**, four protected files unchanged.
    Self-traffic, fresh canary profile, 60 s: **0 unapproved**. Canary **5/5** on `c5df328` and **5/5** on
    `42a8d79`. Daily install hash match, 213 ms cold start, Shield Strict active, no media service.
  - **NOT RUN:** owner-profile release acceptance, BUG-077 UI smoke, owner sensory checks on 160.0.1.

- **2026-11-10 final, 0.1.10:** see `docs/PERSONAL-APK.md`. Automated PASS: 155 JVM, lint 0 errors, host
  214/214 + canary 24/24, merged-release audit, notices current, release CLEAN + canary control, preflight.
  Device PASS (agent-observed): canary 5/5 on `d7a57dc`, install hash match, basic launch (232 ms cold,
  Shield Strict, no media service). Debug gate `logs/gecko160-phone-full` ran on `30d5986`, before the
  version-only bump. NOT RUN: owner-profile release acceptance, BUG-077 UI smoke, owner sensory checks.

- **2026-11-10 GeckoView 160:**
  - **automated PASS:** `check_gecko_prefs.py` 26/26 at `FIREFOX_160_0_BUILD1`; `lintDebug` 0 errors;
    `testDebugUnitTest` 155/155; `assembleDebug`; `npm test` 17 + 95 (the cached-lists case ran after
    `Update-ListCache.ps1`); `make_notices.py … --gecko-tag FIREFOX_160_0_BUILD1` (139 components, no new
    licence); `ubo-freshness.mjs` exit 2 (see §1, not taken).
  - **device PASS (agent-observed):** `python tools\release\run_phone_suite.py --output
    logs\gecko160-phone-full`: **265/265** (69 suites, 0 failures/errors/skips), **30/30 audits**,
    restart **1/1 + audit**, four protected profile files unchanged.
  - **device PASS (agent-observed), self-traffic:** fresh canary profile (no `files` dir), 60 s,
    `Watch-UidSockets.ps1 -Launch`: **0 unapproved**. Seen: `easylist.to`,
    `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net` and the phone's
    DNS. `Get-UidTraffic.ps1` delta 17,509,408 B in / 234,155 B out (159.0.1: 11,537,502 / 207,203).
    The extra inbound went to approved hosts only; which download grew was not measured. PSS one sample: 748,134 KB / 5
    processes (159.0.1: 823,708 KB), first launch and New Tab only.
  - **device PASS (agent-observed), YouTube canary:** `Invoke-YouTubeCanary.ps1` **5/5 PASS**, no
    REFUSED, lists 202611101726, row in `docs\YOUTUBE-CANARY.md`.
  - **NOT RUN:** owner-confirmed audible/background media on 160 (no media code changed; the
    `youtube_controls` and media tests passed). Release build (owner gate).

- **2026-11-10 debug rename:** automated PASS: `.\gradlew.bat lintDebug testDebugUnitTest
  assembleDebug` (lint 0 errors, 155/155 JVM). `aapt2 dump badging` on the debug APK shows
  `application: label='Void Horizon Debug'`. Device PASS (agent-observed): install-over succeeded,
  the profile was kept, and the app launched to its restored tabs. **NOT RUN:** owner check of the
  name on the home screen and in the app drawer (sensory gate), full phone suite (resource-only
  change; tests find the heading by test tag, not by its text). Worktree note: no `local.properties`, so
  Gradle needs `ANDROID_HOME` set to the SDK, plus `JAVA_HOME` set to Android Studio's `jbr`.

- **2026-11-05:** automated PASS: `python -m unittest discover -s tools\release -p "test_*.py"` 214/214.
  Device PASS (agent-observed), final code, portrait: `logs/personal-release/ui-smoke-0.1.9-portrait.json`
  (daily), `logs/bug077/debug-portrait.json` (debug, `session.json` byte-identical). Device PASS before
  the final `Drag handle` change, landscape: `logs/personal-release/ui-smoke-0.1.9.json`. Agent-read on
  the daily app: EasyList, EasyPrivacy, Fanboy's `202611051429`. Owner-confirmed PASS on daily 0.1.9:
  "Videos play fine and switch to the next video quickly" with the screen off, "Sites look good".
  NOT RUN: final code in landscape on the phone; smoke's fixture step end to end after an acceptance run;
  gate, canary and audits (no app change).

- **2026-11-04 final, 0.1.9 gate:** see `docs/PERSONAL-APK.md`. Automated PASS: 155 JVM, lint 0 errors,
  Shield 17 + 95, host 194/194, merged-release audit, 26/26 prefs, release CLEAN + canary control,
  preflight. Device PASS (agent-observed): `logs/release-0.1.9-full2` 265/265 + 30/30 audits + restart
  1/1, canary 5/5, install hash match, basic launch, `logs/personal-release/phone-0.1.9/acceptance.json`.
  Owner-confirmed PASS on debug only: BUG-105 and BUG-106 on battery. NOT RUN: BUG-077 UI smoke,
  fresh-profile self-traffic.

- **2026-11-04 night, clean build:** `lintDebug testDebugUnitTest assembleDebug
  assembleDebugAndroidTest` automated PASS (154 JVM, lint 0 errors); `npm test` in `tools\shield`
  automated PASS (95). Device PASS (agent-observed), profile unchanged each batch:
  `logs/bug106-final-YouTubeBackgroundChainTest` 6/6, MediaPlaybackTest 1/1, MediaControlsTest 2/2,
  YouTubeMediaControlsTest 2/2 + controls audit, `logs/bug106-final-long` 32/32 samples with track 2
  hidden, `logs/bug106-final-heavy` largest tick gap 1.0 s, next track 10.3 s after the end hidden.
  Owner-confirmed PASS, probe build, USB: `logs/bug106-live3`. BLOCKED on owner: battery, clean
  build. NOT RUN: full 261-test suite, Shield engine 17, canary, release build.

- **2026-11-04 so far:** baseline and candidate `lintDebug testDebugUnitTest
  assembleDebug` automated PASS (JBR 25.0.3, Gradle 9.6.1, pinned catalog unchanged);
  `assembleDebugAndroidTest` PASS. `npm test` automated PASS: 17 engine + 95 Node.
  Offline idle regression failed before source patch and passes after it (4/4).
  Phone baseline: `logs/bug105-before` 1/1; `bug105-screen-before` 1/1. Host baseline
  `bug105-host-before`, `bug105-host-long-before`, `bug105-host-timer-before`,
  `bug105-host-deactivated-before`: next track while hidden, profile unchanged.
  `bug105-idle-before`: accelerated idle, no hidden next track; profile unchanged.
  These are fixture observations, not live YouTube or owner-confirmed audible PASS.
  Candidate `bug105-idle-after`: host-driven background PASS without instrumentation,
  `idle` → `activity` → all countdown ticks → `playing2` before returning; protected
  profile unchanged. Existing regressions: `bug105-YouTubeMediaControlsTest` **2/2**,
  `bug105-MediaControlsTest` **2/2**, `bug105-MediaPlaybackTest` **1/1**; all device PASS
  (agent-observed), zero failures/errors/skips, all protected profile hashes unchanged.
  `python tools/fixtures/verify_youtube_controls.py --since-file
  logs/bug105-YouTubeMediaControlsTest/start.txt`: device PASS, both server-observed
  video runs, forward/back seeks, seek bar and paused seek. Final local lint/153 JVM/
  debug build PASS; patch scripts verify already-applied state; Python syntax PASS.
  Updated candidate screen-off, live YouTube, audible owner checks, full 261-test
  suite and release/R8/canary gates **NOT RUN**. Earlier screen-off PASS was baseline
  only, not evidence for the candidate; no automatic locking after owner feedback.
  Focused candidate: `python tools/release/run_phone_suite.py --output
  logs/bug105-focused --class-name com.voidhorizon.browser.YouTubeBackgroundChainTest`
  device PASS (agent-observed), **3/3**, no failures/errors/skips, profile unchanged.
  All connected invocations retain `leaveApksInstalledAfterRun=true`.
  Host JDK needed session-only `JAVA_TOOL_OPTIONS=-Djdk.net.unixdomain.tmpdir="C:\Void Horizon Android\logs\java-tmp"`
  to avoid an invalid-argument Unix-domain pipe failure; no project toolchain change.
  Gecko checker: pinned=latest. uAssets moved, YouTube subset +0/-0; newer Ghostery
  resources unchanged. No rule/dependency refresh performed.

- **2026-11-03 close, BUG-104 at `913c484`:**
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug :app:assembleCanary`, JVM **153**; host
    **194/194**; canary host **24/24**. `npm test` not rerun: no Shield input changed.
  - **device PASS (agent-observed):** `Test-ListFallbackAfterUpdate.ps1`, canary package, evidence in
    `logs\bug104\`. RuleChange without fix reproduces the defect; with fix `outcome=updated` on first
    launch, no repeat. UsePrevious FAIL on the first patch, PASS with the guard. Old-rules canary was
    built from `346d052` in a temporary worktree, since removed; test APKs deleted.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\bug104-phone-full`: **258/258,
    30/30 audits, restart 1/1 + audit**, profile unchanged.
  - **owner-confirmed PASS:** YouTube on 0.1.8 as quoted in §1. Signed-in state and host not stated.
  - **NOT RUN:** the fix on a signed release build; live YouTube canary at `913c484` (the change only
    affects when lists update). Both belong to the next rebuild.

- **2026-11-03 final, rules and 0.1.8:**
  - **device PASS (agent-observed):** `Invoke-YouTubeCanary.ps1 -SkipBuild` **5/5 PASS** at `8ea5a9e`
    (159.0.1, old rules; replaces the interrupted run below) and **5/5 PASS** at `325f1f0` (new rules,
    `2026-11-03_0955.json`); Layer 1 34/34 bundled and cached both times.
  - **device PASS (agent-observed):** `run_phone_suite.py --output logs\ubo36fc-phone-full` on the
    refreshed rules, **258/258, 30/30 audits, restart 1/1 + audit**, profile unchanged.
  - **automated PASS:** `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary`, 146 JVM;
    `npm test` 91/91; host 194/194; `audit_release.py` merged-release PASS; `check_release_clean.py`
    CLEAN plus positive control; `preflight-0.1.8.json` PREFLIGHT_PASS_DEVICE_NOT_RUN against `325f1f0`.
  - **device PASS (agent-observed), install and launch:** see `docs/PERSONAL-APK.md`. Installed hash =
    candidate. Shield active on saved Strict, 0 started players, no media service.
  - **FAIL then corrected by hand, BUG-104:** first launch left EasyList/EasyPrivacy `202610121919`
    active; panel **Check for updates** → `outcome=updated`, all lists `202611031750`.
  - **NOT RUN:** full suite on the exact release build; 0.1.8 self-traffic; owner-profile fixture
    acceptance; BUG-077 UI smoke; canary host tests after the refresh (24/24 before it, no canary code
    changed). **Owner-confirmed:** not yet on 0.1.8.

- **2026-11-03, GeckoView 159.0.1 at `eed5abe`:**
  - **automated PASS:** baseline then final `lintDebug testDebugUnitTest assembleDebug`;
    `check_gecko_prefs.py --ref FIREFOX_159_0_1_BUILD1` **26/26**; `npm test --prefix tools/shield`
    **91/91** (with YouTube Layer 1); host `discover -s tools\release` **194/194**;
    `make_notices.py … --check` current (only the two GeckoView lines changed, no new licence or
    module); both patch scripts re-run as no-ops; `Get-GeckoRelease.ps1` pinned = latest;
    canary host tests `discover -s tools\canary` **24/24**.
  - **device PASS (agent-observed):** `python tools\release\run_phone_suite.py --output
    logs\gecko1590-phone-full`: **258/258** (68 suites, 0 failures/errors/skips), **30/30
    audits**, restart **1/1 + audit**, four protected profile files unchanged.
  - **device PASS (agent-observed), self-traffic:** fresh canary profile, New Tab, 60 s,
    `Watch-UidSockets.ps1 -Launch`: **0 unapproved**; `easylist.to`,
    `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net` plus the
    phone's DNS. `Get-UidTraffic.ps1` delta 11,537,502 B in / 207,203 B out (159.0 on 2026-10-27:
    14,365,330 / 136,720). PSS one sample, fresh canary profile: 823,708 KB / 5 processes, first
    launch and New Tab only; not comparable with the earlier release figures.
  - **NOT RUN (interrupted):** YouTube canary. `Invoke-YouTubeCanary.ps1` was stopped by Claude
    Code's host-memory guard (PC 3.2 GB free of 23.7 GB afterwards; not a test result) after four
    of five videos. No verdicts or JSON, no row in `docs\YOUTUBE-CANARY.md`. Two screenshots from
    `test-results\youtube-canary\2026-11-03_0914` were viewed and show video with no ad or refusal
    on screen; single frames only, not a PASS. The other two were not viewed.
  - **NOT RUN:** release build, `check_release_clean.py` and release acceptance (owner gate);
    release APK size against 0.1.7; separate debug-profile self-traffic. Audio is King owner checks
    not repeated: no media code changed and no Gecko media commit in the delta.

- **Personal 0.1.7 automated PASS:** `lintDebug testDebugUnitTest :app:assembleRelease
  :app:assembleCanary`; 146 JVM; Shield 17 + 91. Release probe scan CLEAN and canary
  positive control complete. Signed candidate preflight PASS: same installed certificate,
  0.1.7/8, 25 assets, source `00fce2c`, archived exact-build R8 records. Installed APK
  SHA-256 equals signed candidate. These do not establish broad release runtime acceptance.
- **Canary device PASS (agent-observed):** `2026-11-01_0704.json`, 5/5, no refusal/ad
  detected in these plays; fresh cached and bundled coverage 34/34. Owner apps unchanged;
  canary profile cleared. `00fce2c+dirty` is a docs-only marker (PERSONAL-APK draft during
  the run); app/build/assets were committed, both APKs built in the same Gradle run.
- **Basic daily update/launch device PASS:** targeted install-over Success, original
  firstInstallTime retained; MainActivity resumed (305 ms `am start -W`), Strict Shield
  active with 183,643 rules, list update completed, media NONE(0), no playback service.
  No page input sent. Full release acceptance/UI smoke/sensory checks NOT RUN.

- **Final automated PASS:** `.\gradlew.bat --no-daemon lintDebug testDebugUnitTest
  assembleDebug processReleaseManifest mergeReleaseResources mergeReleaseAssets`;
  146 JVM, lint/build and merged-release input audit PASS. Final test-only lint PASS.
  `python -m unittest discover -s tools/release -p "test_*.py"`: 190/190;
  `npm.cmd test` in tools/shield: 17 + 91; pinned-pref check 26/26.
- **Final device PASS (agent-observed):** `python tools/release/run_phone_suite.py
  --output logs/slice12-final`: 258/258, all 30 audits, restart 1/1 + audit, no skips.
  Focused guard 3/3; display 4/4 + audit; accessibility 8/8 + audit. Normal screenshots
  inspected. Exact document counts prove settings did not reload the pages; rendered
  text, unchanged nontext pixels, real pinch/reset and continuing media ticks observed.
  Profile byte hashes unchanged; preference restoration checks passed. Initial failed
  runs remain separate; first full 256/258 was not upgraded or used as accepted evidence.
  No signed/R8 runtime claim, new rule/engine build or live YouTube canary in this scope.

- **2026-11-01 Slice 12:** baseline `lintDebug testDebugUnitTest assembleDebug` PASS.
  Startup Gecko pinned = latest 159; advisory index current. uAssets moved +0/-0 in
  the YouTube subset, Ghostery resources unchanged; no update performed. Toolchain
  primary compatibility docs rechecked. Host 190/190 PASS with project-local TEMP;
  an initial restricted attempt had environment/process errors, not accepted as PASS.
  Final focused display 4/4 + server audit PASS; guard 3/3 PASS. All protected profile
  files unchanged. Final local lint/JVM/debug and merged-release input audit PASS;
  26/26 prefs source-verified. Full phone gate pending.

- **2026-10-31 Codex focused:** BUG-094 2/2 + audit; native PDF probe 1/1; final PDF
  actions 6/6 + audit (`codex-slice11-attachment-policy`). All profile guards unchanged.
  Final local gate PASS: lint, 143 JVM, debug build, merged-release inputs; host 184,
  Shield 17 + 91, prefs 25/25. No signed release/R8 claim.
- **Final device PASS (agent-observed):**
  `python tools/release/run_phone_suite.py --output logs/codex-slice11-full`:
  **251/251 tests, 29/29 audits, restart 1/1 + audit**, no failures/errors/skips.
  Both YouTube-controls report acknowledgement and PDF server audit PASS. Protected
  session/bookmarks/downloads/history SHA-256 values identical before/after. Owned
  mappings/processes cleaned. No new canary needed: no Shield rule/engine change.
  Local command: `.\gradlew.bat --no-daemon lintDebug testDebugUnitTest assembleDebug
  processReleaseManifest mergeReleaseResources mergeReleaseAssets`; then
  `python tools/release/audit_release.py` PASS. Host:
  `python -m unittest discover -s tools/release -p "test_*.py"` 184/184 PASS.

- **2026-10-31 late evening — Claude Code, Slice 10b** (Pixel 9a / Android 17 / SDK 37, 80%,
  USB powered):
  - Automated PASS: `lintDebug testDebugUnitTest assembleDebug assembleDebugAndroidTest`
    (`logs/slice10b-gradle.txt`; lint 0 errors / 19 warnings, the new one UseKtx in the same
    style as `SearchSettings`; unit **138/138**, new `SaveAsGateTest` 7). Patch rerun "Already
    applied".
  - Device PASS: focused `SaveAsDownloadsTest` **6/6** + `verify_save_as.py` 5/5
    (`logs/phone-10b-focused2`; the first focused run failed on a test matcher, which read the
    merged status node, fixed in the test); 25 s limit rerun `logs/phone-10b-limit` PASS; full
    `logs/phone-10b-full` **244/244, 28/28 audits**, restart **1/1 + audit**, profile unchanged.
  - After the review fix and the 16 MiB fixture, final full `logs/slice10b-full2`: **244/244
    tests**, `save_as` audit 5/5 (picked places 16777216 bytes complete; Cancel and last
    private tab aborted at 1.2 MB; time limit aborted at 7.7 MB), **27/28 audits**: the
    `youtube_controls` audit FAILED once, "a fixture run never played" (BUG-094, test tooling;
    no media code changed). Focused rerun `logs/slice10b-ytc-rerun` **2/2 +
    `verify_youtube_controls.py` PASS**. Restart phase (skipped by the refused full run) rerun
    `logs/slice10b-restart2` **1/1 + audit PASS**. Profile unchanged in all three;
    `download-settings` back to the owner's value (unset), no recovery copy left.
  - NOT RUN (owner check, §6): a real Android picker round trip.
  - Agent did not drive the system picker (another app; human gate).

- **2026-10-31 late evening — Claude Code, uAssets as the uBO source** (Pixel 9a / Android 17 /
  SDK 37, GeckoView 159):
  - Automated PASS: Shield `npm test` **17 legacy + 90** (new `ubo-scriptlets.test.mjs` 8,
    incl. every injected YouTube scriptlet compiles; Layer 1 34/34 bundled and cached);
    `lintDebug testDebugUnitTest assembleDebug` (lint 0 errors / 18 warnings, unit 131/131);
    `test_source_bundle.py` 17/17; canary host 24/24; `make_notices.py … --check` current
    (139 components); both patches rerun as "Already applied".
  - Device PASS: full `logs/phone-suite-uassets-20261031` **238/238, 27/27 audits**, profile
    unchanged. Its restart phase rebuilt the tree and failed to compile an uncommitted 10b
    draft file (not part of this change; fixed and parked), so the restart phase was rerun:
    `logs/phone-suite-uassets-restart-20261031` **1/1 + audit PASS**, profile unchanged.
  - Canary: automated **5/5 PASS** at 15:21 (`test-results/youtube-canary/2026-10-31_1514`),
    lists `uAssets 54f9fa9ce2a5 · resources v2.20.1`; `refusal: []` in 312/312 samples.
  - `node ubo-freshness.mjs`: uAssets master = pinned; exit 2 only for Ghostery 2.20.3
    (resources unchanged).
  - Owner-confirmed PASS (earlier build `e768bbe`): Remove YouTube video ads on/off, signed in.
  - NOT RUN: owner signed-in play on the uAssets rules (optional, §6); release build.

- **2026-10-31 evening — Claude Code, YouTube Y1–Y3 `e768bbe`** (Pixel 9a / Android 17 / SDK 37,
  GeckoView 159, JBR 25.0.3):
  - Baseline at `857c4fe`: `lintDebug testDebugUnitTest assembleDebug` PASS
    (`logs/yt-baseline-gradle.txt`); Shield `npm test` 17 legacy + 74; canary host 16/16.
  - Automated PASS after the change:
    - `lintDebug testDebugUnitTest assembleDebug assembleDebugAndroidTest assembleCanary`;
    - lint 0 errors / 18 warnings. The one new warning is UseKtx on `saveYouTubeAds`, written
      in the same `edit().apply()` style as its neighbours;
    - Shield `npm test` **17 legacy + 83** (new `youtube-ads.test.mjs` 5,
      `ubo-freshness.test.mjs` 4); rebuilt engines byte-identical;
    - canary host **24/24** (new `test_canary_refusal.py` 8); release host **171/171**;
    - each patch was applied, then rerun as "Already applied".
  - Device PASS (agent-observed):
    - focused `YouTubeVideoAdsTest` **3/3** with `verify_youtube_video_ads.py` PASS (5 scriptlet
      runs; switch during playback without a reload);
    - `YouTubeAdsSettingTest` **4/4**; `FilterChoiceGuardTest` **4/4**; `ScriptletTest`
      **2/2** + `verify_scriptlets.py` PASS;
    - full `logs/phone-yt-full`: **238/238, 27/27 audits** (new `youtube_video_ads`);
    - `logs/phone-yt-restart`: **1/1 + audit**;
    - protected profile unchanged in every batch. The owner's Strict level and lists were
      restored, there is no `youtubeAds` key (= on), and no recovery copy remains.
  - Canary: automated **5/5 PASS** at 13:30 and 13:38 (`test-results/youtube-canary/
    2026-10-31_1323`, `_1331`), with Layer 1 34/34 bundled and cached. The 13:30 run predates
    the relay fix, so it could not see a refusal. 13:38: `refusal: []` in 310/310 samples and
    `Shield active … youtubeAds=true` logged. `check_release_clean.py --expect-present` on the
    canary APK: CONTROL OK.
  - `node ubo-freshness.mjs`: exit 2 (2.20.3 newer, +0/−0 YouTube rules, resources unchanged).
  - NOT RUN: release build / `check_release_clean.py` on a release APK (no release this
    session; canary code stays in `src/canary`); owner signed-in on/off check (§6).

- **2026-10-31 afternoon — Claude Code, Slice 10a `0295a84`** (Pixel 9a / Android 17 / SDK 37,
  GeckoView 159, JBR 25.0.3, Gradle 9.6.1):
  - Baseline at `4d391dc`: `lintDebug testDebugUnitTest assembleDebug` automated PASS
    (`logs/claude-baseline-1031.txt`).
  - Automated PASS:
    - lint **0 errors / 17 warnings** (unchanged; none in the new code);
    - JVM **131/131** (new `ImageRulesTest` 5, `FetchCheckTest` 2; `LinkMenuTest` 7);
    - host **171/171** (`test_image_actions_audit.py` 2);
    - Shield `npm test` **17 legacy + 74** (new `fetch-check.test.mjs` 8, against the shipped
      release and debug engines);
    - each patch was applied and then rerun as "Already applied";
    - `npm run build` changed only `background.js` (the engines are byte-identical).
  - First focused run `logs/claude-slice10a-focused`: **3/4**. The failing case was the new
    test's own helper, which asserted that a refused plain-HTTP address starts a fetch. The
    product correctly refused it before any request. The helper was corrected before the
    commit, so this is not a product bug and has no tracker entry.
  - Focused `logs/claude-slice10a-focused2`: **device PASS (agent-observed) 4/4**, plus
    `verify_image_actions.py` **19/19 PASS**. Each app fetch arrived once with no cookie and
    no Referer, while the page's own image load carried the cookie. Blocked `/beacon.js`
    (direct, and as a redirect's second hop) never arrived. The redirect loop stopped at 6
    arrivals, and the refused plain-HTTP and busy fetches never arrived. Profile unchanged.
  - Full `logs/claude-slice10a-full`: **device PASS (agent-observed) 231/231, 26/26 audits,
    restart 1/1 + audit**; protected profile unchanged; no reverse mappings left.
  - NOT RUN (owner): a real paste of a copied image into another app (Messages, Notes …); real
    sites; the private copy's hidden clipboard preview. Release build/canary not run (debug
    scope).

- **2026-10-31 — Codex BUG-092/093:**
  - Toolchain: JBR 25.0.3, Gradle 9.6.1, AGP 9.4.1, Kotlin/compiler 2.4.21,
    Compose BOM 2026.09.00; Pixel 9a / Android 17 / SDK 37, GeckoView
    159.0.20261022150525. `Get-GeckoRelease.ps1`: pinned = latest. Mozilla advisory
    index, AGP compatibility and Compose compiler primary docs rechecked; no bump.
  - Automated PASS: `.\gradlew.bat --no-daemon lintDebug testDebugUnitTest assembleDebug`
    (baseline and final; final `logs/codex-bug093-final-gradle.txt`), **124 app JVM tests**,
    lint **0 errors / 17 warnings / 2 hints**. Java uses Android Studio JBR and the
    established project `logs/java-tmp` TEMP/TMP and `java.io.tmpdir` workaround.
  - Automated PASS: `python -m unittest discover -s tools/release -p "test_*.py"`
    **169/169** (`codex-bug092-host.txt`); `npm.cmd test` in `tools/shield`:
    **17 legacy + 66 tests**, cached YouTube cases **34/34** (`codex-bug092-shield.txt`).
  - Phone runner for every batch:
    `python tools/release/run_phone_suite.py --output logs/<new> --class-name <class>`.
    `codex-bug092-before`: unchanged accessibility **7/7** with actual system Bold on.
    `codex-bug092-geometry`: expanded accessibility **8/8**, plus
    `verify_accessibility.py --since-file logs/codex-bug092-geometry/start.txt` PASS.
    `codex-bug092-cleanup`: failure-isolation **1/1** (inner expected failure contained).
    `codex-bug093-evidence`: unchanged strict HTTP scenario + diagnostics **1/1**.
    `codex-bug093-fixed`: full HTTP class **4/4**, plus `verify_http_exceptions.py`
    server audit PASS. All protected profile hashes unchanged. Narrow screenshot inspected.
  - First full `--output logs/codex-bug092-full`: **226/227**, FAIL solely at BUG-093's
    old redirect URL assertion. XML correctly refused; audits/restart NOT RUN. Owner
    profile unchanged. This failed run is retained separately from the final gate.
  - Final `--output logs/codex-bug092-final`: **device PASS (agent-observed), 227/227**,
    0 failures/errors/skips, **25/25 audits**, separate restart **1/1 + audit PASS**;
    system Bold still on. Four protected files match both this batch and the session's
    first baseline. Runner helpers/mappings removed; no `vh-owner-*` copies left in
    `cache` or `no_backup`. Summary and separate restart XML retained under that log folder.
    Release build/signing/install, release acceptance, live YouTube canary and sensory
    acceptance NOT RUN for this test-only scope.

- **2026-10-30 night, Slice 8 `1b1805c` + BUG-091 `8fe9a0a`** (Pixel 9a / Android 17 / SDK
  37, GeckoView 159):
  - Automated PASS:
    - lint 0 errors / 17 warnings (unchanged);
    - JVM **124/124** (incl. `InspectorBufferTest`);
    - host **169/169** + canary 16/16;
    - Shield `npm test` **66/66** (incl. `inspector.test.mjs`);
    - patch scripts re-run "already applied".
  - Focused `RequestInspectorTest` (`phone-slice8-focused2`, after the LazyColumn change):
    device PASS **2/2**, `verify_request_inspector.py` **31/31**, profile unchanged.
  - Full `phone-slice8-full`: **FAIL 187/225**, refused before the audits. Cause: phone Bold
    text + font 1.3 (BUG-092). The committed `8fe9a0a` built separately failed
    `AccessibilityLayoutTest` identically. Profile unchanged.
  - Full `phone-slice8-full2`, after owner gate A (Bold off, font 0.85): device PASS
    **225/225, 25/25 audits**, profile unchanged. Restart `phone-slice8-restart`: **1/1 +
    audit**.
  - BUG-091 focused results: see the Bug Tracker.
  - NOT RUN / owner (optional): the inspector on real sites; TalkBack reading rows.

- **2026-10-30 Slice 9, `645bc51`** (Pixel 9a / Android 17 / SDK 37, GeckoView 159 = latest,
  pref checker against `FIREFOX_159_0_BUILD1` ok):
  - `lintDebug testDebugUnitTest assembleDebug :app:assembleDebugAndroidTest`
    (`logs/slice9-gradle.txt`): PASS.
    - JVM **121/121**, including `CookiePolicyTest`.
    - Lint 0 errors, 17 warnings. The new one is `UseKtx` in `CookiePolicy`, the same style
      as `SearchSettings`.
  - Host `test_*.py`: automated PASS, **165**, including `test_third_party_cookies_audit.py`.
  - Focused `ThirdPartyCookiesTest`:
    - `phone-slice9-focused`: 1/2. The state-line finder needed the unmerged tree, a test-only
      issue that was fixed. The cookie test in that run: server audit 16/16 PASS.
    - `phone-slice9-focused3`: device PASS **2/2 + audit 16/16**, profile unchanged.
    - Evidence:
      - isolation: the embedded cookie returns under the same top site, but never to
        127.0.0.1 opened directly;
      - block: no third-party cookie is stored or sent, first-party still works and is
        not sent when embedded;
      - private tabs follow the switch.
  - Full `run_phone_suite.py` (`logs/phone-slice9-full`): device PASS **218/218**, **24/24
    audits**, profile unchanged. Restart (`phone-slice9-restart`) **1/1**, profile unchanged.
  - NOT RUN / owner: a look at the switch in the Shield panel, and real-site breakage with
    blocking on. TalkBack on the switch not run.

- **2026-10-30 Slice 6b / Claude review**, `7e39958`, helper correction `8520d31`:
  - Pixel 9a / Android 17 / SDK 37 / GeckoView 159.0.20261022150525, USB,
    awake/unlocked; battery 79%, charging at session start. Gecko checker: pinned = latest.
  - `logs/slice6b-final2-gradle.txt`: `lintDebug testDebugUnitTest assembleDebug
    :app:assembleDebugAndroidTest :app:processReleaseMainManifest
    :app:mergeReleaseResources :app:mergeReleaseAssets` PASS, JVM **119/119**;
    lint 0 errors, 16 warnings, 2 hints. Host **162/162**; both legacy wrapper
    PowerShell AST checks PASS. `tools/shield` npm: 17 legacy + 63 Node checks,
    cached YouTube **34/34** PASS. Merged-release audit PASS, all six recipes.
  - `phone-review6a-before`: folder UI reproduced FAIL, two guard cases PASS.
    `phone-review6a-after`: **3/3 PASS**. `phone-slice6b-focused`: **5/5 + import
    server audit PASS**, includes failed/stale/future-schema writes and invalid
    migration recovery refusal. Protected profile unchanged in each run.
  - Intermediate `phone-slice6b-full`: **213/215**, two targeted-input refusals;
    attribution unknown. Final owner-ready idle run `phone-slice6b-final`:
    **215/215**, **23/23 server audits**, restart **1/1 + audit**, profile unchanged.
    Counts describe the main batch, not the later auxiliary lifecycle test.
  - `phone-bookmark-guard-lifecycle`: synthetic refusal starts zero tests as
    intended; bookmark-only cleanup **1/1 PASS**. Five protected files/absence
    unchanged; original recovery removed. No owner recovery copy was corrupted.
  - Debug APK 224,040,867 bytes, SHA-256
    `daeee2652901135c324057b3dda89de9047de06d757c99d835dcf48a593bda0f`.
    Local import-preview screenshot inspected. Own captures pulled/removed from
    phone; own temporary caches removed; no guard files, project reverse mappings
    or fixture listeners remain. Other historical diagnostics retained.
  - **NOT RUN / owner:** actual system document-picker round trip, TalkBack and
    audible media acceptance. In-process document stream/UI and advancing fixture
    playback are device-observed evidence. Legacy process-death wrapper scenarios
    NOT RUN. No release APK/signing/install; daily 0.1.6 unchanged.

- **2026-10-30 Slice 6a, `7bab509`** (Pixel 9a / Android 17, debug):
  - `lintDebug`: 0 errors (an earlier draft used `context.getString` in the panel; lint
    rejected it, and status strings are now resolved in composition). `testDebugUnitTest`:
    **110** JVM tests, 0 failures, including `BookmarkExportTest` (5).
  - Host `test_*.py`: automated PASS (157).
  - Focused `BookmarkFoldersTest` (`logs/phone-slice6a-focused`): device PASS **4/4**,
    profile unchanged, no backup file left in the owner's debug profile.
  - Layout: a temporary screenshot test (deleted, never committed) showed the chips, the
    folder line under a bookmark and Rename/Delete folder. One shot showed the owner's own
    debug bookmarks in the All view; it was deleted locally. The edit-dialog shot fired too
    early; the focused test drives that dialog.
  - Full `run_phone_suite.py` (`logs/phone-slice6a-full`): device PASS **207/207**, **22/22
    audits**, profile unchanged (`bookmarks.json` byte-identical). Restart **1/1**.
  - NOT RUN (owner): Export… through the real file picker to Downloads and importing the file
    elsewhere; TalkBack on the chips and dialogs.
- **2026-10-30 personal release 0.1.6, `e4fb8c8`:** Gecko latest; `npm test` 63/63;
  `assembleRelease assembleCanary`; `check_release_clean` CLEAN + control OK; signed (cert
  `d520df8c…`); preflight PREFLIGHT_PASS_DEVICE_NOT_RUN (25 assets); YouTube canary
  `-SkipBuild` **5/5 PASS** (`2026-10-30_1159.json`); `adb install -r` Success,
  firstInstallTime unchanged; first launch `Shield active` Strict 183,633 rules, media session
  inactive (device PASS). Release acceptance on the owner's profile: NOT RUN (needs a yes).

- **2026-10-30 Slice 5, `5b7467f`** (Pixel 9a / Android 17, debug):
  - Baseline before changes: `lintDebug testDebugUnitTest assembleDebug` automated PASS.
  - `testDebugUnitTest`: automated PASS, **105** JVM tests, 0 failures, including the new
    `AddressSuggestionsTest` (12). `lintDebug`: 0 errors, 14 warnings (+1 `UseKtx` in
    `SearchSettings`, same style as the existing line), 2 hints.
  - `python -m unittest discover -s tools\release -p "test_*.py"`: automated PASS **157/157**
    (new audit host tests reject typed-only arrivals, a missing tap load, extra loads and
    stray runs).
  - Focused `run_phone_suite.py --class-name …AddressSuggestionPhoneTest`
    (`logs/phone-slice5-focused`): device PASS **2/2**; `verify_address_suggestions.py`
    **8/8 PASS** (seed 2 documents, away 1, seed2 1; `sg-typed`, `sg-private`, `sg-off`,
    `sg-seed2x` 0 requests); profile unchanged.
  - Layout: a temporary screenshot test (deleted, never committed; shots in
    `logs/suggestion-shots`, fixture pages only) showed rows directly under the bar above the
    Shield strip and the site-first rows. Long addresses were cut off at the distinguishing
    end, so the address line now wraps to two lines. The full run below includes that change.
  - Full `run_phone_suite.py --output logs\phone-slice5-full`: device PASS **203/203**,
    **22/22 audits** (new `address_suggestions`), profile unchanged. `--restart-only`
    (`logs/phone-slice5-restart`): **1/1** PASS, profile unchanged.
  - NOT RUN (owner checks): typing with Gboard on real sites (the tests type through Compose,
    not the keyboard); TalkBack reading the rows; a real Bing search.

- **2026-10-30 Slice 7c, `b5cabe5`:** automated PASS:
  - `npm run build` / `npm test` in `tools/shield`: deterministic generated assets;
    **17 legacy + 63 node tests**, including all six recipes in main/debug, disabled
    sources, integrity/rollback rejection and cached YouTube checks. Default
    Balanced/Strict binaries unchanged. Four extra main binaries total 15,798,796 B.
  - `python -m unittest discover -s tools/release -p "test_*.py"`: **155/155**.
  - `gradlew.bat --no-daemon lintDebug testDebugUnitTest assembleDebug
    :app:processReleaseMainManifest :app:mergeReleaseResources :app:mergeReleaseAssets`:
    PASS, app JVM **92/92**, lint 0 errors / 13 warnings / 2 hints. JBR 25.0.3,
    Gradle 9.6.1, existing pinned catalog. Logs `slice7c-final-gradle.txt`.
  - `python tools/release/audit_release.py`: all six hashes/overlays, HTTPS-only
    reviewed sources, release manifest/backup rules PASS. `make_notices.py
    logs/release-deps.txt --gecko-tag FIREFOX_159_0_BUILD1 --check`: current.
    Gecko release checker still pinned = latest. No release APK/signing/R8 run.
  - All new patch scripts verified idempotent; `git diff --check` PASS.
  - Focused Pixel: `run_phone_suite.py --output logs/phone-slice7c-focused
    --class-name com.voidhorizon.browser.ListSelectionTest`: **4/4**; separate
    `verify_list_selection.py --since-file …/start.txt` PASS. Guard follow-up
    `logs/phone-slice7c-guard`, `FilterChoiceGuardTest`: **4/4**, including recovery
    and corrupt-copy refusal using synthetic preferences. Four protected files
    unchanged across completed runs. Full-run panel PNG pulled/inspected; its phone
    copy removed, local evidence retained in ignored logs.
  - First full `logs/phone-slice7c-full`: **FAIL 1/197** (196 passed): inherited
    Strict conflicted with EngineStartupTest's Balanced expectation (BUG-085).
    Separate filter-update audit FAIL 18 for the same inherited mode. Profile
    hashes unchanged, helpers/mappings cleaned. Corrected full2: **201/201 across
    51 suites**, 20/21 audits, protected profile/choice restoration PASS; selection
    media audit failed for insufficient observation (BUG-086), not an extra pause.
    `logs/phone-slice7c-full3` reruns the unchanged audit after a test-only 6-second
    observation fix: **device PASS 201/201 across 51 suites, 21/21 audits, separate
    HTTP restart 1/1 + audit, protected profile unchanged**. Final `summary.json`
    status PASS. Source `b5cabe5`, test correction `22220bb`. New panel capture
    retained locally; phone copy and three synthetic cache screenshots removed.
    No owner session/download/filter-choice recovery copy remains; no project
    reverse mapping or fixture-port listener remains (host listener query verified
    outside the restricted shell after its read-only API was denied).

- **2026-10-29 late night (Slice 7b + BUG-082/083, `5228da3`; release 0.1.5):**
  - automated PASS: `npm run build` (Balanced engine.bin unchanged; Strict 114,395 network
    + 69,238 cosmetic, 7,644,693 B), `npm test` **44/44** (Strict parity main/debug, Strict
    marker), lint/JVM/debug/androidTest builds, notices regenerated (+1 component, 138).
  - device PASS: focused `StrictModeTest` 4/4 + `verify_filter_updates.py` PASS (Strict
    marker blocked only in Strict; Fanboy fetched only by the Strict update); restart
    prepare/verify via gradle with `vhStrictRestartStage`: new process's first READY used the
    Strict ruleset; saved level restored to false.
  - Test-development failures before the final run (not product bugs): fixture path regex
    refused `fanboy-annoyance.txt` (fixed in `slice7b-strict-lists.py`); AGP counted an
    `assumeTrue` skip as a failure (test now returns early).
  - Full runs 1–4 failed 1 test each in `StrictModeTest` (191/192, 191/192, 192/193,
    191/193 incl. the new BUG-083 regression) → diagnosed as BUG-082 and BUG-083 (Bug Tracker).
    Final `logs\phone-7b-full5`: **193/193, 20/20 audits, restart 1/1, profile unchanged**.
  - Release 0.1.5: CLEAN + control, preflight PASS (21 assets), canary 5/5 PASS, install
    over 0.1.4, first launch Shield active — details `docs/PERSONAL-APK.md`. Strict on the
    release build: NOT RUN (owner choice; no input sent).

- **2026-10-29 night (Slice 7a, `c67d669`):** baseline before edits: host
  `unittest discover -s tools\release` **152/152**, `-s tools\canary` **16/16**, Shield
  `npm test` **40/40**, lint/JVM/debug PASS — automated PASS. After: patch applied +
  re-run "Already applied" (first attempt refused on a wrong anchor with no writes);
  `npm run build` (engine.bin unchanged, parity test PASS), `npm test` **41/41**, lint/JVM/
  debug + androidTest builds PASS. Phone: focused `FilterListsDecodeTest` 2/2;
  `FilterUpdateTest` first run **0/8** — a dev error in the patch (`previous` declared
  inside the save try-block → ReferenceError → every update "internal"), fixed in the same
  uncommitted patch; rerun **8/8** + `verify_filter_updates.py` PASS (fu7prev/fu7back/
  fu7bundled*/fu7next markers, 40 list requests without Cookie/Referer, media ticks through
  update + revert). Full `run_phone_suite.py --output logs\phone-7a-full`: **188/188,
  20/20 audits, restart 1/1, profile unchanged** — device PASS. Strict cost: PC-only
  measurement (`logs\strict-measure.json`); phone numbers NOT RUN (gated).

- **2026-10-29 Slice 4, in progress:** baseline lint/unit/build PASS; initial changed build
  lint/unit/debug/androidTest compile PASS, JVM **92/92**. First focused phone batch
  `phone-slice4-focused`: privacy and capacity passed; two test errors (session.isOpen
  checked off main thread; fixture's native button border invalidated pixel readiness).
  Both corrected in the new test/fixture files; rerun pending. Profile hashes unchanged.
  No product failure established by that batch.
  `phone-slice4-focused2`: 4/4 phone tests, profile unchanged; media/form server
  sequence PASS. Shield audit initially observed only one cold document because
  the test closed the reopened session before its navigation finished; its readiness
  check now waits for title plus Shield document state. Full run compiles that correction.
  The first audit command incorrectly continued to launch the full runner despite its
  nonzero exit; no audit PASS is claimed for focused2. Full evidence remains pending.
  Synthetic tab-sheet screenshot visually inspected; phone copy removed.
  **Final device PASS:** `run_phone_suite.py --output logs/phone-slice4-full`:
  **184/184**, **20/20 audits**, restart **1/1 + audit**, protected profile unchanged.
  `reopen_tabs.txt`: two `/cold.html` document arrivals, no blocked paths, and exact
  `blocked initial → playing changed → blocked initial` sequence. Memory guard +5,163 KB
  (`logs/slice4-perf-stream.txt`); reader stopped. This supersedes the pending statuses above.
  **Automated PASS:** host **152/152**, JVM **92/92**; final exact-source lint/unit/build
  PASS (`logs/slice4-final-build.txt`, 0 errors, baseline 9 warnings + 2 hints).

- **2026-10-29 Codex:** baseline lint/unit/debug build PASS.
  After Slice 3: lint (0 errors, 9 warnings + 2 hints, unchanged), JVM **90/90**,
  build/androidTest compile PASS; host regressions **150/150**. Initial sandbox Gradle
  loopback and host temporary-file errors resolved using the established project temp
  directory outside the restricted execution sandbox; no application workaround.
  Focused `run_phone_suite.py --output logs/phone-slice3-focused --class-name
  com.voidhorizon.browser.PageShareTest`: **4/4**, protected profile unchanged;
  `verify_page_share.py --since-file logs/phone-slice3-focused/start.txt`: **4/4**.
  Real chooser opened and cancelled over playing fixture audio; no recipient selected.
  Final focused `--output logs/phone-slice3-final --class-name
  com.voidhorizon.browser.PageShareTest`: **5/5**, same profile hashes;
  `verify_page_share.py --since-file logs/phone-slice3-final/start.txt`: **4/4**.
  `run_phone_suite.py --output logs/phone-slice3-full`: **179/179**, **18/18 audits**,
  HTTP restart **1/1 + audit**, protected profile unchanged. The sharing audit was
  registered after this runner started; separately ran it on this exact run's start.txt:
  **4/4**, `page_share-extra.txt`. Subsequent full runs automatically include it (19 audits).
  Memory guard +9,403 KB; `logs/slice3-perf-stream.txt` retained, reader stopped.
  Final lint/unit/build rerun PASS (`logs/slice3-final-build.txt`); no additional app changes.
  Settled-dialog capture: guarded lifecycle method rerun **1/1**, profile unchanged
  (`logs/phone-slice3-shot`); screenshot `logs/share-fixture-settled.png` visually inspected:
  all four actions and Close readable/reachable. Phone screenshot removed. Capture delay
  changed only the new test; production code equals the full-run application code.
  Native recipient delivery and audible sound are NOT RUN.

- **2026-10-29 evening (Claude Code):**
  - **automated PASS:** lint at baseline; JVM 86/86; `npm test` 40/40; `Get-GeckoRelease.ps1`
    up to date; `check_release_clean.py` CLEAN, with the canary control finding every marker;
    preflight `PREFLIGHT_PASS_DEVICE_NOT_RUN` for `1ee40c3`.
  - **device PASS:**
    - `PageContextMenuTest` **10/10**, including the new private text-actions test, and its
      audit PASS.
    - YouTube canary **5/5 PASS** (`2026-10-29_1329.json`).
    - Install over 0.1.3 succeeded with the profile kept.
    - First launch: `Shield active`, no media session.
  - **owner-confirmed PASS (debug build):** Slice 2 on real sites (a Google Images image
    opened in a new tab; private-tab copy and paste of an image link).
  - **NOT RUN:**
    - a full phone suite after `f7d0be4`: a one-line view change, covered by the focused
      test; the last full run, `phone-slice2-full5`, was on `878a4db`;
    - release acceptance and UI smoke on 0.1.4;
    - an owner look at the private-tab toolbar (screenshots are blocked in private tabs).

- **2026-10-29 afternoon (Claude Code):**
  - **automated PASS:** `lintDebug` (0 errors, 9 warnings, the baseline); `testDebugUnitTest`
    **86/86** (7 new `LinkMenuTest`); `assembleDebug`. All four new patch scripts re-run as
    no-ops.
  - **device PASS:**
    - `PageContextMenuTest` **9/9** (real long-presses), and `verify_link_menu.py`
      **27/27**:
      - the background tab loaded 3.0 s after the press, only after Switch;
      - no Referer;
      - the normal open carried the cookie and the private open did not;
      - copy, cancel and javascript: links opened nothing, and javascript: never ran;
      - audio kept playing through the menu and a background open.
    - Menu and notice screenshots reviewed for the VOID palette (ignored
      `logs\context-shots`, fixture pages only).
  - **Full suite, five runs:**
    - `phone-slice2-full`: 174/174, 17/18 audits. BUG-079: `page_prompts` missed two server
      reports.
    - `-full2`: 173/174, BUG-080 (+106 MB).
    - `-full3`: 173/174, BUG-080 (+53 MB).
    - `-full4`: 173/174, BUG-080 (+79 MB, spike seen).
    - **`-full5`: 174/174, 18/18 audits, profile unchanged (device PASS)**; churn growth
      9.5 MB.
    - The performance test focused, 3 runs: all PASS (growth −42 / −33 / −18 MB).
  - **NOT RUN / owner:** long-press on real sites; the release rebuild.

- **2026-10-29 (Claude Code), debug build of `5f691af`:**
  - **automated PASS:** `lintDebug` (0 errors, 9 warnings, the baseline);
    `testDebugUnitTest` **79/79** (8 new); `assembleDebug`. Patch scripts re-run as no-ops.
  - **device PASS:**
    - BUG-078 reproduced first (server log runs `repro`/`repro2`).
    - Focused run, the command in `docs/PAGE-PROMPTS.md`: `PagePromptsTest` **15/15**, and
      `verify_page_prompts.py` **26/26**.
    - Full suite, `python tools\release\run_phone_suite.py --output
      logs\phone-slice1-full2`: **165/165**, **17/17 audits**, profile unchanged.
    - Dialog screenshots reviewed for the VOID palette and site lines. They are kept in
      ignored `logs\prompt-shots`, fixture pages only.
  - Earlier attempt: the first full run (`logs\phone-slice1-full`) was killed by the host
    for low PC memory during the androidTest compile. Nothing reached the phone and the
    profile was unchanged.
  - **NOT RUN / owner:** a real pick in the system file picker; real-site select, date and
    sign-in checks; the release rebuild.

- **2026-10-27 evening (Claude Code), on the dirty tree later committed as `7875253`:**
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug assembleCanary`;
    `npm test` (tools\shield) **40/40**; `check_gecko_prefs.py` **24/24**;
    `Get-GeckoRelease.ps1` pinned = latest 159.0.20261022150525; canary host tests
    `python -m unittest discover -s tools\canary -p "test_*.py"` **16/16**; patch scripts
    `gecko-bump-159.0.py` and `BUG-076-…py` re-run as no-ops.
  - **device PASS (agent-observed):**
    - `python tools\release\run_phone_suite.py --output logs\phone-gecko159-catchup`:
      **150/150**, **16/16 audits**, restart 1/1, profile unchanged. Debug profile
      `extensions.json`: Shield 0.5.1 `active=true, userDisabled=false` afterwards.
    - `.\tools\canary\Invoke-YouTubeCanary.ps1 -SkipBuild`: **5/5 PASS** on the first
      attempt (40–52 s played each, 1 tap each, never unmuted, no safety stops, owner apps
      unchanged, canary data cleared). Layer 1 34/34 bundled + 34/34 cached (EasyList
      202610280227, EasyPrivacy 202610280231). `test-results\youtube-canary\2026-10-27_1934.json`.
    - Self-traffic, fresh profile (canary package cleared, New Tab, 60 s):
      **0 unapproved**; `easylist.to`, `firefox-settings-attachments.cdn.mozilla.net`,
      `content-signature-2.cdn.mozilla.net`. `Get-UidTraffic.ps1` delta over a second
      fresh 60 s launch: 14,365,330 B in / 136,720 B out (earlier 158-era first run:
      20.8 MB / 120 s).
    - Self-traffic, debug profile 60 s: 6 Google endpoints (`1e100.net`) plus one approved
      Mozilla host. The debug profile restores one `m.youtube.com` tab, so these are page
      loads, not engine self-traffic; the fresh-profile run above is the engine signal.
  - **NOT RUN:** release build + `check_release_clean.py` on a release APK (release
    build/signing is an owner gate); APK size/memory against 0.1.2 (record at the release
    rebuild); Audio is King owner checks on 159.

- **2026-10-25 evening (Claude Code):**
  - **automated PASS:**
    - Baseline and final `lintDebug testDebugUnitTest assembleDebug`.
    - Host `python -m unittest discover -s tools\release -p "test*.py"` **147/147**
      (4 new auditor tests).
    - Both patch scripts applied, then verified no-ops. `git diff --check` clean.
  - **device PASS (agent-observed), all via `run_phone_suite.py`:**
    - BUG-045 focused 1/1.
    - Three cold `AccessibilityLayoutTest` runs, 7/7 each. Streamed `events` log: 21/21 cases
      create → resume, pause only at teardown.
    - Probe stress 5/5 (150 loads, 0 stalls, server 150/150 complete), background rerun
      20/20, final-code stress 150/150 with 0 frozen processes.
    - **Final full suite 149/149 (41 classes) + 16/16 audits incl. `frame_probe` 11/11,
      restart 1/1 + audit, profile unchanged** (`logs\bug035-045\full2`).
  - **FAIL (own test-gating mistake, fixed before commit):** first full run
    `logs\bug035-045\full` was refused by the BUG-072 validator. It had 144 passes plus 5
    `@Before` assumption entries written as failures.
  - Owner-confirmed checks: none needed (no product change).

- **2026-10-25 final:**
  - **automated PASS:** `.\tools\gecko\Get-GeckoRelease.ps1` (pinned = latest,
    exit 0); Mozilla advisory index/AGP compatibility/Compose compiler primary docs
    rechecked. No engine/toolchain bump. Set session-local JAVA_HOME to Studio JBR
    and TEMP/TMP/JDK_JAVA_OPTIONS to `logs/java-tmp` (Java initially absent from PATH).
  - **automated PASS:** `.\gradlew.bat lintDebug testDebugUnitTest assembleDebug`;
    68 app JVM tests, lint 0 errors / 8 existing warnings / 2 hints. Evidence:
    `logs/catchup-2026-10-25-baseline.txt`.
  - **automated PASS:** `python -m unittest discover -s tools/release -p 'test_*.py'`,
    143/143 (`logs/catchup-2026-10-25-host-agp-fixed.txt`); `npm test --prefix
    tools/shield`, 17 engine checks + 30 Node tests (`logs/catchup-2026-10-25-shield.txt`).
  - **device PASS (agent-observed):** `python tools/release/run_phone_suite.py
    --output logs/catchup-2026-10-25-phone`: 143/143, 40 classes, 0 failures/errors/skips;
    15/15 server audits, automatic HTTP restart 1/1 + audit. This full run used the
    pre-fix runner; its retained full/restart XML was independently validated by
    the final parser (`logs/catchup-2026-10-25-retained-check/`).
  - **FAIL then corrected:** first fixed-runner accessibility batch had 6/6 passing
    phone tests but the validator refused AGP's `<testsuites>` wrapper. Preserved
    `logs/catchup-2026-10-25-a11y/` FAIL summary; profile unchanged. Added wrapper
    counter checks and four regressions; no app workaround or repeated install fix.
  - **device PASS (agent-observed, final runner):** same command with
    `--class-name com.voidhorizon.browser.AccessibilityLayoutTest` and output
    `logs/catchup-2026-10-25-a11y-verified`: 6/6; SearchSubmissionTest with output
    `logs/catchup-2026-10-25-search`: 4/4; `--restart-only` with output
    `logs/catchup-2026-10-25-restart`: 1/1 + restart audit. All summaries PASS.
  - **owner-confirmed PASS:** BUG-005 usual videos: no pre-roll, audible playback,
    Stop works on personal release 0.1.2. Screen-off/headphones/interruption and
    universal YouTube ad blocking are not established by this confirmation.
  - Four protected profile hashes unchanged per batch and first-before → last-after.
    Final cleanup: 0 fixture listeners / 0 project mappings on 8711–8720.

- **2026-10-23 evening (portrait Tools, `dcce26b`):** baseline and final
  `lintDebug testDebugUnitTest assembleDebug assembleDebugAndroidTest` — automated PASS.
  Patch: apply, re-run "Already applied; 12 targets verified", mixed state refused (exit 1).
  `run_phone_suite.py --output logs\phone-full-tools`: **142/143**, every server audit 0,
  profile unchanged; the one failure was a premature `assertIsDisplayed()` on the Shield
  sheet's close button in the new test (sheet still animating in), removed. Then
  `--class-name …PortraitToolsTest` **3/3 × 3 runs** and FoundationLaunchTest **3/3** —
  device PASS. Portrait collapsed chrome ≤ 132dp asserted; expanded screenshot
  `logs\portrait-shots\portrait-tools-open.png` reviewed. Owner look on the release app: NOT RUN.

2026-10-23 — Claude Code engine update check:

- **automated PASS:** `EngineVersionsTest` 4/4; lint 0 errors (WrongConstant suppressed on
  the one fetch with a documented GeckoView annotation gap); debug + test APKs.
- **device PASS (agent-observed):** release app was in front but not playing (media state
  NONE) before testing. `EngineUpdateCheckTest` 5/5 with `vhRealSites=true` (one real
  request), screenshot reviewed, debug profile hashes unchanged, socket sample 0 unapproved
  (`maven.mozilla.org` + `content-signature-2`). A first sample's 2 "UNAPPROVED" lines were
  my `-File` argument mistake (no approved hosts resolved); DNS shows both are approved hosts.
- **NOT RUN:** full connected suite (only the new class), personal release rebuild.

2026-10-23 — Claude Code audit (BUG-069/070/071):

- **automated PASS:** baseline 119/119 host tests, lint/JVM/debug build at `036832e`;
  after fixes **125/125** (6 new); final lint/JVM/debug build PASS. All three patch
  scripts re-run as verified no-ops. Gecko release check: pinned = latest
  158.0.20261021001945.
- **BUG-069:** guard messages present 0/2 → 2/2 under optimized compile; `*.p12`/`*.pfx`
  ignored (`git check-ignore`). **BUG-070:** new test fails on committed harness, passes
  after. **BUG-071:** committed tool `ABORT: Unreviewed Gecko notice source` on the HEAD
  inventory; after: Gecko index `f10916f4…` (4/4 signatures), Maven index `2afc42e2…`,
  both re-verify offline; 158.0 desktop evidence `6a9217b1…` still identical.
- Device Check: Pixel 9a / Android 17, USB powered, 71%, no mappings. Phone left untouched
  (personal release app running with a media session).

Final follow-up to the 2026-10-23 evidence below:
- Release UI smoke PASS: harness fixture tab closed, offline licences panel and
  actual MPL text displayed (`logs/personal-release/ui-smoke.json`). First attempt
  used the initial page title; corrected before commit to the observed ready title.
  Final cleanup verifies four profile files identical to SESSION ENTRY, no project
  reverse mappings/listeners, screenshots archived and named cache captures removed.
- `run_phone_suite.py --output logs/catchup-phone-final-20261023`: **135/135 PASS**.
  14 audit programs passed initially; YouTube audit still assumed the old four seeks.
  BUG-068 corrects the auditor to require six added rapid reversals plus the paused
  seek; negative host regressions and re-audit of the SAME raw server log PASS.
  Corrected output `youtube-controls-corrected.txt` retained alongside the failing
  original; do not rewrite its summary.json to pretend the original command passed.
- `run_phone_suite.py --restart-only --output logs/catchup-http-restart-20261023`:
  **1/1 + restart audit PASS**, profile unchanged. Both runs preserve 4/4 files.
- `python -m unittest discover -s tools/release -p 'test*.py'`: **119/119 PASS**.
  All nine source patch scripts rerun as verified no-ops. Notice generator --check
  PASS; Gecko release checker reports pinned=current.

2026-10-23 — personal APK audit (current):

- Baseline + updated lint/JVM/debug build PASS; JBR 25.0.3 / Gradle 9.6.1 /
  AGP 9.4.1 / Kotlin 2.4.21 unchanged. Gecko `158.0.20261021001945`:
  exact POM dependency list unchanged, 24/24 prefs at Git 08d23041955657e661eef22c8fdc967735300233.
- `tools/release/run_phone_suite.py --output logs/catchup-phone-20261023`:
  **134/135**, all 15 audits PASS, four profile files unchanged. Sole failure
  BUG-065 (test assumed a friendly source tag). Corrected assertion and added
  rapid-seek / actual-notification identity checks; final full rerun underway.
- First production R8 APK failed launch (BUG-066, SnakeYAML Package reflection).
  Fixed with keepnames, mapping confirms TypeDescription retains its package;
  same signing key, install-over. New APK 197,049,179 bytes; SHA256
  `0580c1d7c12056613701f836b6925387c5ea5e09dbcfbdcbd8d93ebd866e66e9`.
  Certificate SHA256 `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5`.
- Packaged preflight PASS against 68a9524; fixed release acceptance report
  `logs/personal-release/phone-final2/acceptance.json`: **device PASS**.
  Cold first-frame 176/158/182 ms; ready 662/664/636 ms; 577,088 KB PSS / 7 processes.
  Four allowed controls arrived once each; six blocked controls never arrived;
  one approved socket endpoint, zero unapproved. Screenshot inspected.
  Raw evidence is local; native rebuild equivalence and comprehensive release
  UI/media/private/backup acceptance are not implied by this bounded harness.
- Host tests **117/117 PASS** after fixture cleanup. One earlier run interfered
  with the live fixture-port precondition of a test; rerun with service stopped passed.
  GPG native verification needs unsandboxed execution; sandbox-only attempt failed.
- Signing directory `C:\Users\Owner\.void-horizon-android-signing` is
  outside Git with owner-only ACL. Retain encrypted owner backups for update continuity.
  APK/signer/preflight/mapping reports under `logs/personal-release/`; no publishing.

2026-10-19 — Claude Code release acceptance harness:

- **automated PASS:** `python -m unittest discover -s tools\release -p "test*.py"`
  **112/112** (14 new). Controls 10/10 vs committed release and debug `engine.bin`.
- **device PASS (agent-observed):** Device Check (Pixel 9a / Android 17 / SDK 37, USB
  powered, 80%, no mappings, app not running) →
  `python tools\release\release_acceptance.py --mode dry --output logs\release-acceptance\dry-20261019c`
  → `DRY_PASS`: controls 10/10 on the installed engine, phone path probe, 0 idle
  endpoints, four profile hashes identical, no mappings/listeners left. Two earlier dry
  attempts FAILED on harness defects (toybox `nc` stdin EOF; sampler needed
  `ANDROID_SERIAL`), fixed before commit; their folders removed.
- **device PASS (refusals):** `--mode release` without `--preflight`/acknowledgement:
  REFUSED before ADB; with them and no release package: FAIL "not installed"
  (`logs\release-acceptance\release-refusal-2`).
- **NOT RUN:** release mode end to end (no approved candidate).

2026-10-19 — Claude Code Maven/Gecko source provenance (host only):

- **automated PASS:** `python -m unittest discover -s tools\release -p "test*.py"`
  **98/98** (22 new, incl. real Mozilla signature valid + one-byte tamper refused).
  Patch `tools\patches\maven-gecko-fixtures-binary.py` applied, re-run verified no-op;
  `git check-attr` shows the fixtures `binary`.
- **automated PASS (acquisition):** Maven index
  `logs\source-provenance\maven-sources-reviewed-4d59f85\maven-sources-index.json`
  SHA-256 `fa9214c2…f75f`; Gecko index
  `logs\source-provenance\gecko-provenance-reviewed-158.0\gecko-provenance-index.json`
  SHA-256 `6a9217b1…a9c3`. Both `--verify-offline` re-runs byte-identical (Gecko incl.
  re-hash, re-signature and re-scan of the tarball). Tamper of a retained source-JAR
  copy refused. Exact commands in `docs/MAVEN-GECKO-SOURCES.md`.
- **automated PASS:** `lintDebug testDebugUnitTest assembleDebug` BUILD SUCCESSFUL
  (no app inputs changed, so tasks were up to date). Device Check at end: Pixel 9a /
  Android 17 connected, USB powered, 80%, no reverse mappings; phone not used.
- **NOT RUN / not applicable:** engine and library rebuilds, Maven PGP verification,
  release signing/R8, phone scenarios (no app change). Trial folders removed.

2026-10-19 later — Claude Code full connected suite (BUG-061 end-to-end, app code of
`8ee19c6`/`a480887`, Pixel 9a / Android 17, USB powered, 80%):

- **device PASS (agent-observed):** session-local scratch runner adapted from Codex's
  `logs\audit-device-run.ps1`: servers `shield_fixture_server`, `shield_panel_server`,
  `list_update_server`, `capture_permission_server`, `http_exception_server` (with
  `logs\http-fixture-{cert,key}.pem`) and `landscape_server`; listeners/mappings
  8711–8718 + **8720**; guard aborts if anything listens on or maps **8719** (none did).
  Unfiltered `:app:connectedDebugAndroidTest` with leave-APKs-installed,
  `vhHttpFixtures=true`, `vhRealSites=true`: **135/135**, 0 failures/errors/skips
  (08:04–08:10; XML `logs\bug061-full.xml`). The count grew from 130 by Landscape 5.
- **device PASS:** all **15** audits `tools\fixtures\verify_*.py --since-file
  logs\bug061-full-start.txt` (permission_startup, shield_panel, scriptlets, tabs,
  downloads, session_restore, youtube_controls, private_tabs, filter_updates,
  capture_permissions, location_permissions, incoming_links, download_manager,
  accessibility, http_exceptions). Landscape log: one `/landscape.html` + `/scrolled`.
- **device PASS:** fresh-process `HttpExceptionTest#restartScope` with
  `vhHttpRestartStage=verify` **1/1**; `verify_http_exceptions.py --restart-verify`:
  0 anonymous root probes, 0 unapproved documents.
- Four profile hashes identical to session entry across both batches. Four synthetic
  test captures (`vh-*.png`, fixture pages) archived to ignored `logs\bug061-captures\`
  and removed from the app cache; nothing left in `/data/local/tmp`.
- **Tooling note (not a product bug):** in Windows PowerShell 5.1 a runner with
  `$ErrorActionPreference='Stop'` treats Java's stderr `NOTE: Picked up
  JDK_JAVA_OPTIONS` as terminating; the first batch's Gradle console log was lost
  (the suite still ran; result taken from the XML). Run Gradle with 'Continue' and
  check `$LASTEXITCODE`.

2026-10-19 — Claude Code audit (BUG-060/061):

- **automated PASS:** baseline before edits — `lintDebug testDebugUnitTest
  assembleDebug` (64 JVM tests), host tooling 75/75. After: host tooling **76/76**
  (`python -m unittest discover -s tools\release -p "test*.py"`), both patch scripts
  re-run as verified no-ops, final `lintDebug` (0 errors, existing 7 warnings/2 hints;
  androidTest re-analyzed), 64/64 JVM tests and `assembleDebug` PASS.
  BUG-060 scratch repro: rejected before, accepted after.
- **device PASS (agent-observed):** fixtures `shield_fixture_server.py` (8711/8712)
  and `landscape_server.py` (8720), only those three ports mapped. One class per run:
  LandscapeLayoutTest **5/5**, LoadErrorTest **1/1**, PermissionStartupTest **4/4**,
  QueuedAddressTest **1/1**, FullscreenTest **1/1** = 12/12.
  `python tools\fixtures\verify_permission_startup.py --since-file logs\audit-start.txt`
  **5/5 PASS** (one checkpoint then one document each, 0 leaks). Landscape log: one
  `/landscape.html` + `/scrolled` on 8720.
- **device repro (expected FAIL, before-state):** throwaway loopback listener on 8719
  mapped → LoadErrorTest FAILED (20 s, no refused-connection notice). Mapping and
  listener removed afterwards.
- Four profile hashes (`bookmarks/downloads/history/session.json`) identical before/after.
- **NOT RUN:** full connected suite (130+), other server audits, release/R8. No owner
  sensory checks were needed for this tooling-only slice.

2026-10-18 — pinned npm source acquisition:

- **automated PASS:** Git/branch/local identity; JBR 25.0.3, Gradle 9.6.1,
  AGP 9.4.1, Kotlin 2.4.21 / Compose BOM 2026.09.00 unchanged. Gecko release
  checker current at 158.0.20261007201254; Mozilla advisory index checked.
- **automated PASS:** pre-edit debug baseline, with session-local JBR/temp paths:
  `.\gradlew.bat --no-daemon "-Dorg.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8"
  :app:lintDebug :app:testDebugUnitTest :app:assembleDebug --console=plain`.
  `logs/upstream-source-baseline.txt`, BUILD SUCCESSFUL (9s); 64 JVM tests,
  existing lint findings unchanged. App/build inputs unchanged in this slice.
- **automated PASS 75/75:** `python -m unittest discover -s tools/release -p
  "test*.py"`, including 29 new acquisition/link tests. Synthetic sources only.
- **BUG-059:** before fix, `python -m unittest discover -s tools/release -p
  "test_source_links.py"` reproduces two escaping hard-link failures. Python
  patch applied and already-applied no-op verified; full suite 75/75 and complete
  real-archive offline repeat PASS after correction. Links are never followed.
- **automated PASS:** `python tools/release/acquire_npm_sources.py
  logs/source-provenance/4d59f85-inventory.json --inventory-sha256
  d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133
  --output-directory logs/source-provenance/npm-upstream-reviewed-4d59f85`.
  Six archives, 17,438,699 bytes, 1,030 regular files; index SHA-256
  `a7cc6f539b3366172db067b4f7f602b55ed9631ca6e67c78e353243ec8b4ce0e`.
  The same command with `--verify-offline --source-index-sha256` and that exact
  index hash repeats every inspection/hash and reproduces the complete index.
- **automated PASS (limited correspondence):** 17 name/version/licence manifests,
  16 published licence files, 25 raw/embedded TypeScript package/content checks.
  116 source-map references resolve; 56 embedded generated-JavaScript references
  are absent upstream and remain explicit gaps. No existing compared source differs.
  Build recipes inspected as data in `logs/npm-source-build-review.txt`.
- **device PASS (agent-observed, read-only):** devices/getprop/battery check,
  Pixel 9a / Android 17 / SDK 37, USB charging at 80%. **NOT RUN:** new device
  scenarios, upstream builds, Git tree/signature validation, release signing/R8,
  Maven/Gecko source acquisition or distribution. No new device milestone claimed.

2026-10-18 — source/candidate preparation:
- **automated PASS:** baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug`
  (8s), 64 app JVM tests, no app change. `Get-GeckoRelease.ps1` pinned=current;
  Mozilla advisory index checked. Fresh releaseRuntimeClasspath report (6s),
  all 122 cached POM licences declared; `make_notices.py ... --check` current.
- **automated PASS:** `python -m unittest discover -s tools/release -p "test_*.py"`:
  **46/46** (22 new + 24 existing). Covers registry identity/hash/commit conflicts,
  redirect/output refusal, POM inheritance/report drift, binary XML/resource
  selection, trusted hashes/certificate/debug/asset/ABI/version policies and R8 records.
- **automated PASS:** `python tools/release/audit_release.py`: merged release
  manifest/resources/assets unchanged and valid. This runs metadata checks only.
- **Negative integration PASS:** actual installed-build debug APK inspected with
  SDK Build Tools 36.0.0/JBR. Android Debug certificate refused even with its correct
  supplied fingerprint; no PASS report created. Actual binary XML/resource parsing
  and three backup/transfer exclusions pass; debug fixture assets also rejected.
  Evidence `logs/source-provenance/debug-rejection.txt`; local binary-policy probe
  `logs/source-provenance/check-debug-policy.py`. No key/release generation occurred.
- Prototype inventory for `5cbddb9`: offline cache-only 13/17 commit declarations;
  after validated pinned registry metadata, **17/17**, six repos, 122 Maven modules,
  119 notice components, four proprietary, zero cached source JARs. Full source
  verification NOT COMPLETE. Final committed-ref path/hash recorded after commit.
- **Final committed inventory PASS:**
  `logs/source-provenance/4d59f85-inventory.json`, **121,314 bytes**, source/tooling
  ref `4d59f85`; SHA-256
  `d935b0b55d4ecd2807cf7cf37707fa5d3fec2d6c1257007bc26005f75b07f133`.
  Commands: `python tools/release/collect_npm_metadata.py --ref 4d59f85 --output-directory logs/source-provenance/npm-registry-4d59f85`;
  `python tools/release/dependency_sources.py logs/provenance-release-deps.txt --ref 4d59f85 --registry-metadata logs/source-provenance/npm-registry-4d59f85 --output logs/source-provenance/4d59f85-inventory.json`.
  Inventory ran twice: created, then already-identical no-op. Summary: 17/17 npm
  declared commits, 122 Maven modules, 119 notice components, four proprietary,
  zero cached source JARs. Metadata completion index SHA-256:
  `8a2cfaa6398ed49864cbb3f764b7390ca2eb135a980511e8de1df077676df875`.
  Raw version metadata retained in that ignored folder; final result record is
  a later docs commit outside the inventory's selected snapshot.
- **NOT RUN / no candidate yet:** genuine signed-release positive preflight,
  R8 execution, release phone/traffic/media/performance/backup acceptance. Broader
  owner gates remain. New phone tests not applicable to host-only tooling.

2026-10-18 — BUG-056 landscape slice:
- Baseline **automated PASS**: root `lintDebug testDebugUnitTest assembleDebug`,
  12s, existing 64 app JVM tests. Pinned Gecko still current; Mozilla advisory index
  checked. Toolchain versions unchanged (Gradle 9.6.1 / JBR 25.0.3).
- Initial restricted wrapper invocation was **BLOCKED/environment** by the existing
  cache lock permission; host-side invocation passed. First new-test compile had
  two invalid imports, corrected before device tests; final compile/build PASS.
- Initial device runs: 1/5, then 4/5, then 4/5. Tool visual-size assertion was
  replaced by visible/clickable semantics (touch target and visual size differ);
  Activity setup now reapplies test orientation after replacing the composition.
  HTTP fixture geometry explicitly includes its required insecure-connection row.
  Media paint timing/probe corrected; final media scenario uses the established
  quiet-tone fixture/native focused input rather than the new silent sample.
  These were new-test issues; the compact geometry and scrolling/session checks
  passed. Final suite counts, profile hashes and screenshot review follow below.
- Related accessibility checks initially 4/6, then 5/6. The replacement-tree wait
  now uses a fixture-only tag; Find geometry loads a page first. The remaining
  narrow-window tool failure revealed an in-flight compact-mode edge case during
  keyboard/inset transitions. Minimum width 480dp prevents narrow-window collapse;
  corrected existing accessibility class **6/6 PASS**. BUG-045 remains Investigating.
- **BUG-057:** related FullscreenTest initially rejected by Android's targeted
  input guard (off-window event; no successful other-app input established).
  It now waits for focus, IME dismissal, painted fixture and valid target bounds.
  Corrected phone scenario **1/1 PASS**, >98% fullscreen coverage/Back exit.
- **Final automated PASS:** `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug`
  (33s); XML confirms **64** JVM tests, zero failures. Debug APK
  `app/build/outputs/apk/debug/app-debug.apk`: **211,728,316 bytes**.
- **Final device PASS (agent-observed): 20/20**, exact XML counts: LandscapeLayoutTest
  5, AccessibilityLayoutTest 6, FullscreenTest 1, FindInPageTest 4, AddressBarTest 4;
  zero failures/skips. Each class ran separately via
  `.\gradlew.bat --no-daemon "-Dorg.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8" :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.<ClassName>" "-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true"`
  with one authorized device explicitly selected in ANDROID_SERIAL before each run.
  Count summaries and raw logs/XML are local under `logs/landscape/`; raw XML stays
  untracked because Gradle includes transport identifiers.
- **Server audit PASS:**
  `python tools/fixtures/verify_accessibility.py --since-file logs/landscape/a11y-start.txt`:
  a11yresize/a11yrotate each one document, allowed controls present, zero leaks.
  Landscape fixture observed `/scrolled`, retained the title/engine view across
  rotation and did not reload. Captures `logs/landscape-page-final.png` and
  `logs/landscape-collapsed-final.png` inspected; stable screenshots after animation.
- **Profile PASS:** targeted run-as SHA-256 before/after for saved session,
  bookmarks, download ledger and History: **4/4 unchanged**. Text hash records
  `logs/landscape-profile-before.txt` / `logs/landscape-profile-after.txt`.
- **owner-confirmed PASS (2026-10-18):** user reports audio continues through
  portrait → landscape → portrait on the landscape fix. This closes rotation
  audibility for this slice, separately from the automated media-state checks.
- **NOT RUN/owner-only:** further audio scenarios, TalkBack speech and actual system
  large-text/split-screen changes. This layout fix does not close those broader
  acceptance gates; no release/signing action occurred.

2026-10-18 later — Codex source-bundle preparation:
- **automated PASS:** baseline `lintDebug testDebugUnitTest assembleDebug` (14s,
  64 app JVM tests, existing lint findings); JBR 25.0.3 / Gradle 9.6.1.
  `Get-GeckoRelease.ps1`: pinned=current; Mozilla advisory index checked, no bump.
- **automated PASS:** `python -m unittest discover -s tools/release -p "test_*.py"`:
  **24/24** (17 source-bundle + 7 release policy). Synthetic corruption/path/private
  file/overwrite/dirty-worktree cases; all temporary test repositories are owned
  scratch copies, never the live phone/profile or main Git history.
- **automated PASS (prototype):** build + identical no-op repeat of commit
  `25db62f`, 441 project files + 17 npm tarballs + two Gecko metadata files;
  verify with `--against-git`. Offline rebuild: all **15** Shield files identical,
  **17** engine checks + **30** Node tests PASS; Node v24.19.0, npm 11.17.0.
- **BLOCKED/environment → PASS:** initial restricted replay hit npm `EPERM`
  creating scoped package directories. Unmodified offline commands in a new
  host-side scratch folder passed; no dependency or application workaround.
- **automated PASS (final committed artifact):**
  `logs/source-inputs/void-horizon-build-inputs-dd948ee-win32-x64.zip`,
  **27,223,523 bytes**, commit `dd948ee16774544e97a0bf40648d1e5f0e6e3888`;
  **445** project files + **17** npm tarballs + **2** Gecko metadata files
  (**464** indexed files plus `SOURCE-INDEX.json`). SHA-256:
  `85574566c3b8ae9c6e1e48439f5f506969624f091a0ea243549cf4b596f95f44`.
  Exact commands (project root; Python resolved from the configured runtime):
  `python tools/release/source_bundle.py build --ref dd948ee --output logs/source-inputs/void-horizon-build-inputs-dd948ee-win32-x64.zip`
  ran twice: created, then already-identical no-op;
  `python tools/release/source_bundle.py verify logs/source-inputs/void-horizon-build-inputs-dd948ee-win32-x64.zip --against-git`
  PASS. Offline replay:
  `python tools/release/rebuild_source_bundle.py logs/source-inputs/void-horizon-build-inputs-dd948ee-win32-x64.zip --sha256 85574566c3b8ae9c6e1e48439f5f506969624f091a0ea243549cf4b596f95f44 --work logs/source-inputs/final-dd948ee-rebuild`
  PASS: **15/15** byte-identical files, **17** engine checks, **30** Node tests;
  report `logs/source-inputs/final-dd948ee-rebuild/rebuild-result.json`.
  The archive intentionally contains the implementation commit's docs, before
  this final verification record; it is not a snapshot of the ensuing docs commit.
- **NOT RUN/not applicable to host-only change:** new phone tests, release APK/AAB,
  signing, R8, upstream-source completeness and distribution/legal acceptance.

2026-10-18 — Codex (final verification):
- **automated PASS:** `Get-GeckoRelease.ps1` pinned=current; advisory index checked.
  `check_gecko_prefs.py --ref FIREFOX_158_0_BUILD2`: 24/24;
  `make_notices.py logs/audit-baseline-20261018.txt --gecko-tag FIREFOX_158_0_BUILD2 --check`:
  current; runtime licence inventory has 0 undeclared modules. Shield `npm.cmd test`:
  17 engine checks and 30 Node tests. Performance safety harness: 25/25 fake-ADB cases.
- **automated PASS:** baseline and fixed-tree `lintDebug testDebugUnitTest assembleDebug`,
  test APK assembly, `:app:processReleaseManifest :app:mergeReleaseResources :app:mergeReleaseAssets`.
  Lint 0 errors / 7 warnings / 2 hints; JVM 64/64. Release auditor PASS;
  seven negative release-policy tests PASS. No release APK generated.
- Initial Gradle attempts: **BLOCKED/environment**, JBR Windows Unix-domain temporary
  socket path; fixed for this session with short ignored `logs/java-tmp` for TEMP,
  TMP and JDK_JAVA_OPTIONS (README). No project toolchain change.
- **device PASS (agent-observed):** focused PermissionStartupTest 4/4 and
  verify_permission_startup.py PASS; four protected profile hashes unchanged.
  First attempt failed at a test checkpoint's 404, corrected before committing the new test file.
- **FAIL → device PASS (BUG-055):** QueuedAddressTest alone 1/1 FAIL before fix
  (expected submitted URL, actual empty), 1/1 PASS after. A comma-separated selector
  initially ran only the other class; XML counts caught it, so it is not BUG-055 evidence.
- **device PASS:** unfiltered `:app:connectedDebugAndroidTest` with
  `-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true`,
  `-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true`,
  `-Pandroid.testInstrumentationRunnerArguments.vhRealSites=true`: **130/130**, no
  failures/errors/skips (6m24s). All 15 fixture audits against
  `logs/audit054-full-start.txt` PASS. Separate `HttpExceptionTest#restartScope`,
  `vhHttpRestartStage=verify`, same leave-installed/fixture flags: **1/1**;
  `verify_http_exceptions.py --restart-verify` PASS, 0 anonymous root probes and
  0 unapproved HTTP documents. Four profile hashes unchanged across both batches.
  Final synthetic failure screenshot inspected; copy removed from phone.
- **automated PASS:** both final source patch scripts replay to five byte-identical
  files; reruns are no-ops, mixed/missing anchors abort without writes. Final
  `lintDebug testDebugUnitTest assembleDebug` + release metadata tasks PASS.
- **NOT RUN:** signed release/R8, actual OEM backup/transfer, new owner sensory checks.

2026-10-15 night — Claude Code (JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1; `Get-GeckoRelease.ps1`:
pinned = latest 158.0.20261007201254, no bump):

- **automated PASS:** baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug` at
  `b4b4675`; after the BUG-053 patch lint 0 errors / 7 warnings / 2 hints, **64** JVM tests, debug +
  test APKs. Patch rerun: verified no-op.
- **device PASS (BUG-052 close, `b4b4675` build):** session-local `logs\c53-full-run.ps1` (eight
  targeted mappings, one start timestamp) → `:app:connectedDebugAndroidTest` with
  `leaveApksInstalledAfterRun=true`, `vhHttpFixtures=true`, `vhRealSites=true`: **123/123**
  (incl. `PrivateHttpUpgradeTest`, four `HttpExceptionTest` cases); all 14 `verify_*.py` audits PASS.
  Fresh-process `HttpExceptionTest#restartScope` + `vhHttpRestartStage=verify` 1/1,
  `verify_http_exceptions.py --restart-verify` PASS (root probes 0).
- **FAIL → device PASS (BUG-053):** the restart run above changed `history.json` (owner's
  `m.youtube.com` visit at 21:34:07). After the fix the same lone run (`logs\c53-bug053-focused.ps1`)
  1/1 + audit PASS with session/bookmarks/downloads/history hashes all unchanged; guard log
  `snapshot: 143 bytes` / `written back (143 bytes)`. Full suite again (`c53b`): **123/123**, 14 audits
  PASS, session/bookmarks/downloads unchanged, History 0 entries touched since run start (only the
  stale test `example.com` entry removed, 41 → 40).
- **NOT RUN:** release/R8, owner sensory checks (§6), killed-run recovery of the new set-aside step
  (behavior matches the documented killed-run case: next completed run restores the cache copy).
- **Licences slice:** automated PASS — `list_runtime_licenses.py` 122/122 declared;
  `make_notices.py … --gecko-tag FIREFOX_158_0_BUILD2` wrote 137 components, `--check` current;
  patch `licences-panel.py` applied, rerun no-op; lint 0 errors / 7 warnings (a PluralsCandidate
  warning on the first wording was fixed through the script), 64 JVM tests, debug + test APKs.
  Licence text hashes: Apache `cfc7749b…`, GPL `3972dc97…` (canonical), MPL `1f256eca…`.
  Device PASS — `LicencesTest` 2/2 alone (four profile hashes unchanged); synthetic screenshots of
  the list and GPL text inspected (readable, dark theme, phone width) then deleted from the phone;
  full suite (`c53c`, both opt-in flags) **125/125**, 14 audits PASS, **all four** profile files
  unchanged (History too — BUG-053 fix confirmed across a full run). Owner visual check: NOT RUN.

2026-10-15 afternoon — Claude Code (JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1; Gecko checker:
pinned = latest 158.0.20261007201254, no bump):

- **automated PASS:** baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug` at
  `7840916`; after the fix lint 0 errors / 7 warnings, **64** JVM tests, debug + test APKs;
  `npm test` in `tools\shield` 30/30. Patch scripts replayed in a clean `7840916` worktree
  reproduce all ten source targets byte-for-byte; both rerun as verified no-ops.
- **FAIL → device PASS:** `PrivateHttpUpgradeTest` (`-P…class=com.voidhorizon.browser.PrivateHttpUpgradeTest`
  `-P…vhRealSites=true`) FAIL before (private: `PrivateHttpBlocked`), **1/1** after.
- **device PASS:** `HttpExceptionTest` (`vhHttpFixtures=true`) three consecutive runs **4/4**,
  each `python tools\fixtures\verify_http_exceptions.py --since-file logs\c52-httpC<n>-start.txt`
  all PASS (private zero plaintext documents/arrivals). Before the endpoint refinement it was
  3/4 three times (second private session showed INSECURE_CONNECTION). `PrivateTabsTest` **7/7**,
  `verify_private_tabs.py` PASS (first fix build).
- **NOT RUN:** full connected suite + 14 audits — `logs\c52-full-run.ps1` was stopped by Claude
  Code for low PC memory; no XML/result exists. Restart-scope check, release/R8, owner sensory checks.

2026-10-15 — HTTP implementation (PowerShell from project root):

- Toolchain: JBR 25.0.3, Gradle 9.6.1, AGP 9.4.1, Kotlin 2.4.21,
  Compose BOM 2026.09.00, GeckoView 158.0.20261007201254. Startup release checker
  `.\tools\gecko\Get-GeckoRelease.ps1`: pinned = latest; no bump needed.
- **automated PASS:** `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest
  :app:assembleDebug --console=plain` (final source): 0 lint errors / 7 warnings /
  2 hints, 62 JVM tests, debug build. `npm test` in `tools\shield`: 17 fixture
  checks + 29 Node tests. `python tools\gecko\check_gecko_prefs.py --ref
  FIREFOX_158_0_BUILD2`: 24/24. Isolated replay of all 14 milestone patch scripts
  against `5756d5c` reproduced all 10 existing source/config targets byte-for-byte.
- **device PASS (agent-observed):** selected phone checked before each batch,
  no playing app media. Focused `HttpExceptionTest` 4/4. An earlier full run was
  121/122 (BUG-051 location-only mitigation); final full **122/122** using
  `.\gradlew.bat :app:connectedDebugAndroidTest
  "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
  "-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true" --console=plain`.
  All 14 `python tools\fixtures\verify_<suite>.py --since-file logs\http-full-start.txt`
  audits PASS: shield_panel, scriptlets, tabs, downloads, session_restore,
  youtube_controls, private_tabs, filter_updates, capture_permissions,
  location_permissions, incoming_links, download_manager, accessibility,
  http_exceptions. Timestamp captured immediately before the run.
- **device PASS (agent-observed):** fresh-process restart run with the same connected
  command plus `-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.HttpExceptionTest#restartScope`
  and `-Pandroid.testInstrumentationRunnerArguments.vhHttpRestartStage=verify`: 1/1;
  `python tools\fixtures\verify_http_exceptions.py --since-file logs\http-restart-start.txt
  --restart-verify` PASS. No HTTP document after expiry, no anonymous root probes;
  private top-level/frame/image/script/fetch/WS arrivals all zero. Other-origin,
  port, redirect, dismissal and untrusted-certificate cases PASS. Allowed controls
  arrived, ads/trackers did not. Synthetic normal warning screenshot inspected.
- **device PASS (agent-observed):** `.\tools\perf\Measure-Performance.ps1
  -ColdRuns 1 -HotRuns 1 -IdleSeconds 1`, run `20261015-124359`: cold first frame
  655 ms, ready 1680 ms, hot 43 ms; PSS 678,385 KB foreground / 538,337 KB background.
  One-run smoke, not a replacement benchmark. Four owner profile file hashes
  (session/bookmarks/downloads/history) unchanged; no recovery files remain.
  Saved session/download/bookmark hashes also unchanged across connected batches.
- **automated PASS:** `:app:processReleaseMainManifest` merged policy: cleartext
  false, no debug network config or debuggable flag. **NOT RUN:** release APK/R8,
  HTTP-specific Back/popup/crash races, new owner sensory checks. No result is
  promoted to audible/owner-confirmed PASS. Normal-startup config checked on phone:
  HTTPS-only true, timeout helper false, no test DNS/LNA prefs, none persisted in
  native prefs.js. Cleanup verified eight mappings/five helpers removed.

2026-10-15 — HTTP exception API audit:

- **automated PASS:** `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest
  :app:assembleDebug --console=plain` (existing results up-to-date, unchanged app).
  Gecko release check pinned = latest 158.0.20261007201254 after network retry;
  Mozilla security index checked, no newer engine bump indicated.
- **Source findings:** downloaded/read `GeckoSession.java`, `StorageController.java`,
  `WindowGlobalParent.cpp`, `nsHTTPSOnlyUtils.cpp`, `StaticPrefList.yaml` at
  `FIREFOX_158_0_BUILD2`, as text only, under ignored `logs/https-api/`. Pinned
  links and exact relevant lines in HTTP-EXCEPTIONS. Development Javadoc agrees
  about the error-document method; conclusions use pinned source.
- **device PASS (agent-observed, read-only):** ADB devices/model/release/sdk,
  USB battery 80%, launcher/unlocked. **NOT RUN:** HTTP exception/probe runtime
  fixtures, new connected suite or install; no implemented behavior to verify.
  Source review is not upgraded to phone PASS; prior suites remain historical.

2026-10-15 — BUG-049 fix:

- **automated PASS:** pre-edit `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest
  :app:assembleDebug --console=plain` (JBR 25.0.3, Gradle 9.6.1; Android inputs
  unchanged, existing results up-to-date). Required cache-access escalation approved.
  Gecko checker pinned = latest 158.0.20261007201254 after network-access retry.
- `python tools/patches/BUG-049-performance-session-safety.py`: **automated PASS**,
  then verified already-applied no-op. First patch preflight refused an overlapping
  indentation anchor without writes; corrected before application.
- `.\tools\perf\tests\Test-PerformanceSafety.ps1`: **automated PASS 25/25**.
  Includes rejected/partial/changed backups, probe/hash errors, pre-existing recovery
  files, original-removal failure with/without taking effect, staged-copy/rename/hash/
  cleanup failures, combined failures, absent original and lock during measurement.
- PowerShell parser check on all four perf scripts and `git diff --check`:
  **automated PASS**. No extra dependency or process/device required for fake suite.
- **device PASS (agent-observed):** device/media/focus check immediately before
  `.\tools\perf\Measure-Performance.ps1 -ColdRuns 1 -HotRuns 1 -IdleSeconds 1`
  (`logs/verify-bug049-phone.ps1` wrapper). Report `logs/perf-20261015-114048.txt`:
  cold 950 ms, ready 2135 ms, hot 42 ms, foreground/background PSS
  696,129/551,780 KB. One smoke sample with 1-second idle windows, not a benchmark.
  Session/bookmarks/downloads/history SHA-256 unchanged; no backup/marker/staged copy.
- **NOT RUN:** corrupt/failing phone writes (fake transport only), new connected
  suite (app/test APK unchanged), release/R8, owner sensory checks. No app install,
  data clear or uninstall. Existing 118/118 history is not a new full-suite result.

2026-10-15 — Codex catch-up:

- **automated PASS:** clean Git/branch/history/local identity and tracked icon/source
  inspection. JBR 25.0.3 via session-local JAVA_HOME; `.\gradlew.bat --version`
  reports Gradle 9.6.1, embedded Kotlin 2.3.21 (app compiler catalog is 2.4.21).
  Initial wrapper-cache access was sandbox-blocked; approved retry passed.
- `.\tools\gecko\Get-GeckoRelease.ps1`: **automated PASS**, pinned = latest
  158.0.20261007201254 (initial sandbox network failure; approved retry passed).
  Mozilla advisory index and primary AGP/Compose setup pages checked; no bump.
- **device PASS (agent-observed, read-only):** `adb devices -l`, targeted getprop
  model/release/sdk, `dumpsys battery`, USB connected/configured and reverse-list checks.
- `.\logs\catchup-perf-backup-repro.ps1`: **automated PASS (BUG-049 reproduced)**
  using synthetic state and a fake ADB shim. Copy trace: original → corrupt backup,
  then rejected backup → original. No real ADB invocation in harness.
- **NOT RUN:** lint/unit/build/connected suites or new app smoke (no implementation
  changed); historical 118/118 and BUG-048's subsequent focused runs remain previous
  evidence, not a new full-suite result. No owner sensory result upgraded.

2026-10-15 — Claude Code (JBR 25.0.3, Gradle 9.6.1, Kotlin 2.3.21, ADB 37.0.1; Gecko checker:
pinned = latest 158.0.20261007201254, no bump):

- **automated PASS:** baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug
  :app:assembleDebugAndroidTest` at `823f993`, and again after each change.
- **Audit:** every Codex patch script of `effc7f1`/`fb0a3d3` replayed on its parent in a throwaway
  worktree reproduces the committed source (residue only where a later script patched a file the
  commit created). At HEAD 9 report already-applied, 4 ABORT without writes (superseded); tree clean.
- **BUG-047:** `PrivateDownloadsTest` **FAIL 0/2** before, **device PASS 2/2** after.
- First full suite (`fd3b609` tree): **device PASS 116/116**; all 13 audits PASS.
- `PerformanceBaselineTest` focused: **device PASS 2/2** (twice; churn −14 / −11 MB after warm-up).
- `.\tools\perf\Measure-Performance.ps1 -ColdRuns 5 -HotRuns 5 -IdleSeconds 60`: **device PASS
  (agent-observed)**, results in docs/PERFORMANCE.md (first attempt aborted on a logcat quoting
  error and restored the session correctly; fixed before the real run).
- Second full suite (lint/units/builds + connected, perf tree): **device PASS 118/118**; 12/13 audits
  PASS, private_tabs **FAIL** (`recover: documents=2`) → BUG-048. After the fix: `PrivateTabsTest`
  3 consecutive runs **7/7**, audits PASS (`recover documents=2 cookie=empty`). The full suite was
  not repeated after this test-only change.
- Owner `session.json`, `downloads.json`, `bookmarks.json` SHA-256 identical from session start
  through every run and at the end.
- NOT RUN: release/R8, battery drain, TalkBack, owner sensory checks.

2026-10-15 — Codex accessibility:

- **automated PASS:** Git/identity/assets/source baseline; JBR 25.0.3, ADB 37.0.1,
  Gradle 9.6.1. Gecko checker pinned = latest 158.0.20261007201254; Mozilla advisories
  and primary AGP/Compose/accessibility/layout references checked; no bump needed.
- Baseline and modified `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug
  :app:assembleDebugAndroidTest --console=plain`: **automated PASS**, 57 JVM units,
  0 lint errors / 7 baseline warnings / 2 hints. Two initial compile errors corrected
  (explicit BoxWithConstraints scope, constrainHeight extension import).
- `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true
  -Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.AccessibilityLayoutTest
  --console=plain`: before-fix 3/3 **FAIL** (79.6dp address, 0dp Find, missing Selected);
  corrected run1 5/6 (BUG-044 cleanup), run2 5/6 (BUG-045 no root on first cold case),
  final run 3 **device PASS (agent-observed), 6/6**. `verify_accessibility.py
  --since-file logs/a11y-focused3-start.txt`: both resize/rotation **PASS**, one
  document, allowed controls present, zero blocked arrivals. Same GeckoSession/
  GeckoView and address edit/focus retained on resize, real landscape page space
  measured, Activity orientation restored. Local XML in logs/a11y-before/ and
  logs/a11y-focused1..3/. Narrow screenshot inspected; landscape screenshot caught
  rotation animation and is not treated as final settled visual evidence.
- Actual TalkBack speech/traversal, switch access, real split screen, system-font
  changes and release/R8: **NOT RUN**. No sensory/audio result upgraded.
- First full suite: **113/114**, all 13 audits PASS; only the touch-size test's
  clipped-bounds assertion failed (BUG-046). Corrected isolated case **1/1 PASS**.
  Final `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain`:
  **device PASS (agent-observed), 114/114**, all 13 audits
  `python tools/fixtures/verify_<shield_panel|scriptlets|tabs|downloads|
  session_restore|youtube_controls|private_tabs|filter_updates|capture_permissions|
  location_permissions|incoming_links|download_manager|accessibility>.py
  --since-file logs/a11y-final-start.txt` PASS. XML/audit results in logs/a11y-final/.
- Saved normal-session and download-journal SHA-256 unchanged from session entry
  through both full runs. Final APK 211,514,407 bytes. Lint remains 0 errors / 7
  baseline warnings / 2 hints; 57 JVM units. Current supplemental patches rerun
  as verified no-ops; initial responsive/root-readiness hunks were subsequently
  refined and may now safely ABORT as superseded. No bulk historical-script run.
  `git diff --check` PASS. No new product regression; BUG-035 did not recur.

2026-10-14 — Codex downloads list:

- **automated PASS**: startup Git/identity/source/assets inspection, JBR25.0.3,
  ADB37.0.1, Gradle9.6.1; Gecko checker pinned=latest158.0.20261007201254.
  Mozilla advisories (Firefox158 fixes), AGP9.4 compatibility, Kotlin/Compose and
  Gradle Java25 matrix checked against primary documentation; no bump needed.
- Baseline and modified `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest
  :app:assembleDebug :app:assembleDebugAndroidTest --console=plain`:
  **automated PASS**, 57 units, 0 lint errors / 7 baseline warnings / 2 hints.
- Focused `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true
  -Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.DownloadManagerTest
  --console=plain`: initial **FAIL 6/7** (BUG-040), fixed rerun **device PASS
  (agent-observed) 7/7**, eight `verify_download_manager.py --since-file
  logs/manager-focused2-start.txt` server cases each requested exactly once.
- Pulled/inspected `logs/downloads-list.png`: controls/name/bytes/date readable at
  current phone font scale. Open callback inspected without external-app launch.
  External viewer/chooser, Android8–9 and release/R8: **NOT RUN**.
- Full `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain`:
  **device PASS (agent-observed)** 106/106 before final test safeguard, then final
  **108/108**, including full 100-row owner-journal recovery/late-write/absence
  checks and failed-stream metadata. No new bug after BUG-040. BUG-035 did not recur.
- After each full run, `python tools/fixtures/verify_<shield_panel|scriptlets|tabs|
  downloads|session_restore|youtube_controls|private_tabs|filter_updates|
  capture_permissions|location_permissions|incoming_links|download_manager>.py
  --since-file logs/manager-<full|final>-start.txt`: **device PASS (agent-observed)**,
  all 12. Blocked requests absent, allowed controls present, media/list-update and
  permission/private regressions pass. Logs/XML are ignored in `logs/manager-full1/`
  and `logs/manager-final/`.
- Final saved normal-session and download-journal SHA-256 equal their pre-run
  values. `cache/vh-owner-downloads.bin` absent after successful recovery. Final
  APK 211,508,487 bytes. Current patch scripts rerun verified no-op; the first
  BUG-039 cleanup script is superseded by its helper patch (do not run old scripts
  in bulk). `git diff --check` PASS.

2026-10-14 ~18:50 — find in page, Pixel 9a / Android 17:

| Check | Result |
| --- | --- |
| Lint / unit / build | automated PASS — 9 baseline lint findings; 56 units |
| `find-in-page.py` run + rerun | automated PASS — applied, then "Already applied" |
| FindInPageTest ×2 | device PASS (agent-observed) — 4/4 each: 7 matches (5 page + 2 frames), 6 with match case, next visits all and wraps, previous, No matches, 256 bound, private tab 7, Back/reload/tab switch close, late result ignored |
| Full `connectedDebugAndroidTest` + eleven audits (`logs\find-full1-start.txt`) | device PASS (agent-observed) — 99/99, all PASS |
| Owner: share from a real app → card → Open | owner-confirmed PASS (18:33 screenshot) |
| Find bar look/feel on real sites | NOT RUN — optional owner check |
| Saved-session hash across this run | not established — no pre-run hash recorded; it differs from the earlier value because of the owner's own share at 18:33 |

2026-10-14 late night — Claude Code, Pixel 9a / Android 17, GeckoView 158.0.20261007201254:

| Check | Result |
| --- | --- |
| Lint / unit / build | automated PASS — 9 baseline lint findings; 56 units (IncomingLinksTest 4 new) |
| IncomingLinksTest runs 1–5 | FAIL (teardown only) — second instance via startActivity, then setIntent vs ActivityScenario; runs 4–5 retested unchanged code (BUG-037). Server audits PASS in every run |
| IncomingLinksTest runs 6, 7 + `verify_incoming_links.py` | device PASS (agent-observed) — 5/5 each; opened runs 0 leaks / 1 document; shared-unopened and tab-limit runs 0 requests |
| `am start` VIEW + SEND warm | device PASS (agent-observed) — delivered to the running instance; link 0 leaks, shared link never requested; card screenshot `logs/incoming-shared-card.png` |
| Home → `am kill` → `am start` VIEW (task reused) and with `-f 0x10008000` (new task) | device PASS (agent-observed) — COLD launches; 0 leaks, 1 document each; no crash entries |
| Full `connectedDebugAndroidTest` + eleven audits (`--since-file logs\incoming-full1-start.txt`) | device PASS (agent-observed) — 95/95, all PASS |
| Owner session hash before/after manual checks and full run | device PASS — identical (backup/restore via `run-as`, backup removed) |
| `Watch-UidSockets.ps1 -Launch -Seconds 30` | device PASS — 1 approved, 0 unapproved |
| Sharing/opening from a real app (owner) | NOT RUN — optional owner check (§6) |

2026-10-14 night — Claude Code. JBR 25.0.3, Gradle 9.6.1, GeckoView 158.0.20261007201254
(`Get-GeckoRelease.ps1`: pinned = latest), Pixel 9a / Android 17 SDK 37:

| Check | Result |
| --- | --- |
| Baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest`; installed APK SHA-256 = HEAD build | automated PASS |
| BUG-036 regression on unchanged app code | FAIL as expected — records `[1, 0]` kept (`logs/loc-bug036-before/`) |
| Patch scripts (3), run + rerun | automated PASS — applied, then "Already applied" |
| Final Gradle build | automated PASS — lint 9 baseline findings (7 warnings / 2 hints), none in new code |
| `LocationPermissionsTest` run 1 | FAIL 3/6 — VALUE_PROMPT re-adds records (fixed: value 0); test called `storageController` off the UI thread (test bug) |
| Runs 2–4 | FAIL 5/6 — private-tab tap at 420 dp landed outside the app window (test geometry; private iteration now uses the top button) |
| Runs 5 and 6 | device PASS (agent-observed) — 6/6 each |
| Full `connectedDebugAndroidTest` run 1 | FAIL 89/90 — FoundationLaunchTest caught the new permissions (intended; reviewed set patched) |
| Full run 2 + ten `verify_*.py --since-file logs\loc-full2-start.txt` (incl. capture + new location audit) | device PASS (agent-observed) — 90/90; all audits PASS (`logs/loc-full2/`) |
| `python tools\gecko\check_gecko_prefs.py` | automated PASS — 23/23 incl. both geo prefs |
| `Watch-UidSockets.ps1 -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved Mozilla endpoint, 0 unapproved |
| Owner location gate (17:49–17:51): normal + private, Precise | owner-confirmed PASS — fixture `location-granted` ×2, denials before/after; fused provider registrations 12 s each, 1 fix each, none after. Owner used the one-shot button on the `kind=both` page; continuous-watch revocation is not owner-tested |

Codex continuation — 2026-10-14, JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1,
GeckoView 158.0.20261007201254, Pixel 9a / Android 17 SDK 37:

- `Get-GeckoRelease.ps1`: automated PASS, pinned = latest. Mozilla advisories,
  AGP compatibility and Kotlin Compose compiler setup primary docs checked;
  no engine/toolchain bump. Actual icons/generators/provenance present and preserved.
- Baseline and modified `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug
  :app:assembleDebugAndroidTest --console=plain`: automated PASS; 52/52 units,
  lint 0 errors / existing 7 warnings / 2 hints. Debug APK 211,285,258 bytes.
- Focused phone test class `CapturePermissionsTest`, leaveApksInstalledAfterRun:
  initially 3/4; stronger BUG-032 same-thread regression FAIL before → PASS after;
  final focused 6/6 (before additional BUG-034 regression). Local XML retained.
- Initial capture server audit FAIL (missing location denial report despite phone
  title/test PASS), tracked as BUG-033. First full suite 83/83 and nine audits PASS.
  After BUG-034: permission class 7/7; full suite 83/84 (BUG-035, fixture-ready
  timeout before separate-network input), isolated SearchSubmissionTest 4/4.
  Final full rerun **device PASS (agent-observed), 84/84**, plus all nine audits
  `python tools/fixtures/verify_<shield_panel|scriptlets|tabs|downloads|session_restore|
  youtube_controls|private_tabs|filter_updates|capture_permissions>.py --since-file
  logs/capture-final-rerun-start.txt`. Server evidence: no blocked arrivals,
  allowed controls arrived, four permission-denial reports/no grants, media
  stayed playing through list updates. Saved normal session SHA-256 before/after
  identical (local logs/capture-owner-session-*.txt). XML in logs/capture-final-pass/.
  Exact test command: `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain`.
  All six new Python patch scripts rerun: verified Already applied/no writes.
- Actual Android consent/grant/capture-revocation: ~~BLOCKED on owner~~ →
  **owner-confirmed PASS (2026-10-14 evening, Claude Code session)**: the owner
  granted Android CAMERA/RECORD_AUDIO and the site prompt, once in a normal and
  once in a private tab; the indicator went away after Block and reload both times.
  Device evidence (agent-observed): fixture `granted` ×2, then 33 requests
  `denied-NotAllowedError`; camera service CONNECT/DISCONNECT 17:08:48→17:09:27 and
  17:10:19→17:10:42; appops durations match; camera/mic closed afterwards; no crash
  entries. Commands: `capture_permission_server.py` + `adb reverse tcp:8715`
  (removed after), `dumpsys media.camera`, `dumpsys appops --package`. Details in
  docs/SITE-PERMISSIONS.md.
- Agent UI check: package-scoped MainActivity launch, focus-guarded Permissions
  tap, screenshot pulled/inspected. Panel readable, exact origin, Blocked state,
  Ask/Block/Close visible. Screenshot/UI phone temp files removed. PowerShell's
  terminating treatment of monkey stderr interrupted the first launch command;
  replaced with verified explicit activity launch; no unrelated-app input.

2026-10-14 — Claude Code. JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1, GeckoView 158.0.20261007201254
(`Get-GeckoRelease.ps1`: pinned = latest), Pixel 9a / Android 17 SDK 37:

| Check | Result |
| --- | --- |
| Baseline `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — 44/44 units |
| Patch scripts `filter-updates-shield.py`, `-app.py`, `-test-listener.py`, `-approved-host.py`, `BUG-031-dense-socket-sampling.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `npm run build` (tools/shield) | automated PASS — both `engine.bin` byte-identical to the committed ones |
| `npm test` | automated PASS — 17 engine checks + 27 node tests (13 new) |
| Final Gradle build | automated PASS — lint 0 errors / 7 warnings / 2 hints (baseline); units 50/50 |
| `connectedDebugAndroidTest … class=…FilterUpdateTest`, run 1 | FAIL 2/6 — fixture marker named `m.gif` hit EasyPrivacy's `/m.gif?` rule (fixture bug, fixed) |
| Same, run 2 | device PASS (agent-observed) — 6/6 |
| Full `connectedDebugAndroidTest` (leaveApksInstalledAfterRun) | device PASS (agent-observed) — 77/77; results in `logs\fu-full1\` |
| `verify_filter_updates.py` + the seven existing `verify_*.py`, `--since-file logs\fu-full-start.txt` | device PASS (agent-observed) — all 8 PASS; 32 list requests, no Cookie/Referer; tone kept playing through an update |
| Live: Shield panel → Check for updates (`logs\fu-panel-before.png`, `fu-panel-after.png`) | device PASS (agent-observed) — `updated` 3 s after the tap; EasyList 202610121919 → 202610141911, EasyPrivacy → 202610141903; second check `current` |
| `Watch-UidSockets.ps1 -Launch -Seconds 150` during the live update | FAIL as evidence — easylist.to never sampled (BUG-031); 1 approved Mozilla endpoint; 5 Google endpoints from the owner's restored m.youtube.com tab (page traffic, not attributable by IP alone) |
| BUG-031 fixed sampler: positive control (another UID) and app idle | automated/device PASS — endpoints returned; idle app 0 |
| Socket rerun during a live update (owner "go", 12:34; fixed sampler, 40 s, Check tapped at +5 s) | device PASS (agent-observed) — `approved tcp 104.21.60.31:443 easylist.to`; update `updated` (EasyList 202610141931). 1 **unattributed** CloudFront endpoint (143.204.160.97) with the owner's Dailymotion tab selected; no approved host or app code uses CloudFront |
| Process death: paused media released (`cmd media_session dispatch stop`; plain `am kill` refuses while the paused session is held, correct Android behaviour) → Home → `am kill` → relaunch | device PASS (agent-observed) — new PID; Shield READY 1.67 s after process start (bundled-only baseline 1.35–1.42 s; about +0.3 s to load and verify the stored update); 135,332 rules; same live versions; "Updated … from easylist.to", no fallback; no automatic re-download; 0 audio players (no autoplay); `logs\fu-after-restart.png` |
| Owner, 12:27–12:29: own "Check for updates" (newer lists installed; EasyPrivacy 202610141911), real-site use incl. Dailymotion video, screenshots | owner-confirmed PASS — "All working. Videos on other sites like Dailymotion work well" |
| Read-only after owner's use: Dailymotion playing with app in background (session PLAYING, 1 started player), media card moved from the YouTube item to Dailymotion with no leftover player, no crash entries | device PASS (agent-observed) |

2026-10-13 Codex slice — JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1,
GeckoView 158.0.20261007201254, Pixel 9a / Android 17 SDK 37:

| Check | Result |
| --- | --- |
| Git/identity/source/assets; device check and getprop/battery | automated PASS / device PASS — clean main at startup 68f91fb; repository-local identity correct; USB 80% |
| `Get-GeckoRelease.ps1`; Mozilla advisories; AGP/Compose primary docs | automated PASS — pinned = latest; no engine/toolchain bump |
| Baseline and final `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — lint 0 errors / 7 existing warnings / 2 hints, 44/44 units, debug/test builds |
| Four new Python patches, run/rerun; `git diff --check` | automated PASS — exact preflight, verified no-op reruns; an initial lifetime-patch anchor mismatch refused all writes and was corrected |
| `npm test` in tools/shield | automated PASS — 17 engine + 14 Node tests (31 total) |
| `:app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — 72/72; results kept locally in logs/private-full/results.xml |
| Seven `python tools\fixtures\verify_*.py --since-file logs\private-full-start.txt` (private_tabs, shield_panel, scriptlets, tabs, downloads, session_restore, youtube_controls) | device PASS (agent-observed) — all PASS; private cookies/server headers agree with storage reports, normal cookie retained, popup private, immediate last-close cleanup, zero blocked arrivals/all allowed controls |
| BUG-030 before-fix regression | FAIL — simulated onCrash + actual recovery retains old.isOpen. First test assertion ran off UI thread; corrected before product failure established. Final full regression PASS |
| `.\tools\fixtures\Test-PrivateTabs.ps1` | device PASS (agent-observed) — focused controls create a live private tab in the real non-instrumented app, cookie/storage set; background am kill removes main PID; restart verifier 1/1, no private tabs/media, old private cookie/storage empty; server audit PASS |
| Final test-only verifier compilation/lint | automated PASS — removed unused preparation stub after full run; final APK has 71 test methods. App source unchanged; final process-death verifier separately PASS |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30`; `Get-AppPss.ps1` | device PASS (agent-observed) — 1 approved Mozilla endpoint, 0 unapproved; PSS single sample 819,685 KB / six processes (800 MB), not a private-tab benchmark |
| Pulled/inspected normal page + switcher screenshots, cleanup | device PASS (agent-observed) — logs/private-final-*.png local only; New private tab visible, phone temp screenshot/UI files removed; mappings 8711–8713 removed |
| Private playback audibility/screen-off continuity; real renderer death; private rotation/split-screen | NOT RUN / owner confirmation pending — agent-observed media/service cleanup passes; no sensory result upgrade |

Late afternoon (2026-10-13, Claude Code):

| Check | Result |
| --- | --- |
| Owner: YouTube lock screen ⏪/⏩ 10 s, Stop clears the card | owner-confirmed PASS |
| Owner: YouTube watch pages in History (screenshot 13:17) | owner-confirmed PASS |
| Patch scripts BUG-027 ×3, BUG-028 ×2, BUG-029 (run, rerun) | automated PASS — applied, then "Already applied" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors / 7 warnings / 2 hints; units 44/44 |
| Full suites with capture, before fixes (`logs\bug027-run1..3`) | FAIL — 63/64, 64/64, 63/64 (BUG-029; BUG-027 reproduced + captured) |
| Full suites after first fixes (`logs\fix-run1..3`) | FAIL — 63/64 ×3: keyboard still up (focus manager outside the sheet) |
| `HistoryTest` ×3 after sheet-focus fix | device PASS (agent-observed) — 3/3 |
| `TabsTest` with guard: session sha256 before/after; guard log | device PASS (agent-observed) — identical; "written back (140 bytes)" |
| Full suites ×3 (`logs\final-run1..3`) + six `verify_*.py` audits | device PASS (agent-observed) — 64/64 ×3; session sha256 identical after each; all audits PASS |
| Fixture History entries created by the final runs | device PASS (agent-observed) — 0 |
| BUG-029 race on the phone | supporting only — 0 failures in 3 runs (seen 1 in 4 before) |
| Gradle problems report | finding — every test uses the deprecated v1 `createAndroidComposeRule` (pre-existing) |

Afternoon session (2026-10-13, Claude Code). JBR 25.0.3; `adb` from the SDK path.

| Check | Result |
| --- | --- |
| Git / identity; device check (Pixel 9a, Android 17 / SDK 37, USB powered, 80 %) | automated PASS / device PASS |
| `.\tools\gecko\Get-GeckoRelease.ps1` | automated PASS — pinned = latest 158.0.20261007201254 |
| Codex patch scripts rerun (BUG-024, BUG-025, youtube-media-controls, -lifecycle, fixture-route) | automated PASS — all "Already applied" |
| New patch scripts `youtube-controls-debug-match.py`, `shield-0.4.3-version.py`, `youtube-controls-fixture-probe.py`, `BUG-026-engine-default-media-features.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `npm test --prefix tools\shield` | automated PASS — 17 engine checks + 14 node tests (incl. no-port rule) |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors / 7 known warnings / 2 hints; units 43/43 |
| `YouTubeMediaControlsTest` on Codex's tree, then after the port fix | FAIL 2/2 both times — seek actions never appeared (port: script not injected; then BUG-026) |
| Same after BUG-026 + `python tools\fixtures\verify_youtube_controls.py --since-file logs\ytc-start.txt` | device PASS (agent-observed) — 2/2; server audit: 10 s forward/back, seek bar, paused seek stays paused |
| Full `connectedDebugAndroidTest` (leaveApksInstalledAfterRun), run 1 | FAIL 63/64 — `HistoryTest.panelSearches…` row tap started no load (BUG-027) |
| `HistoryTest` alone ×3 | device PASS (agent-observed) — 3/3 |
| Full suite run 2 + all six `verify_*.py` audits (downloads, scriptlets, session_restore, shield_panel, tabs, youtube_controls) | device PASS (agent-observed) — 64/64; all audits PASS; logs kept in `logs\full-run2\` |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| A comma-separated `class=` list | finding — ran only its first class here; run classes one per command |
| YouTube lock screen (real site, screen off): ⏪/⏩ 10 s, seek bar, ■; YouTube watch page in History | owner-confirmed: PENDING |

Morning implementation session (2026-10-13, Claude Code). Toolchain: `$env:JAVA_HOME =
"C:\Program Files\Android\Android Studio\jbr"` (java is not on PATH in this shell).

| Check | Result |
| --- | --- |
| Patch scripts `BUG-023-notification-icon.py`, `history.py`, `history-clear-plural.py`, `media-controls.py` (run, rerun) | automated PASS — applied, then "Already applied"; `make_notification_icon.py` rerun "unchanged" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` (final tree) | automated PASS — lint 0 errors / 7 known warnings; units 43/43 |
| Full `connectedDebugAndroidTest` (leaveApksInstalledAfterRun) after BUG-023 / history / media controls | device PASS (agent-observed) — 48/48, 59/59, 61/61 |
| Panel, scriptlet, tabs, downloads, session-restore server audits after each full run | device PASS (agent-observed) — all PASS |
| `HistoryTest` first run after installing the history APK | FAIL then PASS — panel test "No compose hierarchies found" once (phone awake/unlocked); passed alone, 3 more class runs and in both later full suites; cause not established |
| `MediaControlsTest` first version | FAIL (test race: seeked→playing title overwrite); fixture now counts events; 3/3 runs PASS |
| Owner's real history after test runs | device PASS (agent-observed) — 0 fixture entries left (counts only inspected) |
| History by hand: visit → Home → `am kill` → reopen | device PASS (agent-observed) — entry listed; ✕ deleted only that entry; empty state, Clear disabled |
| Media card by hand (fixture): handlers page ⏮·seek·⏭·■, dispatch next/previous reached page; plain page ⏪·seek·⏩·■, ⏩ 21→31 s, ⏪ 33→23 s, ■ paused + service gone | device PASS (agent-observed) — `logs/mc-*.png` |
| YouTube (`m.youtube.com`, signed in) media session | device PASS (agent-observed, finding) — `actions=519` (play/pause/stop), no tracks/seek/position; dispatch stop → player paused, session inactive, service gone |
| `Watch-UidSockets.ps1 -Seconds 30` (after history) | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| BUG-023 glyph look; lock-screen controls in everyday use (screen off); history in everyday use | owner-confirmed: PENDING |

Catch-up session (2026-10-13, Claude Code):

| Check | Result |
| --- | --- |
| `git status` / branch / log / local identity | automated PASS — clean `main` at `b160a5e`; identity jass3n1337 |
| Device check (`adb devices -l`, getprop, `dumpsys battery`) | device PASS — Pixel 9a, Android 17 / SDK 37, USB powered, 75 % |
| `.\tools\gecko\Get-GeckoRelease.ps1` | automated PASS — pinned = latest 158.0.20261007201254 |
| `adb logcat -b crash -d` filtered to the package; `pidof` | device PASS — no app crash entries; app not running |
| `javap` on the GeckoView 158 AAR (`MediaSession`, `Delegate`, `Feature`, `PositionState`, `Metadata`) | automated PASS — API survey for §7 |
| Lint / unit / build / connected tests | NOT RUN — no source change this session |

Session restore milestone (2026-10-12, Codex):

| Check | Result |
| --- | --- |
| JBR `java -version`; `gradlew.bat --version`; resolved SDK `adb version`; `Get-GeckoRelease.ps1` | automated PASS — JBR 25.0.3, Gradle 9.6.1, ADB 37.0.1; pinned/latest Gecko 158.0.20261007201254. Mozilla advisory index and AGP/Kotlin Compose compatibility docs reviewed; no version change |
| Baseline before source edits: `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — existing baseline up to date |
| Same Gradle command after changes | automated PASS — 32/32 units; lint 0 errors / 7 warnings / 2 hints; debug/test APKs built; app APK 211,116,336 bytes |
| Six Python patch scripts under `tools/patches/` (session-restore, session-restore-fixture, BUG-019, BUG-021, BUG-022, tabs-test-paint-readiness), run and rerun | automated PASS — verified applied/no-op states, diffs reviewed. Initial primary-patch ambiguous anchor refused before any writes, corrected; two new-test compile typos corrected before testing |
| `:app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — final 48/48, 0 failures/skips; 46 ordinary checks + two guarded process-death methods exercised separately by the harness |
| `python tools/fixtures/verify_shield_panel.py`, `verify_scriptlets.py`, `verify_tabs.py`, `verify_downloads.py`, `verify_session_restore.py`, each `--since-file logs/restore-full-start.txt` | device PASS (agent-observed) — all five audits PASS; blocked targets never arrived, allowed controls arrived; popup/new/restored tabs protected; background restore waits for selection; audible/muted autoplay fixture reports paused |
| `.\tools\fixtures\Test-SessionRestore.ps1` (selected USB target), after final source fixes | device PASS (agent-observed) — prepare/verify 1/1 each; background `am kill` removes main PID; 3 tabs/order/middle selection preserved; selected document once, first background document only after selection, third never; 0 media player/service. Original saved tabs recovered; cache backup removed |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved Mozilla endpoint, 0 unapproved; no fresh-profile wipe |
| Earlier failures retained | FAIL — first full run 45/46 (popup gesture missed; isolated rerun PASS, paint readiness strengthened as BUG-020); second 46/47 (initial selected about:blank, BUG-022). BUG-021 validator unit regression failed before fix. Final full suite/audits PASS after corrections |
| Final screenshots / cleanup | device PASS (agent-observed) — `logs/restore-final-page.png`, `restore-final-tabs.png`, `restore-final-new-tab.png` inspected; own fixture tab closed, one blank tab saved, no media service; ports 8711–8713 mappings removed |
| Owner everyday restore / further audible checks | NOT RUN — no owner confirmation received; existing media owner confirmation remains historical, unchanged |

Downloads milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| `python tools/patches/downloads.py`, `BUG-018-download-keeps-address.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors (9 known; NewApi/BidiSpoofing/autoboxing found on the new code and fixed); units 28/28 (new `DownloadNamesTest`); APK 211,116,336 bytes |
| `connectedDebugAndroidTest … class=…DownloadsTest` + `python tools\fixtures\verify_downloads.py --since-file logs\downloads-start.txt` | device PASS (agent-observed) — 7/7 (confirm → exact bytes saved; `.apk` flagged, saved, app stays resumed; prompt Cancel saves nothing; cancel midway leaves no partial file; hostile name cleaned; BUG-018; blocked path); audit: every download requested exactly once, blocked one never arrived |
| Full `connectedDebugAndroidTest` + panel/scriptlet/tabs/downloads audits | device PASS (agent-observed) — 38/38; all four audits PASS; 0 test files left in Download |
| `Watch-UidSockets.ps1 … -Seconds 30` | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| Prompt and status screenshots | device PASS (agent-observed) — `logs\download-prompt-apk.png` (name, size, site, app-file warning), `logs\download-done.png` ("Saved to Download: report.txt", fresh tab back to New Tab) |
| Physical Cancel tap on the prompt, 3 repeats | device PASS (agent-observed) — nothing saved. One earlier `tool.apk` save at 18:42:00 matched no agent tap (owner asked); the file was deleted |
| `report.txt` visible in the Files app (left in Download for the owner) | owner-confirmed: PENDING |

Tabs + bookmarks milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| `python tools/patches/tabs.py`, `bookmarks.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors (9 known); units 23/23 (new `BookmarkRulesTest`) |
| `connectedDebugAndroidTest … class=…TabsTest` + `python tools\fixtures\verify_tabs.py --since-file logs\tabs-start.txt` | device PASS (agent-observed) — 4/4; audit 23/23 runs: 0 ad/track arrivals, allowed content arrived, one document request each (no reload on switch); window.open tab protected |
| `.\tools\spike\Get-AppPss.ps1` around a 20-tab churn | measured — 653 → 667 MB PSS, 5 app processes both times (bounded) |
| `connectedDebugAndroidTest … class=…BookmarksTest` | device PASS (agent-observed) — 3/3 (UI flow on the real store with its own fixture bookmark; persistence/refusal; unreadable kept + newer read-only) |
| Full suite first runs | FAIL (test harness) — run A: 6 tests could not launch the activity (all at the start; owner: the phone had gone to the lock screen by accident; reruns 4/4, 3/3, 3/3 PASS); run B: `MediaPlaybackTest` asserted notification removal before the system's async cancel → test now waits ≤5 s; 3/3 reruns PASS |
| Final full `connectedDebugAndroidTest` + panel/scriptlet/tabs audits | device PASS (agent-observed) — 31/31; all audits PASS |
| `Watch-UidSockets.ps1 … -Seconds 30` | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| Screenshots: tab button + switcher; ☆ row + manager | device PASS (agent-observed) — `logs\tabs-*.png`, `logs\bookmarks-*.png`; fixture bookmark removed afterwards (store `{"version":1,"bookmarks":[]}`) |
| Everyday tabs/bookmarks use | owner-confirmed PASS (2026-10-12) — "Both bookmarks and tabs work" |

BUG-017 milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| Before fix: fixture `/fullscreen.html` tap | FAIL observed — chrome visible, block drawn low (`logs\bug017-before.png`); page reported `h=100` anyway |
| `python tools/patches/BUG-017-fullscreen-fixture.py`, `BUG-017-fullscreen.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors (9 known) |
| `connectedDebugAndroidTest … class=com.voidhorizon.browser.FullscreenTest` | device PASS (agent-observed) — 1/1: >98 % window coverage from y=0, chrome gone; Back exits, same URL |
| Real YouTube fullscreen + Back | device PASS (agent-observed) — 2424×1080 landscape video-only capture; portrait + chrome after Back; playback continued; stopped (0 players) |
| Full `connectedDebugAndroidTest` + panel + scriptlet audits | device PASS (agent-observed) — 24/24; audits PASS |
| Fullscreen look and rotation in everyday use | owner-confirmed: PENDING |

BUG-016 owner check (2026-10-12): owner-confirmed PASS — background play; media
card and lock-screen pause/stop, "it's silence for sure". Not confirmed:
headphone/Bluetooth disconnect pause; swipe-away stop.

BUG-016 milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| Before fix: YouTube play → Home, `dumpsys audio` / `dumpsys activity processes` | FAIL observed — our stream stopped by +3 s; process alive (cached) |
| Before fix: fixture `/media-bg.html` → Home 2 min | FAIL observed — page kept playing (`vis=hidden paused=false`), all 7 processes `isFrozen=true` by +90 s |
| `python tools/patches/BUG-016-media-fixture.py`, `BUG-016-background-media.py`, `BUG-016-fault-test-media.py` (run, rerun) | automated PASS — applied, then "Already applied" |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors (9 known; `NotificationPermission` suppressed on the media notification only, documented exemption); APK 211,102,286 bytes |
| `connectedDebugAndroidTest … class=com.voidhorizon.browser.MediaPlaybackTest` | device PASS (agent-observed) — 1/1: tap → playing + FGS + notification; Stop → released, page paused |
| Fixture tone → Home 150 s | device PASS (agent-observed) — 0 frozen processes, FGS on, stream started throughout |
| `adb shell cmd media_session dispatch pause / play / stop` in background | device PASS (agent-observed) — page paused / resumed / paused; FGS and notification gone after stop; no resume on return |
| YouTube (signed in) play → Home 60 s, then media STOP | device PASS (agent-observed) — stream started at +4/+20/+40/+60 s; media card with title/channel/pause while app notifications "Off"; stop released all |
| `adb shell am kill com.voidhorizon.browser.debug` (backgrounded) → reopen | device PASS (agent-observed) — 0 players, no FGS (no autoplay) |
| Full `connectedDebugAndroidTest` + panel + scriptlet audits | device PASS (agent-observed) — 23/23; audits PASS |
| `Watch-UidSockets.ps1 … -Seconds 30` | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| Audible background play with Home and **screen off**; lock-screen/notification pause & stop; headphones unplug | owner-confirmed: PENDING |

BUG-005 milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| `.\tools\shield\update-ubo.ps1` (pinned `c18718a…` = ghostery/adblocker v2.20.1) | automated PASS — 11 files, hashes in `lists/ubo/SOURCES.json` |
| `python tools/patches/BUG-005-youtube-scriptlets.py` (run, rerun) | automated PASS — applied, then "Already applied" (also after test/fixture follow-ups) |
| `npm run build`; `npm test` in `tools/shield`; rebuild hash compare | automated PASS — 39-rule subset; 17 engine + 6 policy checks; rebuild byte-identical |
| `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS — lint 0 errors (9 known); units 21/21; APK 211,100,150 bytes |
| `connectedDebugAndroidTest … -Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ScriptletTest`, first run | FAIL (test bug) — 2/2 read the previous page's title; the server log already showed correct results. Fixture title now names its run |
| Same, rerun + `python tools\fixtures\verify_scriptlets.py --since-file logs\scriptlet-start.txt` | device PASS (agent-observed) — 2/2; On / private / back-On: ad fields removed, video kept; Off: untouched |
| Full `connectedDebugAndroidTest` (leaveApksInstalledAfterRun) + `verify_shield_panel.py` + `verify_scriptlets.py` | device PASS (agent-observed) — 22/22; panel audit PASS; scriptlet audit 4/4 PASS |
| Real YouTube, signed out, `m.youtube.com`, two monetized music videos, play pressed | device PASS (agent-observed) — straight to content, no Sponsored overlay, 2/2 (`logs\bug005-yt*-play-*.png`). Encouraging, not proof |
| Leaving the video page | device PASS (agent-observed) — 0 started audio players afterwards |
| `$env:ANDROID_SERIAL=…; .\tools\spike\Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved endpoint, 0 unapproved |
| Pre-roll gone on owner's own videos; audible play/stop | owner-confirmed: PENDING |
| Background playback | FAIL (owner report) — BUG-016 Open |

BUG-014/015 milestone (2026-10-12, Claude Code):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1` | automated PASS — pinned = latest 158.0.20261007201254 |
| Baseline before edits: `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` | automated PASS (up to date) |
| `python tools/patches/BUG-015-load-error-notice.py`, `…/BUG-014-address-select-all-on-tap.py`, each run twice | automated PASS — applied, then "Already applied"; diff reviewed |
| Same Gradle command after the fix | automated PASS — lint 0 errors (same 7 warnings/2 hints); units 21/21 (4 new `LoadFailureTest`); APK 211,042,214 bytes |
| `.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"` (fixture servers + reverse 8711–8713) | device PASS (agent-observed) — 20/20, incl. `bug014TapSelectsTheWholeAddress`, `bug015RefusedConnectionShowsRetryNoticeAndRetryRequestsAgain` |
| `python tools\fixtures\verify_shield_panel.py --since-file logs\bug014-015-suite-start.txt` | device PASS (agent-observed) — On/other/back-on/private/SPA 0 ad/track arrivals; Off 3; controls arrived |
| Before fix, by hand: tap URL-filled bar | FAIL observed — caret at tap point, typed text spliced (`logs\bug014-tap.png`) |
| Before fix: `nonexistent-host.invalid`, `expired.badssl.com` | FAIL observed — blank white page (`logs\bug015-dns.png`, `bug015-cert.png`) |
| After fix, by hand: tap bar → whole URL selected; DNS-failure and expired-cert notices | device PASS (agent-observed) — `logs\bug014-after-tap.png`, `bug015-after-dns.png`, `bug015-after-cert.png` |
| HTTPS-only error on the phone | NOT RUN — `neverssl.com` now redirects to an HTTPS host; mapping unit-tested only |
| BUG-005 YouTube watch-page ad observation | NOT RUN — phone locked mid-test; signed-out `m.youtube.com` home loaded with Shield on |
| Self-traffic socket check, media/Audio is King | NOT RUN this milestone — no engine, Shield or media change |

Previous Shield panel milestone (2026-10-12, Codex):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1`; Java/wrapper | automated PASS — pinned/latest Gecko 158.0.20261007201254; JBR 25.0.3; Gradle 9.6.1 unchanged |
| `.\gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — lint 0 errors/7 warnings/2 hints; units 17/17; APK 211,038,410 bytes |
| `npm test` in `tools/shield` | automated PASS — 11 filter + 5 site-policy checks (16 total) |
| `npm run build`; compare all six asset SHA-256 hashes | automated PASS — deterministic; filter binaries/list metadata unchanged |
| `.\gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — final 18/18, 0 skipped, incl. normal startup, exact `.com` PSL and SPA cases |
| Same command plus `-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.ShieldStartupFailureTest -Pandroid.testInstrumentationRunnerArguments.vhControlFault=true` | device PASS (agent-observed) — isolated fault 1/1; 0 fixture arrivals before explicit choice, all three targets plus allowed image after choice |
| `python tools/fixtures/verify_shield_startup.py --since-file logs/fault-start.txt --stage waiting` then `--stage continued` | device PASS (agent-observed) — server audit PASS at both checkpoints; README describes the cache-marker coordination |
| `python tools/fixtures/verify_shield_panel.py --since-file logs/panel-final-start.txt` | device PASS (agent-observed) — On, other IP site, private, On restored, SPA: 0 target arrivals; Off: all 3 target types arrived; allowed control arrived in every case |
| Manual panel → Off → app restart → On restored | device PASS (agent-observed) — persistence, 0/3/0 target arrivals, hidden/visible/hidden cosmetics; fixture protection restored |
| Panel screenshot at current font scale | device PASS (agent-observed) — readable scrolling sheet, actual list versions; local `logs/shield-panel.png` |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — 1 approved Mozilla endpoint, 0 unapproved; no fresh-profile wipe/rerun |
| Earlier failures/attempts | Retained: missing content permission → 3 panel timeouts; binding/count ordering hardened; exact-count=3 assumption failed on new-ID retries. BUG-013 JUnit assumption appeared as a failure despite Gradle exit 0; replaced with normal/fault variants. Final suite/XML 18/18; isolated fault 1/1. Test compile typo corrected. Asset rebuild initially denied helper spawn by sandbox; approved local rebuild deterministic |
| Media audibility/background, full private storage isolation, BFCache/renderer death | NOT RUN; only explicit session replacement and synthetic private exception boundary tested |

Previous search milestone (2026-10-12):

| Check | Result |
| --- | --- |
| `Get-GeckoRelease.ps1`; JBR `java -version`; `gradlew.bat --version` | automated PASS — pinned/latest Gecko 158.0.20261007201254; JDK 25.0.3; Gradle 9.6.1 |
| `gradlew.bat :app:lintDebug :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest --console=plain` | automated PASS — lint 0 errors/5 warnings/2 hints; units 17/17; debug APK 211,030,308 bytes |
| `gradlew.bat :app:connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true --console=plain` | device PASS (agent-observed) — final 12/12 incl. submit-only search, disabled mode, settings persistence, BUG-006 and BUG-007 |
| Initial instrumentation attempt | 10/11: test raced prior DuckDuckGo redirect; test isolated with stable fixture; rerun 11/11, final 12/12 after BUG-007 test |
| DuckDuckGo through address bar Go | device PASS (agent-observed) — actual result page loaded; local `logs/duckduckgo-results.png` |
| `python tools/patches/duckduckgo-search.py`, `python tools/patches/search-network-marker-hardening.py` | automated PASS — applied then repeated verified no-op; diff reviewed |
| `npm test` in `tools/shield` | automated PASS — 11/11 shipped-engine checks |
| `Invoke-AppCase.ps1 -Case cold -Run ddgcold1`, `-Case engine -Run ddgengine1` | device PASS (agent-observed) — 0 LEAKs, all allowed controls arrived; exception arrived, cosmetic report hidden |
| `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 30` | device PASS (agent-observed) — one approved Mozilla endpoint, 0 unapproved; no fresh-profile run/data wipe |
| Audio/background/YouTube playback, rotation/split screen | NOT RUN this session; media architecture unchanged |

Previous Shield milestone evidence (retained, not upgraded or all rerun):

| Check | Result |
| --- | --- |
| `npm test` (tools/shield, against shipped engine.bin) | automated PASS — 11/11 |
| Shield build deterministic (rebuild → identical hashes) | automated PASS |
| `lintDebug` / `testDebugUnitTest` / `assembleDebug` | automated PASS — 0 lint errors; unit 14/14 |
| `connectedDebugAndroidTest` (touch mode and verified non-touch mode) | device PASS — 8/8 each |
| Shield suite via the app (`appeng3`–`appeng8`: cold, redirect, redirect-nav, ws, sw, media) | device PASS — 0 LEAKs, allowed requests arrived |
| `@@` exception + cosmetic `.ad-banner` hidden (`appeng2`) | device PASS |
| Self-traffic with the engine (`Watch-UidSockets.ps1`, 60 s) | device PASS — approved host only |
| App fresh-profile first launch (120 s) | device PASS with note — approved hosts + system DNS (GAP-GK-6) |
| Cold start → Shield READY | measured — 1.35–1.42 s after process start; activity 0.60–0.66 s |
| Memory, cold page loaded | measured — ~906 MB PSS across 7 app processes (high; Phase 3 performance work) |
| Real-world sites by hand (news site, video site) | NOT RUN — owner check welcome |
| Audio is King / rotation / split screen | NOT RUN |

## 5. Bugs

- **2026-12-25 evening:** BUG-123, BUG-124 and BUG-125 Verified/Closed. Open: none. Next free **BUG-126**.

- **2026-12-25 later:** **BUG-125** Fixed — awaiting verification (owner); engine cause, present since at least 159.0.1.
  BUG-123 Fixed — awaiting verification (`872ee24`). Open: **BUG-124** (low). Next free **BUG-126**.

- **2026-12-25:** BUG-122 Verified/Closed (`846227f`). BUG-123 Fixed — awaiting verification. **BUG-125** (medium) Open:
  background media sometimes ends without the engine reporting it. **BUG-124** (low) Open: date picker cut off in
  landscape. Next free **BUG-126**.

- **2026-12-15:** no new bug. Open: none. Next free **BUG-119**. Upstream: Mozilla Bug 2102464 (BUG-115) not
  re-checked on 162.0.1.

- **2026-12-05 later:** BUG-117 (low, test tooling: print test vs. older spooler jobs) Verified/Closed, fix
  `beed352`. Open: none. Next free **BUG-118**.

- **2026-12-05:** no new bug. Open: none. Next free **BUG-117**.

- **2026-12-02:** BUG-114, BUG-115 (app workaround; engine bug upstream, draft `docs/UPSTREAM-BUG-115.md`) and
  BUG-116 **Verified/Closed** (owner). Open: none. Next free **BUG-117**.

- **2026-12-01 night:** BUG-111 and BUG-113 **Verified/Closed** (owner: "All a pass" on daily 0.1.14). BUG-114,
  BUG-115 and new **BUG-116** Fixed — awaiting verification (device PASS). BUG-115 residuals documented (private
  `.onion`/`.i2p` window before Shield is active, private `ws:`, private tab limit). Open: none. Next free
  **BUG-117**.

- **2026-12-01 final:** BUG-113 **Fixed — awaiting verification** (`9e2a02a`; owner real-site check). New
  **BUG-114** (blank pop-up `window.open('')` refused by `NavigationPolicy`; low, older behaviour) and **BUG-115**
  (high, engine: a refused new window in a private tab keeps the private session alive until the app restarts;
  worked around for Shield's pop-up refusals; still affects private pages' windows to app links, `.onion`/`.i2p`
  and blank addresses; upstream report not filed). Next free **BUG-116**.

- **2026-12-01 evening:** new **BUG-111** (no uBlock filters / scriptlets only on YouTube / `#?#` dropped) Fixed —
  awaiting verification (owner real-site check); **BUG-112** (another list hid a damaged EasyList update; caught
  before commit) Verified/Closed; **BUG-113** (`$popup` dropped) Open. Next free **BUG-114**.

- **2026-12-01:** new **BUG-110** (router / local-network pages, error 195), fixed in `29288bc`,
  Verified/Closed. Open: none. Next free **BUG-111**. The daily 0.1.13 still has it until rebuilt.

- **2026-11-26 later:** new **BUG-109** (mobile `m.` sites not suggested/completed), fixed in `d9ecac3`,
  Fixed — awaiting verification. Next free **BUG-110**.

- **2026-11-26:** no new bug from inline completion. Open: none. Next free **BUG-109**.

- **2026-11-24:** no new bug from the GeckoView 161 bump or 0.1.12. Open: none. Next free **BUG-109**.

- **2026-11-19 later:** BUG-108 Verified/Closed (`9e7a20d`). Open: none. Next free **BUG-109**.

- **2026-11-19:** new **BUG-108** Open (low, test tooling): an interrupted phone run leaves its fixture
  visits in the debug history, and `HttpExceptionTest` fails on them in the next run. Proposed fix in the
  tracker. Next free **BUG-109**.

- **2026-11-10:** no new bug from the debug rename or the GeckoView 160 bump. The captive-portal pref move
  is an upstream relocation, not a defect. Open: none. Next free **BUG-108**.

- **2026-11-05:** BUG-077 Verified/Closed (`0fcc7b6`). Open: none. Next free **BUG-108**.

- **2026-11-04 final:** BUG-105 (`392e019`), BUG-106 (`9173a43`) and BUG-107 (`a2a7c85`) Verified/Closed;
  all three and BUG-104 are in daily 0.1.9. BUG-077 Open. Next free **BUG-108**.

- **2026-11-04 night (superseded above):** BUG-105 Verified/Closed in debug (`392e019`), still in the
  daily app until a rebuild. BUG-106 Fixed — awaiting verification (`9173a43`). Next free BUG-107.

- **2026-11-04 (superseded above):** BUG-105 Investigating (candidate targets confirmed site inactivity
  mechanism; owner's actual live cause not established). BUG-077 remains Open.
  Next free BUG-106. Do not mark this owner report closed from the accelerated model.

- **2026-11-03 close:** BUG-104 Verified/Closed (`913c484`), reaching the daily app at the next rebuild.
  Open: BUG-077 only. Next free **BUG-105**. Unexplained, logged in BUG-104: one `storage.local` console
  error at 0.1.8's first launch, with no observed effect.

- **2026-11-03 final (superseded):** new **BUG-104** Open (medium): an app update changing Shield's composition
  leaves old bundled lists active until the next scheduled check. BUG-077 Open. Next free **BUG-105**.

- **2026-11-03 (earlier):** BUG-103 (pref check read the wrong tag for dot releases) fixed in `eed5abe`,
  Verified/Closed, host-only tool. BUG-077 remains Open. Next free **BUG-104**.

- **Daily 0.1.7:** no new defect discovered. BUG-077 remains Open; preflight/canary/basic
  launch do not close its UI-smoke failure. Next free BUG-103.

- **Final:** BUG-098/099/100 fixed in `e77904c`, BUG-101/102 in `15556e9`, all
  Verified/Closed with final full phone evidence. BUG-101's original timeout trigger
  remains partly unattributed; no product layout fix claimed. BUG-077 remains Open,
  next free BUG-103.

- **2026-11-01 Slice 12:** BUG-098 reload assertions, BUG-099 native text-zoom mode,
  BUG-100 pixel-helper synchronization fixed with focused 4/4 + audit; full gate pending.
  BUG-101/102 accessibility fixture synchronization fixed with focused 8/8 + audit;
  full gate pending. BUG-077 remains open; next free BUG-103.

- **2026-10-31 Codex:** BUG-094 (`e7bafa6`), BUG-095 PDF status and
  BUG-097 attachment handling (`df7a8de`) Verified/Closed with full phone evidence. BUG-096
  release-audit integration Verified/Closed (host/tooling). Next free BUG-098; BUG-077 open.

- **2026-10-31 late evening (Slice 10b):** new **BUG-094** (Open, low, test tooling): the
  `youtube_controls` audit missed the `playing` report of the run whose test closes the tab
  right after playback starts (fixture reports via `new Image().src`). Tests 244/244 passed;
  focused rerun passed. Proposed fix in the tracker, not applied. Open: BUG-077, BUG-094.
  Next free **BUG-095**. The uAssets switch (`9ba2c65`) removed the Ghostery-mirror lag below.

- **2026-10-31 evening:** no new tracked bug. The canary whitelist drop was found and fixed
  before the commit, in this session's own uncommitted Y1 work (a test-development failure, like
  Slice 7a's). Open: BUG-077 (release UI-smoke tooling). Next free **BUG-094**. Upstream limit:
  the Ghostery mirror's uBO assets lag uAssets, so newer YouTube fixes wait for a Ghostery release.

- **2026-10-31 afternoon:** no new bug from the Codex review or Slice 10a. Open: BUG-077
  (release UI-smoke tooling). Next free **BUG-094**.

- **2026-10-31 current:** BUG-092 and BUG-093 Verified/Closed in test tooling after the
  full Bold-text gate. BUG-077 remains Open (release UI-smoke tooling). Next free
  **BUG-094**. No new product defect established; historical width trigger unconfirmed.

- **2026-10-30 night:** BUG-091 Verified/Closed (`8fe9a0a`, full run). New **BUG-092**
  (medium, Open): with system Bold text the BUG-042/043 layout checks fail, and the suite
  cascades through a leftover private tab. Reproduced without Slice 8; not caused by it.
  Open: BUG-077, BUG-092. Next free **BUG-093**.

- **2026-10-30 evening:** new **BUG-091** (low, Open), found in the review of Codex's
  `7e39958`. If a run is killed, the bookmark test guard leaves the debug profile's bookmarks
  deleted, with the only copy in purgeable `cacheDir`. A later run would also discard
  bookmarks added in the meantime. Slice 9 added no bug. Open: BUG-077, BUG-091. Next free
  **BUG-092**.

- **2026-10-30 midday:** no new bug in Slice 6a or the 0.1.6 build. BUG-077 Open (low).
  Next free **BUG-087**.

- **2026-10-30 Slice 5:** no new bug from the Codex 7c review or from Slice 5. BUG-077 still
  Open (low). Next free **BUG-087**.

- **2026-10-30 Slice 7c:** BUG-084 bundled-engine identity and BUG-085 test baseline
  fixed in `b5cabe5`; BUG-086 test observation fixed in `22220bb`. All three
  Verified/Closed with final full3 201/201, 21/21 audits, restart 1/1 + audit.
  BUG-077 remains Open (low, release UI smoke tooling).
  Next free **BUG-087**. No claimed sensory acceptance.

- **2026-10-29 late night:** BUG-082 and BUG-083 Verified/Closed (device), fixed in
  `5228da3`; both were in 0.1.4 and are fixed in 0.1.5. Open: BUG-077 (low, tooling).
  Next free **BUG-084**.

- **2026-10-29 night:** review of Codex `7384720`/`eff5cae`/`757968b` found no defect;
  Slice 7a's pre-commit ReferenceError is a test-development failure (§4), not a tracked
  bug. Open: BUG-077 (low, release UI smoke tooling). Next free **BUG-082**.

- **Slice 4:** no new confirmed product defect; BUG-077 remains Open, next free BUG-082.
  Test implementation errors and the early readiness/audit race are documented in §4.

- **2026-10-29 Codex review:** BUG-081 fixed in `eff5cae`, Verified/Closed with host
  failure-path regressions and both fixture phone audits. BUG-080 Verified/Closed for
  the sampling mitigation after a second clean full run; peak/retention uncertainty
  remains explicit. BUG-077 remains Open. Next free BUG-082.

- **2026-10-29 afternoon:** BUG-079 Verified/Closed (`878a4db`). **BUG-080 Fixed — awaiting
  verification**: close it after one more clean full run. **BUG-077 Open** (low, tooling). No
  product bug open. **Next free ID: BUG-081.**

- **2026-10-29:** **BUG-078 Verified/Closed.** It has device PASS, plus owner-confirmed PASS
  for a real upload through the Android picker and a real-site dropdown. **BUG-077 Open**
  (low, tooling). **Next free ID: BUG-079.**

- **2026-10-27 night:** **BUG-077 Open** (low, tooling: release UI smoke assumes a New Tab
  remains). No product bug open. **Next free ID: BUG-078.**

- **2026-10-27 evening:** **no open bugs.** BUG-073..076 Verified/Closed (`972530c`).
  New gaps **GAP-GK-10** (Gecko 159 user-disabled the built-in after the update; re-check
  on every bump by installing over a previous-engine profile) and **GAP-SH-1** (Ghostery
  2.20.1 drops uBO `$method` rules). **Next free ID: BUG-077.**

- **2026-10-25 evening:** **no open bugs.** BUG-035 and BUG-045 Verified/Closed with
  device evidence (`2878aa3`). New engine gap **GAP-GK-9** (one-off Fission frame stall on
  the previous engine; not reproduced in 331 probe loads). **Next free ID: BUG-073.**

- **2026-10-25:** BUG-005 Verified/Closed by owner; BUG-072 Verified/Closed with
  scoped host/phone evidence. BUG-069/070/071 remain closed. Only BUG-035 and
  BUG-045 remain Investigating: no recurrence in full or targeted runs; no proven
  product root cause. Next free **BUG-073**. Engine gaps remain as documented.

- **2026-10-23:** BUG-062..068 fixed and verified with scoped host/phone evidence.
  BUG-023/029 now verified for actual notification identity/media-controller seek
  positions; no audible-output or OEM-styling claim. BUG-035/045 remain historical
  non-reproducing test investigations, not known product failures. BUG-005 live
  YouTube behavior still needs real-use observation. Next free **BUG-069**.

- **2026-10-19 audit:** BUG-060 (host release tooling) and BUG-061 (test tooling port
  conflict) Verified/Closed. No open product bug found in Codex's app changes. Next free
  **BUG-062**.

- **Npm upstream acquisition:** no new product defect; host-tooling BUG-059 fixed
  and Verified/Closed with synthetic before/after evidence. Next free **BUG-060**.
  Generated-output correspondence, original build-tool closure, Maven/Gecko
  sources and owner distribution/signing decisions remain release gaps.

- **Source/provenance slice:** BUG-058 Verified/Closed (documentation tally;
  automated evidence, no app defect). Next free **BUG-059**. No new product bug.
  Signing, source-offer/Play-services decisions and source acquisition remain gaps.

- **Landscape:** BUG-056 Verified/Closed (20/20 phone tests, two audits and reviewed
  screenshots). BUG-057 is a
  separate fullscreen-fixture input-readiness defect, Verified/Closed (phone 1/1).
  Next free **BUG-058**. Test corrections are separate from application verification;
  BUG-045 remains Investigating with a stronger replacement-tree readiness check.

- **2026-10-18 source-bundle slice:** no new product bug; next free **BUG-056**.
  Missing original upstream/Maven sources and source-offer decisions remain
  explicit release-preparation gaps, not fabricated verification failures or fixes.

- **2026-10-18:** BUG-054 and BUG-055 Verified/Closed (130/130 + 15 audits,
  focused and screenshot evidence). **Next free ID: BUG-056.** BUG-035/045 remain
  Investigating (tooling); BUG-005/023/029 owner-only confirmations remain as recorded.

- **2026-10-15 night (Claude Code):** **BUG-052** and **BUG-053** Verified/Closed (device).
  **Next free ID: BUG-054.** BUG-035/045 Investigating (tooling; no recurrence in two full runs);
  BUG-005/023/029 await owner checks. GAP-GK-1..8 unchanged.

- **2026-10-15 afternoon (Claude Code):** **BUG-052** Fixed — awaiting verification
  (`b785292`; focused phone tests PASS, full suite pending). **Next free ID: BUG-053.**
  BUG-035/045 Investigating (tooling); BUG-005/023/029 await owner checks.

- **2026-10-15 HTTP implementation:** BUG-050 (cross-mode HTTP consent) and BUG-051
  (warning/location/title races) **Verified/Closed** after final 122/122 + 14 audits
  and restart 1/1; fixing commit **`11d77db`**. Next free **BUG-052**.
  GAP-GK-7 remains the engine/API limitation
  with normal-only guarded scope; GAP-GK-8 helper disabled and zero-probe verified.
  BUG-035/045 tooling investigations and BUG-005/023/029 owner checks remain open;
  no recurrence of the two tooling flakes in the final full suite.

- **2026-10-15 HTTP audit:** no new app defect confirmed; added upstream API gap
  **GAP-GK-7** and conditional HTTP-probe finding **GAP-GK-8** (source only,
  runtime NOT RUN). Next free **BUG-050**, BUG-049 stays Verified/Closed.

- **2026-10-15 BUG-049:** Verified/Closed (25/25 automated failure paths plus
  successful phone restore/hash checks). No additional defect found. BUG-035/045
  remain Investigating; BUG-005/023/029 await owner checks. Next free **BUG-050**.

- **2026-10-15 Codex catch-up:** new **BUG-049 Open**, high test-tooling/profile
  safety, isolated mock reproduction. No new runtime browser defect confirmed.
  BUG-035/045 Investigating; BUG-005/023/029 owner verification pending.
  **Next free ID: BUG-050.**

- **2026-10-15 Claude Code:** BUG-047 (medium, privacy) found in the audit and Verified/Closed
  (device, `fd3b609`); BUG-048 (low, test tooling) Verified/Closed (`fe17fcf`). No
  Codex-introduced defect found. BUG-045 and BUG-035 remain Investigating (did not recur in this
  session's two full runs). **Next free ID: BUG-049.**
  Performance finding, not a bug: one Gecko content process (~100 MB) per open tab.

- **2026-10-15 accessibility:** BUG-042/043 product fixes and BUG-044/046 test fixes
  Verified/Closed (device). BUG-045 Investigating (test root readiness; mitigation
  passes focused and final 114/114 runs, cause unknown). BUG-035 remains
  Investigating. **Next free ID: BUG-047.**

- **2026-10-14 — Codex downloads list:** BUG-038/039/040/041 Verified/Closed with
  final 108/108 phone evidence. **Next free ID BUG-042.** BUG-035 remains Investigating;
  older BUG-005/023/029 sensory checks and engine gaps unchanged.

- **2026-10-14 late night:** BUG-037 (tooling) Verified/Closed (`f2d751d`). BUG-035 still
  Investigating (not seen in this session's full runs). **Next free ID: BUG-038.**

- **2026-10-14 night:** BUG-036 Verified/Closed (`656aebc`). BUG-035 still Investigating
  (did not recur in the two full runs). **Next free ID: BUG-037.** Upstream note (not a bug):
  GeckoView's `setPermission(VALUE_PROMPT)` stores a prompt record instead of unsetting.

- **Codex continuation:** BUG-032/033/034 Verified/Closed with device regression
  evidence; BUG-035 Investigating, test-ready timeout with product cause unknown.
  Next free ID **BUG-036**.
  Older open sensory/owner checks remain below; no result was upgraded.

- **2026-10-14:** BUG-031 (test tooling, medium) Verified/Closed (`798af1b`, live rerun caught easylist.to).
  No new product bug found or reported. **Next free ID: BUG-032.**
  Still awaiting owner checks: BUG-005, BUG-023, BUG-029. GAP-GK-1..6 unchanged.

- **Previous (2026-10-13):** BUG-030 Verified/Closed (`a100041`, recovery lifecycle; simulated
  crash callback on phone). No new open product bug. **Next free ID: BUG-031**.
  BUG-005/023/029 owner checks and GAP-GK-6 remain as below (historical counter superseded).

- **Open:** none Investigating. **Fixed — awaiting verification:** BUG-029 (`b902076`,
  owner double-tap check), BUG-023 (`f1f4720`, glyph look), BUG-005 (`c681f75`).
  **Closed today:** BUG-024, BUG-026 (owner-confirmed); BUG-025, BUG-027, BUG-028 (device).
  Closed: BUG-001 … BUG-004, BUG-006/007 (`4b75f29`), BUG-008 … BUG-012 (`4c7d5d2`),
  BUG-013 (`2d711c1`), BUG-014/015 (`78565f9`), BUG-016 (`3140bc9`) and BUG-017
  (`5cea647`), both owner-confirmed; BUG-018 (`12bd958`, device-verified).
  Current milestone: BUG-019/022 (`54ca204`), BUG-021 (`4cf0d9e`) and BUG-020
  (`f1df08a`, test tooling) Verified/Closed. **Next free ID:** `BUG-030`.
- **Engine gaps:** GAP-GK-1..6 (GAP-GK-6 new) — see Bug Tracker.

## 6. Blocked on owner

- **2026-12-26 later:** the 0.1.20 checks below are answered (PASS). Open: what to do next.

- **2026-12-26:** daily 0.1.20 on both phones: tabs and bookmarks still there, a YouTube playlist going on by itself in the
  background, Share opening the share sheet. The install request below is done.

- **2026-12-25 night:** go-ahead to install 0.1.20 over 0.1.19 on the Pixel 9a, then on the Pixel 10. Merge, push and build
  are done, so the request below is answered.

- **2026-12-25 evening:** merge this branch into `main` (and push), and build signed daily **0.1.20** for both phones. The
  BUG-123 and BUG-125 checks below are answered.

- **2026-12-25 later:** in the debug app on the Pixel 9a, play YouTube with autoplay on, lock the phone, and let two or
  three videos follow each other; also check that Pause on the media card stays paused (BUG-125). The BUG-123 share
  check and the merge / daily 0.1.20 decision below are still open.

- **2026-12-25:** in the debug app on the Pixel 9a, share a YouTube video to an app you use and check that the link opens
  (BUG-123). Decide when to merge and build daily 0.1.20; the signed build is a human gate. The 2026-12-21 checks of
  0.1.19 on the Pixel 10 are not recorded as answered.

- **2026-12-21:** checks on daily **0.1.19** on the **Pixel 10**: tabs and bookmarks kept, usual sites, background
  playback. Answered: debug audio check and daily 0.1.19 on the Pixel 9a are owner-confirmed PASS; `main` includes the
  bump.

- **2026-12-16:** nothing pending. Daily 0.1.18 **owner-confirmed PASS** on both phones: Pixel 10 ("Pixel 10 all
  working well") and Pixel 9a ("9a also all working well"). That answers the 2026-12-15 entry below and replaces the
  unanswered 0.1.17 one. The signing-key backup is done; see §1.

- **2026-12-15 (answered 2026-12-16: owner-confirmed PASS):** on daily **0.1.18** (GeckoView 162.0.1): tabs and
  bookmarks still there; your usual sites; a private tab; background playback (Audio is King — Gecko media changed
  with the engine). The 2026-12-08 later entry below (0.1.17 checks) was never recorded as answered; 0.1.18
  supersedes it.

- **2026-12-08 later:** on daily **0.1.17** (GeckoView 162): tabs and bookmarks still there; your usual sites; a
  private tab; background playback (Audio is King — Gecko media changed with the engine). The entry below is
  answered ("go").

- **2026-12-08:** go to resume the phone gates for GeckoView 162 / 0.1.17 (Claude Code stopped the suite for low PC
  memory and must not restart it unasked): full phone suite + restart check, YouTube canary, fresh-profile
  self-traffic, then install 0.1.17 over the daily app. Closing other memory-heavy programs on the PC first helps.

- **2026-12-07 later:** answered: merged only; no daily rebuild until the next GeckoView update. Nothing is
  pending with the owner.

- **2026-12-07:** answered: the owner filed BUG-115 as **Mozilla Bug 2102464** and asked for the uBlock filter
  update next. Optional: uAssets refresh to `cb49a9e14a80` (YouTube rules unchanged). The
  2026-12-05 later entry below is answered (PASS).

- **2026-12-05 later:** on daily **0.1.16**: tabs and bookmarks still there; Print from a normal and a private
  tab (Save as PDF); your usual sites; background playback. Still open: the BUG-115 Mozilla report; optional
  uAssets refresh to `cb49a9e14a80` (YouTube rules unchanged). The earlier 2026-12-05 entry below is answered
  (PASS, private yes, merged, rebuilt).

- **2026-12-05:** (1) In the **debug** app, on a real page: long-press text, drag the handles, tap **Print**,
  choose **Save as PDF**. Does the preview show the selected text, and does the saved PDF open? Optionally
  print it on your network printer. (2) Should Print also be offered in private tabs? It is off there now,
  like other apps' text actions. (3) Merge `claude/print-selection` into `main`, and rebuild the daily app with
  it? (4) Still open from before: the BUG-115 Mozilla report. Optional: uAssets refresh to `cb49a9e14a80`
  (YouTube rules unchanged).

- **2026-12-02 later:** only the Mozilla report: the owner files `docs/UPSTREAM-BUG-115.md` and tells us (ideally
  with the bug number); then mark it filed. Items (1)–(2) of the entry below are answered: daily 0.1.15 PASS,
  merged.

- **2026-12-02:** (1) On daily **0.1.15**: tabs and bookmarks still there, your usual sites, a private tab,
  background playback. (2) Merge `claude/gecko-161-1130` (GeckoView 161.0.1 + 0.1.15) into `main`? (3) Filing
  `docs/UPSTREAM-BUG-115.md` with Mozilla stays your call. The "night" entry below is answered.

- **2026-12-01 night:** (1) In the **debug** app: a private tab with a site that opens app links or pop-ups;
  normal browsing with Shield 0.7.1. (2) Merge `claude/private-refusals` into `main`? (3) Rebuild the daily app
  (0.1.15) with it? (4) File `docs/UPSTREAM-BUG-115.md` at bugzilla.mozilla.org (your account) if you want it
  upstream. Items (1)–(4) of the "final" entry below are answered: "All a pass", merged, fixed, refreshed.

- **2026-12-01 final:** (1) On daily **0.1.14**: tabs and bookmarks still there; Appearance; your usual sites,
  including pop-ups that should still open (sign-in windows, links that open new tabs); background playback.
  (2) Merge `claude/shield-popup` (BUG-113 + 0.1.14 source) into `main`? (3) BUG-115: fix the remaining private
  refusals next (open-and-close instead of refuse), and file it upstream with Mozilla? (4) Still open: uAssets
  refresh (`f45385df3d73`) and Ghostery v2.20.3.

- **2026-12-01 late:** owner: "1. Light and system default works. 2. I'm happy! 3. Merge to main and then do the
  $popup rules next. Build the daily app last". Items (1), (3) and (4) of the entry below are answered; the
  real-site Shield check is still open.
- **2026-12-01 evening:** (1) ~~rerun the YouTube canary~~ done, 5/5 PASS. (2) In the debug app: try
  Appearance Light / System default, and browse your usual sites with Shield 0.6.0 (ads, anti-adblock walls,
  anything broken). (3) Confirm the new list-update host `ublockorigin.github.io` (requested with the uBlock
  filters ask; recorded as the owner's request). (4) Merge `claude/theme-and-shield` into `main` and a daily
  rebuild (signing gate) when you want it.

- **2026-12-01 later:** (1) merge `claude/router-lan-access` (BUG-110 + Paste and go) into `main`; (2) rebuild
  daily (signing gate; run the full phone suite and release gates first).

- **2026-12-01:** (1) merge `claude/router-lan-access` into `main` when the owner says so; (2) rebuild daily
  (signing gate) to bring BUG-110 to the release app, where Android will ask for Nearby devices again
  (separate app). Earlier open items below are unchanged.

- **2026-11-26 final:** (1)–(3) of the entry below are **done** (Gboard check, merge, daily rebuild). Owner
  checks on daily 0.1.13: inline completion in the daily app, tabs/bookmarks kept, sites and background
  playback as before. Still open, owner's call: uAssets refresh (`9d8bdc758097`) and Ghostery v2.20.3.
  Optional: owner-profile release acceptance.

- **2026-11-26:** (1) In **Void Horizon Debug**, type with Gboard into the address bar: a few letters of a
  site you visited (e.g. `yo`) should fill in the rest highlighted; Go opens it; Backspace removes the
  highlight; typing a different letter replaces it; also try swipe typing and a paste (neither completes).
  Report anything doubled or jumpy. Off switch: Tools → **Search: DuckDuckGo** → **Complete addresses as you type**.
  (2) Merge `claude/inline-autocomplete` into `main`? (3) Rebuild daily (0.1.13) with it? Signing gate.
  (4) Still open from 2026-11-24: uAssets refresh (now `9d8bdc758097`) and Ghostery v2.20.3.

- **2026-11-24:** (1)–(3) **Done:** tabs and bookmarks kept, YouTube, sites and background playback all
  owner-confirmed on 0.1.12; merged into `main`. (4) Still open, owner's call, as its own step: the uAssets
  `75d15d1703e9` YouTube rule refresh (+7/−6) and Ghostery v2.20.3. Optional: owner-profile release acceptance.

- **2026-11-19:** (1) Confirm the daily app still has your tabs and bookmarks after the update. The tab
  counter showed 1 tab, and agents can't read the release profile. (2) Owner checks on 0.1.11: YouTube
  playback and background next video, sites look right. (3) Done: merged into `main`. (4) Optional:
  owner-profile release acceptance.

- **2026-11-10:** glance at the home screen or app drawer and confirm the debug app reads "Void
  Horizon Debug" (the launcher may shorten a long name). Firefox 160: done in debug and in daily
  0.1.10. **Optional, needs the owner's yes:** release acceptance on the daily profile, which adds a
  `localhost:8721` fixture tab and History entry. Owner checks on 0.1.10: YouTube playback and the
  background next video, sites look right. Merge the branch into `main`. Optional:
  take uAssets `c9008387b70f` (YouTube subset −1 cosmetic rule) and Ghostery v2.20.3. These are rule
  changes and need the phone suite and canary first.

- **2026-11-05:** nothing blocks work. Optional for the owner: remove the `localhost:8721` fixture visit from
  the daily app's History.

- **2026-11-04 final:** nothing blocks work. Owner checks open on 0.1.9: the background next video on
  the release build; optional glance at the Shield panel's list dates; closing acceptance's
  `localhost:8721` tab and removing its History entry if wanted.

- **2026-11-04 night (done):** battery run on the clean debug build, owner-confirmed.

- **2026-11-04 (superseded above):** actual long-session YouTube reproduction/audible acceptance and
  any daily-app signed rebuild remain pending. AGENTS §8 reserves signing/release
  APK generation. Complete debug verification before presenting that concrete gate.
  Do not automatically lock the phone again; owner reported that behavior during tests.

- **2026-11-03 close:** nothing blocks work. A rebuild carrying BUG-104 needs the owner's request;
  Firefox 160, scheduled for 2026-11-06, is the natural release for it.

- **2026-11-03 final (superseded):** the three asks below are done.

- **2026-11-03, three asks (all answered "yes"):**
  1. **Rebuild the daily app?** The personal release stays on 0.1.7 with the old engine, exposed
     to CVE-2026-120572, until a rebuild. Release build/signing is an owner gate. Ask: "rebuild"
     gives 0.1.8 with the same key, installed over 0.1.7. Firefox 160 is scheduled for 2026-11-06
     (Mozilla product-details), so the owner may prefer to rebuild now and again then.
  2. **Rerun the canary.** Close heavy PC apps first. `-SkipBuild` avoids Gradle: the canary APK
     built this session is current. It is required before a release.
  3. **uAssets refresh?** Moved to `36fc9f83ebcf`, YouTube subset +5/-5. Recommendation: separate
     step with phone suite and canary, since the owner reports no ads or refusals today.

- **Daily 0.1.7 installed:** requested rebuild/install complete. Optional real-site,
  new-control, TalkBack and audible checks remain owner/manual. Owner-profile fixture
  acceptance and BUG-077 UI smoke were not run; preserve that boundary on follow-up.

- **2026-11-01 rebuild:** personal signing/build/install authorized by the current
  request. No repeat approval needed. Full fixture acceptance on the daily profile
  and sensory checks remain separate; rebuild alone does not authorize profile browsing.

- **Slice 12:** no implementation blocker. In the debug app, Tools → Page text & zoom:
  choose a comfortable size, try pinch zoom and Reset, and optionally check TalkBack/
  audible continuity. These manual checks are NOT RUN, separate from the completed
  automated/device gate. Daily app changes require a separately authorized personal release.

- **Slice 12:** no decision blocks implementation. Owner visual preference/TalkBack
  and audible continuity remain manual; automated playback is separate evidence.

- **2026-10-31 PDF:** inline preference settled: open in tab. Real-document selection,
  pinch zoom, TalkBack, unusual documents and audible continuity remain owner/manual
  checks, separate from this bounded debug slice. No release action requested.

- **2026-10-31 late evening — Slice 10b real picker round trip (debug app):** Downloads → turn
  on **Ask where to save each file**. On any site, start a download, tap **Download**, and
  Android's picker opens with the file name: save it somewhere (e.g. Documents) and check the
  file in Files. Repeat and tap Cancel in the picker: nothing should be saved. Optionally turn
  the switch off again (off is the default). Reaches the daily app only with a new personal
  release (a separate gate).
- **2026-10-31 late evening (debug app, signed in, optional):** the uBO YouTube rules now come
  from uAssets (49 rules, new player-request edits on www.youtube.com). Play a few usual videos
  on `m.youtube.com` with **Remove YouTube video ads** on and report any ad or refusal.
- ~~2026-10-31 evening on/off check~~ **done: owner-confirmed PASS** (no ad, no refusal, on and
  off). ~~uAssets choice~~ **done: approved**, implemented.

- **2026-10-31 afternoon (optional looks, debug app):**
  1. Long-press a picture on a site you use, tap **Copy image**, then paste it into another app
     (Messages, Keep …).
  2. Try **Download image** and check the file in Files → Downloads.
  3. In a private tab, copy an image, close the last private tab, and confirm the paste no
     longer works.

  Slice 10a reaches the daily app only with a new personal release (a separate gate). Slice
  10b "Ask where to save each file" (off by default, via the Android file picker) is next and
  needs no further decision.

- **2026-10-31 current:** no owner decision blocks this debug test work. The phone already
  has Bold text on; no settings change was requested or made. The older instruction to
  turn Bold text off for full runs is superseded by this follow-up. Daily-release
  generation/signing and real-site/TalkBack/sensory acceptance remain separate gates.

- **2026-10-30 night:**
  1. Text settings: turn Bold text back on (and pick your font size) if you use them. Until
     BUG-092 is fixed, a full phone run needs Bold text off.
  2. Optional look (debug app): Shield panel → Open request inspector on sites you use, then
     Reload page. Optionally try TalkBack on the rows.

  Slice 8 reaches the daily app only with a new personal release (a separate gate).

- **2026-10-30 evening (optional look, debug app):**
  1. Open Shield panel → Third-party cookies and try **Block all third-party cookies** on
     sites you use.
  2. Note anything that breaks, such as embedded sign-in, comments or payment checks.
  3. Turn it back off if you prefer.

  Slice 9 reaches the daily app only with a new personal release (a separate gate).

- **2026-10-30 Slice 6b:** no owner gate blocks the completed debug slice.
  Optional actual picker round trip: export a bookmark HTML file, then Import…,
  review the preview and cancel or save deliberately. No real owner import was
  automated. Daily release rebuild/signing remains a separate owner gate.
  Slice 9 requires the owner's third-party-cookie default before implementation.

- **2026-10-30 midday — 0.1.6 on the daily app (optional looks):** Bookmarks → New folder,
  move a bookmark with ✎, Export… to Downloads; type `you` in the address bar for
  suggestions; Search options → Bing; Shield panel → the list switches. Release acceptance
  on 0.1.6 is not run; on a yes:
  `python tools/release/release_acceptance.py --mode release --preflight logs/personal-release/preflight-0.1.6.json --release-profile-is-test-profile --output logs/personal-release/phone-0.1.6`
  (it opens and closes a fixture tab and leaves one `localhost` History visit).

- **2026-10-30 Slice 5 (optional owner look, debug app):** type the start of a site you
  visit (e.g. `you`) and check the rows; tap one; in a private tab no rows appear; Tools →
  Search options shows Bing and the suggestions switch. Decisions taken: suggestions on by
  default, Bing added. The personal release does not have Slice 5 or 7c until the next
  rebuild (same routine as 0.1.5).

- **Slice 7c (2026-10-30):** no owner gate blocks the completed debug slice.
  Real-site appearance/breakage, TalkBack and audible continuity are owner checks;
  fixture playback/state is agent-observed, not sensory acceptance. Personal
  release 0.1.5 remains installed and unchanged; no release rebuild/signing or
  release-profile UI automation was performed for this request.

- **2026-10-29 late night — owner looks on 0.1.5 (optional):** Shield panel → Protection
  level → Strict; browse a few everyday sites (cookie banners/pop-ups hidden? anything
  broken? Balanced or "Turn off for this site" fixes it). Release acceptance on the owner's
  profile was not run; ask before running it.
- ~~**2026-10-29 night — Slice 7b Strict decision.**~~ Approved and delivered. Ask: "Approve bundling Fanboy's
  Annoyance List (easylist.to, same host and dual GPL-3.0/CC BY-SA licence as EasyList)
  for an opt-in Strict mode, including its in-app updates from easylist.to? Or defer
  Strict and do only per-list on/off controls?" Evidence: `docs/SHIELD-STRICT.md`
  (+4,207 network / +44,703 cosmetic rules, +2.1 MB engine on the PC).
- **Optional:** daily-app rebuild (0.1.5) to get Slices 3, 4 and 7a; same routine as 0.1.4.

- **Slice 4:** optional real-site undo/reopen check in debug. Form reset and autoplay
  prevention have fixture evidence; audible sound remains owner-only. No approval blocks
  the delivered debug feature. Daily release rebuild requires the existing owner gate.

- **Slice 3:** optional real destination share/copy check after debug verification;
  no recipient or real message is automated. QR generation remains deferred. No gate
  blocks implementing/verifying the authorized page-sharing slice.

- **2026-10-29 evening — release acceptance for 0.1.4 on the owner's profile.** Ask: "Run
  release acceptance on 0.1.4 on your profile?" It opens and closes a fixture tab and leaves
  one `localhost` visit in History. Command:
  `python tools\release\release_acceptance.py --mode release --preflight
  logs\personal-release\preflight-0.1.4.json --release-profile-is-test-profile --output
  logs\personal-release\phone-0.1.4`. Resolved: the owner's manual run completed and its
  `acceptance.json` reports PASS (10/10 controls, zero unapproved endpoints). Do not rerun
  merely to fill in this historical entry.
- **Owner looks on 0.1.4 (optional):**
  - Select text in a private tab: no Ask Gemini, while Copy and Select all remain.
  - One real site's dropdown and one long-press, to confirm the R8-shrunk build behaves like
    debug.
- ~~**2026-10-29 — Slice 2 owner check.**~~ Done: owner-confirmed on real sites. Ask Gemini in
  private tabs: decided "No gemini in private tabs" (implemented in `f7d0be4`).

- ~~**2026-10-29 — BUG-078 owner checks.**~~ Done. The owner confirmed a real upload
  through the Android picker and a real-site dropdown, with screenshots on their phone
  (not committed). Optional: a real site's date field and HTTP sign-in (fixture-only so far).
- **Decisions in the slice plan:**
  - Slice 5: whether local address-bar suggestions default on or off; the Bing option.
  - Slice 9: the default for third-party cookies.
  - Whether persistent permission Allows are wanted.
  - QR codes need a new dependency (a gate).
- **Personal release:** 0.1.3 has no BUG-078 fix. Rebuild it when wanted
  (`docs/PERSONAL-APK.md`).

- ~~**2026-10-27 night — release acceptance for 0.1.3.**~~ Owner said yes; acceptance PASS.
  Still owner-only: a quick real-site/audible check on 0.1.3, and optionally removing the
  `localhost` fixture visit from History.

- ~~**2026-10-27 evening — personal release is on a known-vulnerable engine.**~~ Resolved:
  0.1.3 on GeckoView 159 is installed. 0.1.2 still
  ships GeckoView 158; 159 fixes MFSA 2026-118 (high-impact). Ask: "Rebuild the personal
  release (0.1.3) on GeckoView 159 with the existing key, run preflight, release
  acceptance, `check_release_clean.py` and the YouTube canary, and install it over 0.1.2?"
  On the first launch over the 0.1.2 profile, check logcat for `Shield was disabled by the
  engine` (BUG-073 path) and that Shield is active.
- **Optional owner-watched canary:** the owner watches a canary run and confirms the
  verdicts match what they saw (label `owner-confirmed` in `docs/YOUTUBE-CANARY.md`).

- **2026-10-25 evening:** nothing new; the BUG-035/045 closure needed no owner action.

- **2026-10-25 final:** no owner decision blocks this bug-fix slice. BUG-005's
  stated owner check is resolved. Optional portrait Tools appearance, TalkBack
  and broader media lifecycle checks below retain their original scope; do not
  reopen personal signing/Play-services decisions or require another release build
  for this host-only tooling change.

- **2026-10-25 resolved:** BUG-005 usual-video pre-roll/audible play/Stop check is
  owner-confirmed PASS on 0.1.2. Do not repeat that ask. Broader screen-off,
  headphones/interruption and TalkBack checks remain unconfirmed. The optional
  portrait Tools look below remains separate. BUG-035/045 need no owner decision.

- **2026-10-23 night:** 0.1.2 installed; the only ask left is a quick look in portrait
  (one Shield line + **Tools ▾**, Shield details first in Tools). Historical ask follows.
- ~~**2026-10-23 evening — portrait Tools menu on your daily app:**~~ done as 0.1.2. The
  change was on the debug app only. Reply "rebuild" to have the agent build/sign personal release 0.1.2
  with the existing key, run preflight + release acceptance and install it over 0.1.1
  (profile kept), as for 0.1.1. Then a quick look: portrait shows one Shield line +
  **Tools ▾**; Tools lists Shield details first.

- **2026-10-23 personal-use scope supersedes old signing/build questions below.**
  Owner asked to produce an installable APK for own devices; unique key created,
  release built/signed/installed and bounded release acceptance PASS. Existing
  Play-services support retained. No repeated decision walkthrough is needed for
  this scope. Public redistribution and source-offer wording remain separate if
  the owner later wants to distribute outside own devices.
- **Minimal unavoidable sensory gap:** audio audibility/screen-off continuity on
  actual headphones/speakers and real-service YouTube ads cannot be inferred from
  fixture callbacks. Use the personal candidate normally and report a concrete
  failure; broad manual test checklists are not required to install this candidate.
  BUG-035/045 are test investigations, not requests for owner action.

- **2026-10-18 release preflight prepared:** see `docs/RELEASE-PLAN.md` for the
  concrete local arm64 candidate, separate release profile, signing-key handling,
  R8/device checklist and forward rollback. AGENTS §8 still requires explicit
  approval before release-key creation/use and release APK/AAB generation. No key,
  release package or publishing occurred. The existing Play-services retention and
  GPL corresponding-source distribution decisions below remain unanswered.

- **New (2026-10-15) — HTTP feature on a real site (sensory, never owner-checked):** in a
  normal tab open an HTTP-only site (e.g. `http://neverssl.com`): the warning page should show
  only the origin and **Allow HTTP until browser restart (normal tabs)**; tap it → page loads
  with **Not secure · HTTP connection is not encrypted**. Then open the same address in a
  private tab → the private HTTP notice, no page. Finally in a private tab tap any ordinary
  `http://` link to a normal HTTPS site (BUG-052) → it opens over HTTPS.
- **New (2026-10-15 night) — Phase 4 licence decisions (AGENTS §8 release scope; not legal advice,
  details in `docs/THIRD-PARTY.md`):** (1) GeckoView pulls four **proprietary Google Play services**
  client libraries for WebAuthn/passkeys. Keep them (passkeys work via your phone's Play services),
  or have the agent try excluding `play-services-fido` (passkeys/security keys would show as
  unsupported; needs device testing so no page can crash the app)? Recommendation: keep for now,
  decide together with (2). (2) The GPL-3.0 uBO data needs a corresponding-source offer in the
  notices; the screen currently shows the pinned upstream commit URL. Is pointing at upstream
  enough for how you plan to distribute, or should the app ship/offer the exact inputs itself?
- **Optional look:** open a New Tab → **Licences & notices** → tap **Licence text** on any entry.
- ~~Rerun request (full suite)~~ — done 2026-10-15 night, twice, 123/123 (§4).
- **Optional (2026-10-15 night):** around 18:28 this evening Android closed some of the app's
  engine helper processes for low memory. If a tab looked broken, reloaded by itself or showed a
  crash notice then, tell the agent; otherwise nothing to do.

- **Resolved — HTTP exception scope (2026-10-15):** owner approved session-scoped
  origin consent ("approved lets continue"). Implemented/phone-verified normal-only
  action; independent private transport guard required by BUG-050. No pending HTTP
  scope question. Global HTTPS-only remains on. Other gates below remain independent.

- **Phase 4 release plan (decision, AGENTS §8):** Phase 3's deliverables now all exist on the
  phone (owner sensory checks below still open). Phase 4 needs your go-ahead to create/use a
  release signing key and build a release APK, so R8/shrinking, release startup/memory and the
  merged release manifest can be tested on the phone. Proposed: a new keystore kept outside the
  repo (never committed), `.\gradlew.bat assembleRelease` locally. The release build has its own
  application ID (`com.voidhorizon.browser`), so it installs as a separate app with its own empty
  profile next to the debug one; your debug profile is untouched. Reply "go" or your preference.

- **Accessibility sensory/system check:** actual TalkBack traversal/speech,
  selected-tab announcement and separate Close action; optionally system large
  text and real split screen. AGENTS §8 reserves system setting/other-app changes
  to the owner. Automation used app-only font/size overrides and Activity rotation.
  This does not block the verified responsive-layout slice or independent work.

- **Downloads Open viewer (optional check):** download an ordinary text/image file,
  tap Downloads → Open, choose a viewer. Agent verified only the prepared intent,
  per AGENTS §8's other-app-interaction gate. No owner action blocks the list,
  journal, Cancel, Remove entry or confirmed Delete verification.

- **Optional: find in page on a real site** — tap Find, type a word; check the count,
  ↑/↓, Aa, and that ✕ or Back clears the highlights.
- ~~Links from a real app~~ — share owner-confirmed 18:33; "Open with" still optional.
- **Optional (historical): links from a real app.** In any app, Share a web page → pick VOID HORIZON
  (expect the "Link shared from another app" card; tap Open), and long-press a link →
  Open with → VOID HORIZON (expect a new tab that loads). Not a default-browser change.
- **History cleanup (agent traces):** three manual fixture visits from the routing checks
  (`localhost:8711/cold.html?run=incomingwarm`, `incomingcold`, `incomingcold2`) are in
  History; ✕ them in the History panel or ask the agent.

- ~~Location grant/revocation~~ — **owner-confirmed 2026-10-14 night** (§4). Optional
  extra: on `localhost:8715/?run=ownerloc&kind=location` (continuous watch), confirm the
  location indicator stays while watching and goes away on Block and reload.
- If you no longer want the debug app to hold camera/mic/location in Android, revoke them
  in Settings → Apps → VOID HORIZON → Permissions; site consent never persists anyway.

- ~~Camera/microphone grant/revocation~~ — **owner-confirmed 2026-10-14 evening** (§4).
  Android now holds CAMERA/RECORD_AUDIO for the debug app (owner's choice); site
  consent still resets per document.

- ~~2026-10-14 remaining device checks~~ — done after the owner's "go" (12:34–12:38); see §4.
  The owner's paused Dailymotion session was released with a media Stop before the process-death test. The agent will then (1) rerun the BUG-031 socket check while tapping
  Check for updates (expect an approved `easylist.to` endpoint) and (2) background + `am kill` + reopen
  to confirm the live lists (EasyList 202610141911) survive a process restart, and measure time to READY.
- **Optional owner check:** browse a few everyday sites with the updated lists; open Shield → Filter
  lists to see "Updated … from easylist.to". The automatic check next becomes due around 2026-10-18.

- **Private-media sensory gate (2026-10-13) (AGENTS.md §8/§12):** play a site in a private
  tab; switch tabs/background/screen off; confirm audible continuity and real silence
  after closing that private tab. Async question sent; no response received this session.
  Build is installed and ready; this gate does not erase the automated/device evidence.

1. **GAP-GK-6 — Gecko's own DNS lookups.** Keep `network.dns.native_https_query`
   on (HTTPS-record features such as Encrypted Client Hello hints; may bypass
   Android Private DNS if you use it), or turn it off (all lookups through
   Android's resolver, respecting Private DNS)? To *test* the bypass I would
   need you to switch Private DNS on temporarily (phone setting).
2. **BUG-005 confirmation:** in normal use (videos you *watch*, not uploads), do
   YouTube pre-rolls ("Sponsored · 0:05") still appear? If one does, a
   screenshot is enough to continue.
2a. **Downloads:** open the Files app → Downloads: is `report.txt` there and
   readable? Did you tap **Download** on the `tool.apk` prompt around 18:42 (an
   unexplained save, since deleted)? Then delete `report.txt`.
3. **Optional Audio is King extras (BUG-016 closed without them):** headphone or
   Bluetooth disconnect pauses; swiping VOID HORIZON away from Recents stops.
4. **Themed (monochrome) icon:** only if you turn on themed icons
   (Wallpaper & style → Themed icons). Not blocking.
5. **Phase 4 note (not blocking):** GPL-3.0 uBO data now ships in the extension;
   the licence screen and corresponding-source offer are recorded in
   `docs/THIRD-PARTY.md`. Release distribution terms are your call at Phase 4.
6. **Optional everyday restore feedback:** open a few normal tabs, leave/close
   the app and reopen it; confirm order/selection feels right and media does not
   restart. Agent-observed process-kill checks pass; no owner response this turn.
7. ~~Media-controls choices~~ — answered 2026-10-13: 10 s skip fallback; glyph from
   the monochrome layer. Both implemented.
8. ~~YouTube lock-screen ⏮/⏭~~ — option A, delivered `d5f6088`; **owner-confirmed
   2026-10-13**: 10 s forward/back work; Stop stops and the card stays gone until
   play is pressed in the app (intended). No "next video" control was added.
8a. **BUG-029 check (optional):** on the YouTube lock screen tap ⏪ twice quickly:
   the video should go back about 20 s in total, not more.
8b. **Your open tab:** the agent's failed BUG-028 attempt replaced your one open tab
   (a YouTube page) with a test page (`localhost …/history/spa-next.html`); with the
   fixture server stopped it shows a load error. Reopen your page from History (1:15 PM)
   or open a new tab and close that one. Five agent test entries from this morning
   (11:41–11:55, localhost) are still in History; ✕ them, or ask the agent to.
9. ~~Phone check (other app)~~ — **resolved 2026-10-13: owner checked, "3 is good. clean".**
   Original ask: another app's login screen
   (`com.alarm.alarmmobile.android`) was in front when the agent's last scripted
   input ran — the text `https://www.iana.org/help/example-domains` + Enter (and
   one tap) may have gone into it. Please look at that app and clear anything
   stray. The agent stopped all input and did not touch it again.
10. **Owner checks still open:** lock-screen card on a site with its own track
   controls (⏮/⏭); does the horizon glyph look right (BUG-023). YouTube skips and
   History with YouTube are owner-confirmed; #9 resolved.

Resolved this session: HTTPS-only → a deliberate "Open insecure site" button
later; BUG-005 → option A; icon → owner-confirmed on the home screen; BUG-016 and
BUG-017 → owner-confirmed; fullscreen stays landscape until exit (accepted);
tabs and bookmarks → owner-confirmed working.

## 7. Next task (default if no other priority is given)

**2026-12-26 later:** the owner picks the next feature; no bug is open and no public release is planned. This replaces the
tasks below.

**2026-12-26:** record the owner's 0.1.20 checks (done).

**2026-12-25 night:** after the owner's go-ahead, install 0.1.20 with `adb install -r` on each phone, one at a time. Accept:
`Success`, first install time unchanged, installed SHA-256 equals the one in `docs/PERSONAL-APK.md`, `Shield active`, no
crash; then the owner's own check. Add the rows to the `INSTALL.md` log. This replaces the tasks below.

**2026-12-25 evening:** after the owner's go-ahead, merge and prepare daily 0.1.20: add the app's own licence and source
address to **Licences & notices**, bump the version, then every release gate (self-traffic, YouTube canary, signed build,
preflight). Accept: all gates pass, then install over 0.1.19 on each phone. This replaces the tasks below.

**2026-12-25 later:** BUG-124: the date picker's last week must be reachable with the phone sideways. Reproduce:
`PagePromptsTest#dateTimeAndColorPickersReturnExactInputValues` with the Pixel 9a in landscape. Accept: passes in both
orientations, then the full suite. After the owner's checks: merge and prepare daily 0.1.20 (signed build is a human
gate), with the Licences & notices item. This replaces the BUG-125 task below.

**2026-12-25:** BUG-125 before daily 0.1.20. Find out whether GeckoView 162.0.2 introduced it (same class on 162.0.1, about
ten runs) and whether a real YouTube playlist stalls in the background. Reproduce: `python tools/release/run_phone_suite.py
--output logs/<name> --class-name com.voidhorizon.browser.YouTubeBackgroundChainTest`, several times. Accept: root cause
recorded, and at least 12 class runs in a row without a failure. Then BUG-124. The 2026-12-21 Licences & notices item still
goes with the next app build.

**2026-12-21:** record the owner's Pixel 10 checks on 0.1.19 (both phones are updated). With the next app build, name the
app's own license (GPL-3.0-or-later) and source URL in **Licences & notices** and check it on the phone. An audio
regression goes to Bug Tracker and `6a2c25f` is reverted with `git revert`.

**2026-12-15:** record the owner's checks on daily 0.1.18 (done 2026-12-16: owner-confirmed PASS on the Pixel 9a
and Pixel 10). Optional: re-check Mozilla Bug 2102464 on GeckoView
162.0.1 with the BUG-115 demo recipe below (debug only; `RefusedWindow` stays unless a fix is verified on the phone).
At session start keep running `Get-GeckoRelease.ps1` and `ubo-freshness.mjs`. Install-kit requests during Android
work: the E: and F: kits are desktop-only (owner, 2026-11-24 and 2026-12-15); a D: backup follows the folder pattern
in `D:\Void Horizon Android Backup\` (bundle + repo copy + RESTORE.txt).

**2026-12-08 later:** record the owner's checks on daily 0.1.17. Optional: re-check Mozilla Bug 2102464 on GeckoView
162 with the BUG-115 demo recipe below (debug only, workaround off temporarily; `RefusedWindow` stays unless a fix is
verified on the phone). At session start keep running `Get-GeckoRelease.ps1` and `ubo-freshness.mjs`.

**2026-12-08 (done the same day):** after the owner's go, on `claude/gecko-162` (`737fd9e`): Device Check; check free PC memory (stop
Gradle daemons first); `run_phone_suite.py --output logs\gecko162-full-2` (expect 293/293, 33/33 audits) and
`--restart-only`; `Invoke-YouTubeCanary.ps1 -SkipBuild`; fresh-profile `Watch-UidSockets.ps1` (0 unapproved); then
merge to `main`, install `logs\personal-release\Void-Horizon-0.1.17-arm64.apk` over the daily app (`adb install -r`;
APK SHA-256 `7b8dc2ba…`, rebuild + re-sign + re-preflight if any source changes), launch check, PERSONAL-APK and
README entries, BUG-118 to Verified/Closed with the suite evidence. Re-check Mozilla Bug 2102464 on 162.

**2026-12-07 later:** at session start run `Get-GeckoRelease.ps1` and `ubo-freshness.mjs`. When a newer GeckoView
appears: the Gecko bump routine (CLAUDE.md / AGENTS.md §10A), then the personal release 0.1.17 with it (it carries
Shield 0.7.2; `docs/PERSONAL-APK.md`), after the owner's go for the daily rebuild. Mozilla Bug 2102464: check
whether the new GeckoView fixes it; keep `RefusedWindow` until a fix is verified on the phone.

**2026-12-07 (done the same day; kept as the recipe for a re-take):** record the BUG-115 video for the owner's
Mozilla report once the phone is attached. Videos are in `logs\bug115-video2\`. Temporary,
never committed, in the session scratchpad: `bug115_demo_server.py` (self-explaining demo pages on
`localhost:8730`: step headings, red/green result box), `bug115_repro_temp.py on|off` (debug only: private
`intent:` windows refused as before the fix, FLAG_SECURE off), `Bug115VideoTest.kt` (`#bug`, `#control`; records
`/data/local/tmp/vh-bug115-<mode>.mp4` and step screenshots). Flow: Device Check → `on` → copy the test into
`app/src/androidTest/.../browser/` → build → server + `adb reverse tcp:8730 tcp:8730` → `run_phone_suite.py
--class-name com.voidhorizon.browser.Bug115VideoTest#control`, then `#bug` (separate runs: a leaked private
context would spoil a later control in the same process) → pull to `logs\bug115-video\`, delete on the phone →
`adb reverse --remove tcp:8730` → `off`, delete the test, rebuild and `adb install -r` the normal debug app →
`git status` clean. If the scratchpad is gone, the 12-02 originals are described in `docs/UPSTREAM-BUG-115.md`.

**2026-12-05 later:** wait for the owner's check of daily 0.1.16. If they want whole-page printing next, see the
entry below. Keep running `Get-GeckoRelease.ps1` and `ubo-freshness.mjs` at session start.

**2026-12-05:** act on the owner's answers in §6 for Print. If they ask for whole-page printing next: GeckoView's
`session.printPageContent()` / `PrintDelegate` (verify against 161 first). Acceptance as for the selection:
device test with the dialog cancelled, Audio is King check, nothing printed by tests. Re-run the release gate
before any daily rebuild.

**2026-12-02:** after the owner's check of daily 0.1.15, merge `claude/gecko-161-1130` into `main` if asked. Keep
running `Get-GeckoRelease.ps1` and `ubo-freshness.mjs` at session start. The "night" entry below is done.

**2026-12-01 night:** if the owner agrees: merge `claude/private-refusals` into `main`, then the release gate and
daily 0.1.15 (`docs/PERSONAL-APK.md` routine: version patch, host/release audits, full phone suite, canary,
self-traffic, install over). Acceptance as for 0.1.14. The "final" entry below (BUG-115) is done.

**2026-12-01 final:** BUG-115 for the remaining paths. In a private tab, a page's new window that
`NavigationPolicy` refuses (external scheme, `.onion`/`.i2p`, empty address) must not keep the private context
alive. Candidate: let the window open as a page-opened tab whose own policy refuses the load (the notice stays
on the opener), then close it. Acceptance: a `PopupRulesTest`-style private check (set storage, trigger
`case=blank` and an `intent:` window, close all private tabs, a fresh private tab reads `empty`), no external app
launched, `PrivateTabsTest` 7/7 after it in the same run, full suite green. Repro: the probe steps in Bug Tracker
BUG-115. The BUG-113 entry below is done.

**2026-12-01 evening:** BUG-113, **`$popup` rules** (desktop BUG-141), the last part of the owner's "newer
shield" ask. Acceptance: `$popup` rules from EasyList/uBlock filters are kept in a separate small engine (built
and updated with the others); a page-opened window (`onNewSession`) whose target, or a redirect inside it,
matches is not opened, and the Shield panel counts it; ordinary `target=_blank` links and user-opened tabs
still work; Off for this site disables it; private tabs too. Node tests plus a phone test with a fixture
pop-up.

**2026-12-01 later:** Paste and go is done. If asked: merge, then the release gate and daily rebuild (full
`run_phone_suite.py`, `npm test`, canary, `audit_release.py` now expects `ACCESS_LOCAL_NETWORK`). Remaining
desktop-parity candidates (owner's pick): Shield pop-up / `:has-text` / uBlock filters list audit, and
website dark mode research.

**2026-12-01:** **Paste and go** in the address bar, as on desktop (`76d2d83`, owner-agreed next). Acceptance:
an explicit action pastes the clipboard and submits it through `AddressInput` exactly like typing then Go
(search/address/.onion rules unchanged); nothing is read from the clipboard until the tap; private tabs
behave like normal ones but record nothing; JVM + focused phone test; owner check with Gboard.

**2026-11-26 final:** inline completion is merged and in daily 0.1.13. Next if asked: the uAssets YouTube
refresh (`update-ubo.ps1 -FiltersCommit 9d8bdc758097…`, then `npm run build`, `npm test`, phone suite, canary).
Keep running `Get-GeckoRelease.ps1` at session start. Note for future release gates: the licence/notice
tools need the release POMs in the Gradle cache; a committed helper for that is still a small follow-up.

**2026-11-26:** the owner's Gboard check of inline completion in the debug app (§6). If something is off,
reproduce it with the `InputConnection` helpers in `InlineAutocompletePhoneTest`, add the case to
`InlineAutocompleteTest`, and fix with a patch script. Then merge and, if asked, rebuild daily.

**2026-11-24:** owner checks and merge are done. Next engineering task if asked: the uAssets
YouTube refresh (`update-ubo.ps1 -FiltersCommit 75d15d1703e9…`, then `npm run build`, `npm test`, phone suite,
canary). Keep running `Get-GeckoRelease.ps1` at session start (watch for 161.0.x dot releases).

**2026-11-19 later:** BUG-108 is done. Next: the owner's checks on daily 0.1.11. Keep running
`Get-GeckoRelease.ps1` at session start (Firefox 161 is due about 2026-12-01). If a phone run dies, run
`run_phone_suite.py --recover` once before the next normal run.

**2026-11-19:** fix BUG-108: scope `HttpExceptionTest.warning()`'s history assertion to its own run (per-run
ID or visits after its `submit`). Acceptance: an interrupted run followed by a full run passes without
manual history cleanup. Keep running `Get-GeckoRelease.ps1` at session start (Firefox 161 is due about
2026-12-01).

**2026-11-10 final:** (merge done) the owner's checks on 0.1.10. After that, keep
running `Get-GeckoRelease.ps1` at session start (watch for 160.0.x dot releases).

**2026-11-10 later (done):** build the daily app on 160 (0.1.10/11).

**2026-11-10 (done):** the Gecko bump routine for **160.0.20261104181552**.

**2026-11-05:** from 2026-11-06 run `Get-GeckoRelease.ps1`, then the Gecko bump routine for Firefox 160.
Test on the debug app first; the daily app changes only when the owner asks for a rebuild. Refresh the
bundled lists with that build (`update-lists.ps1`). Run the UI smoke in landscape when the phone is next
in landscape.

**2026-11-04 final:** from 2026-11-06 run `Get-GeckoRelease.ps1`, then the Gecko bump routine for
Firefox 160. If the next video slows or stalls on 0.1.9, run `watch_media_handoff.py` during the
owner's run before changing any media policy.

**2026-11-04 (superseded above):** owner tests their usual live background queue in **0.1.8-debug**
and confirms whether the stall is gone. Establish whether long inactivity caused the
original report; do not assume. After that, owner decides whether to rebuild the daily
app with BUG-104 and BUG-105. Signing/release generation needs explicit approval;
prepare 0.1.9/10 with the existing key, run normal release preflight and the approved
canary, then install over 0.1.8/9 without clearing data. This is a proposed next plan,
not authorization or completed release evidence. If the live stall persists, capture
the daily app's bounded state while stalled before changing any other media policy.

**2026-11-03 close:** from 2026-11-06 run `Get-GeckoRelease.ps1`, then the Gecko bump routine for
Firefox 160 (a major release, so read the API and POM delta closely). Pass `--ref` to the pref check only
for dot releases. Rebuild when the owner asks; that carries BUG-104 and its first launch is the first
release-build evidence for it. Otherwise, BUG-077.

**2026-11-03 final (done):** fix BUG-104.

**2026-11-03 (superseded, done):** finish the 159.0.1 bump. Run `.\tools\canary\Invoke-YouTubeCanary.ps1 -SkipBuild`
(acceptance: a recorded row, 5/5 PASS, no REFUSED; a surviving FAIL is triaged in Bug Tracker
before the bump ships), then the owner's rebuild choice in §6. Check for Firefox 160 from
2026-11-06 with `Get-GeckoRelease.ps1`. After that, BUG-077 below.

**2026-11-01 after daily update:** no agreed Slice 13. Next recorded bounded task is
**BUG-077 release UI-smoke tooling**: make the harness open and close only its own
New Tab for licence checks; retain strict fixture-tab cleanup and add a host regression.
Prepare reviewable verification before any owner-profile fixture run. Daily version is
now 0.1.7, not 0.1.6. Follow any new owner priority.

**2026-11-01 final current:** Slice 12 is complete in debug; no further numbered slice
was agreed. Next bounded code task is the remaining **BUG-077 release UI-smoke tooling**:
inspect the smoke script, give it its own New Tab instead of assuming a release UI node
already exists, preserve the owner profile, and prepare focused verification. Release
APK generation/signing/install remain separate owner gates. Follow any new owner priority.

**2026-11-01 current:** finish focused native text/zoom/guard tests and the full
phone gate for Slice 12, inspect screenshots, commit implementation and final evidence.

**2026-10-31 Codex current:** BUG-094 and Slice 11 are complete in debug with the full
phone gate PASS. Next agreed feature is **Slice 12, text size / force zoom**. Inspect
pinned Gecko APIs and current settings, preserve normal/private isolation and native UI
font scaling, then cover page sizing/zoom, navigation persistence and media continuity
with focused phone evidence plus the full gate. BUG-077 remains a separate tooling task.

**2026-10-31 late evening current:** uAssets is the uBO filter source (`9ba2c65`) and Slice 10b
is done in debug. Next in the agreed order is **Slice 11, PDF in a tab**: inspect what
GeckoView 159 offers for PDFs (pdf.js availability, downloads vs inline), present options to
the owner before implementing. BUG-077 remains. At session start, `node
tools\shield\ubo-freshness.mjs` also reports when uAssets master moved (exit 2); a refresh is a
rule change (phone suite + canary).

**2026-10-31 evening current:** YouTube Y1–Y3 are done in debug (`e768bbe`). Next is
**Slice 10b, "Ask where to save each file"**, unchanged as described below. At session start,
also run `node tools\shield\ubo-freshness.mjs` in `tools\shield` alongside the Gecko check.
A Ghostery bump (2.20.1 → 2.20.3) is ordinary dependency work, with no YouTube rule change today.

**2026-10-31 afternoon current:** Slice 10a is done in debug (`0295a84`). Next is **Slice 10b,
"Ask where to save each file"**: an optional switch in Downloads, **off by default** (desktop
parity). When it is on, each accepted download opens Android's `CreateDocument` picker with
the cleaned name and MIME type, and Gecko's response streams into the chosen document. Cancel
saves nothing and closes the body. While the picker is open, the transfer must stay bounded
and must not leak (time limit; closing the body). Private tabs follow the switch without
remembering anything. Not included: a persistent custom folder (SAF tree), which would need
the owner's decision.

Acceptance:
- a Python patch and JVM tests;
- a focused phone test using the debug `pickerForTesting`-style seam, plus a download server
  audit;
- the full suite plus all audits PASS;
- a real picker round trip as an owner check.

After that comes Slice 11 (PDF in a tab). BUG-077 remains.

**2026-10-31 current:** BUG-092/093 complete; final full gate, audits/restart/profile
checks PASS. The agreed next feature is **Slice 10, download choices**,
including Download image / Copy image through a Shield-filtered
fetch path. BUG-077 remains separate release UI-smoke tooling. No release rebuild is
part of this session.

**2026-10-30 night current:** Slice 8 is done in debug (`1b1805c`).

Do **BUG-092** first, because the owner may use Bold text daily:
1. Reproduce `AccessibilityLayoutTest` with Bold text on, which is an owner gate. Find out
   why the address and Find fields shrink below the BUG-042 minimums, and fix the layout.
2. Make the tests independent of the phone's text settings. Pin font weight as well as
   scale in the geometry fixtures.
3. Make tests that open private tabs close them even on failure.

Acceptance:
- `AccessibilityLayoutTest` passes with Bold text on and off;
- the full suite passes with Bold text on.

Then, in the agreed order, comes **Slice 10, download choices**. It includes Download image
and Copy image through a Shield-filtered fetch path (deferred from Slice 2). BUG-077 remains.

**2026-10-30 evening current:** Slice 9 is done in debug (`645bc51`). Next in the agreed order
is **Slice 8, request inspector**:
- a read-only per-tab list of the requests Shield saw (blocked and allowed, bounded, redacted,
  local only, nothing stored on disk);
- desktop parity.

Prepare the bounded design first: what Shield reports, the size cap, query-string
redaction, and private tabs (show or exclude).

Acceptance:
- Python patches and JVM tests;
- a focused phone test with a server audit;
- the full suite plus all audits PASS.

BUG-091 (move the guard copy out of `cacheDir`; refuse a stale leftover) is a small tooling
fix that can come first. BUG-077 remains.

**2026-10-30 current:** Slice 6b complete in debug (`7e39958`, helper `8520d31`),
full phone gate PASS above. Next in the agreed order: **Slice 9 — third-party
cookies**. Inspect Gecko's current cookie policy, present the supported options
and obtain the owner's default choice before dependent implementation. BUG-077
remains low-priority release UI-smoke tooling. Next free BUG-091. Real picker and
release acceptance remain separately labeled owner checks.

**2026-10-30 midday (historical):** Slice 6a done and in 0.1.6. Next in the agreed order:
**Slice 6b — bookmark HTML import**: pick a file (`OpenDocument`), bounded parsing off the
UI thread with a small Netscape tokenizer (no jsoup), a plain-text preview (counts, folders,
skipped `.onion`/`.i2p`/unsafe entries), then **Import and save**, atomic; duplicates of
existing addresses are skipped; nested folders are flattened to one level. Acceptance: JVM
tokenizer tests with hostile files, a phone test on the owner-protected store, full suite +
audits PASS. Then Slice 9 (third-party cookies; owner picks the default). BUG-077 remains.

**2026-10-30 current:** Slice 5 done in debug (`5b7467f`). Next in the agreed order:
**Slice 6a — bookmark folders + HTML export** (one level of folders plus Unfiled; deleting
a folder moves its bookmarks to Unfiled; schema 1 → 2 migration keeps a backup file; export
writes escaped Netscape HTML to a file the user picks through the Android file picker).
Acceptance: Python patches, JVM tests for the migration and the HTML escaping, a phone test
with the owner's bookmarks protected (a guard like BUG-085's), full suite + audits PASS.
Then 6b (HTML import). BUG-077 remains a small tooling fix.

**2026-10-30 current:** Slice 7c complete in debug (`b5cabe5`, test correction
`22220bb`; full3 PASS). Next in the agreed order: **Slice 5 — local address-bar
suggestions**, using normal history/bookmarks with no typed-text network traffic
and no normal suggestions in private tabs. Prepare the bounded design and confirm
the owner's default on/off and Bing choice before their dependent implementation.
BUG-077 remains separate low-priority release UI-smoke tooling.

**2026-10-29 late night:** Slice 7b done and in 0.1.5. Next in the agreed order: Slice 7c
per-list on/off (desktop rules: at least one ads/tracker list stays on; an off list is
neither used nor downloaded; turning off Fanboy's list makes Strict unavailable), then
Slice 5 (local address-bar suggestions; owner decides default on/off and Bing). BUG-077
remains a small tooling fix.

**2026-10-29 night:** Slice 7a done. If the owner approves 7b: bundle Fanboy's list with
provenance/hash + notices entry, prebuild `engine-strict.bin`, Balanced/Strict in the
Shield panel (normal profile, saved; private follows), updates fetch the third list only
in Strict, then measure APK/phone parse/memory and run a fixture annoyance marker audit +
full suite. If deferred: Slice 7c per-list on/off (at least one ads/tracker list stays on),
else Slice 5 per the plan below.

**Slice 4 complete (2026-10-29):** next in the agreed priority order is Slice 7,
Shield Strict + filter-list controls + Use previous lists. Prepare optional list provenance,
licence and memory/load measurements; retain the owner licence/new-source gate before
bundling. Slice 5 suggestions/default choice remains later, per the plan below.

**2026-10-29 Codex current:** Slice 3 is complete in the debug app. Next feature is
Slice 4 (Reopen closed tab, URL-only, 25 normal tabs in memory,
private excluded, no restore autoplay). The release 0.1.4 acceptance is already PASS.

**2026-10-29 afternoon current, desktop-parity Slice 3: Share and clean links.** Slice 2 is
done (`abcbda3`). The entry below is superseded.

**2026-10-29 (superseded), desktop-parity Slice 2: text selection and the link long-press menu.**
- Remaining slice order: 2 selection + link menu → 3 Share + clean links → 4 Reopen closed
  tab → 7 Shield Strict + filter-list controls → 5 local address-bar suggestions → 6a
  bookmark folders + HTML export → 6b HTML import → 9 third-party cookies → 8 request
  inspector → 10 download choices → 11 PDF in a tab → 12 text size / force zoom.
- Not planned for Android: the home-share signed updater, the F11/keyboard tab strip, bank
  diagnostic tooling, the DOCX/Markdown viewer.
- Acceptance for each slice: a Python patch for existing sources, JVM tests, a focused
  phone test with a server-side audit where the network is involved, and the full suite
  plus all audits PASS.
- BUG-077 stays open as a small tooling fix. New failures get BUG-079. The entry below is
  superseded.

**2026-10-27 night current:** use personal release 0.1.3 (acceptance PASS). Next: fix
BUG-077 in `tools/release/release_ui_smoke.py` via a Python patch (open a harness-owned New
Tab when `Licences & notices` is absent; close only that tab afterwards), with host
regressions. Acceptance: smoke PASS on the phone after a fresh acceptance run, with the
owner's tabs unchanged. New failures get BUG-078. The entry below is superseded.

**2026-10-27 evening current:** on the owner's "go" (§6), rebuild personal release 0.1.3
on GeckoView 159 (`docs/PERSONAL-APK.md`; version bump via Python patch, same key) and
install it over 0.1.2. Acceptance: preflight PASS; `check_release_clean.py` CLEAN on the
release APK; release acceptance PASS; YouTube canary PASS recorded; on the 0.1.2 →
0.1.3 install-over, Shield active (BUG-073 recovery logged if it triggered); APK size and
memory recorded next to 0.1.2. Without that go-ahead: no open bugs; new failures get BUG-077.

**2026-10-25 evening current:** no bugs are open; use personal release 0.1.2. For a
concrete failure, capture a bounded repro and allocate BUG-073. If a `frame_probe` audit
or `FramePageStopProbeTest` ever fails, that is GAP-GK-9 recurring. Keep the `VHFrameProbe`
logcat (stream it to a file; the ring buffer wraps) and the server log, then check upstream
Bugzilla before any workaround. Acceptance for any next slice: full suite + 16 audits PASS.
Earlier entries below are historical.

**2026-10-25 (superseded):** use personal release 0.1.2; no reproducible product bug
remains open. For a concrete failure, capture a bounded repro and allocate BUG-073.
If BUG-035/045 recurs, preserve fixture arrivals and Activity/Compose-root/callback
state before applying another workaround; then isolate and prove the cause.
Green reruns alone must not close those investigations. Earlier rebuild tasks below
are completed historical entries.

**2026-10-23 evening:** on the owner's "rebuild": version bump to 0.1.2 / versionCode 3
(Python patch), `:app:assembleRelease`, sign with `sign_personal_apk.py` (same key dir),
`candidate_preflight.py`, `adb install -r` over 0.1.1, `release_acceptance.py --mode
release`, record in `docs/PERSONAL-APK.md`. Acceptance: same certificate, firstInstallTime
unchanged, acceptance PASS, portrait shows the Tools row in the release build.

**2026-10-23 current:** use the tested personal APK (see `docs/PERSONAL-APK.md`).
Keep the signing directory backed up. For future reports, capture a concrete repro
and fix/test it; do not reopen settled personal signing/Play-services questions.
BUG-035/045 diagnostics and root-readiness mitigations remain under observation,
not owner action. Public distribution/source-offer preparation below is historical
and only relevant if the owner expands beyond own devices.

**Release harness — DELIVERED 2026-10-19** (`docs/RELEASE-ACCEPTANCE.md`; dry mode
`DRY_PASS` on the phone, profile unchanged). Next: the owner decisions in §6; after an
approved candidate exists, run `candidate_preflight.py`, `adb install -r`, then
`release_acceptance.py --mode release`, plus the remaining plan scenarios (private,
permissions, process death, offline licences) and owner sensory checks.
Research notes kept below for context:
- Already release-compatible (no `run-as`): `tools\spike\Watch-UidSockets.ps1`,
  `Get-UidTraffic.ps1`, `am start -W` and the ActivityTaskManager "Fully drawn" log for
  readiness, `dumpsys meminfo` for PSS. Debug-only: `tools\perf\OwnerSession.ps1`
  (session set-aside), profile hashing, instrumentation guards.
- Shield prevention without fixture rules: the shipped release `engine.bin` (queried
  on the host with `tools\shield\node_modules`, the same way `test.mjs` does) blocks the
  generic EasyPrivacy paths `/beacon.js`, `/fbevents.js` and `/matomo.js` for script,
  image, xhr, sub_frame and websocket on `http://127.0.0.1:8722` from a
  `http://localhost:8721` page (`/piwik.js` script+image, `/prebid.js` script only);
  `/ok/...` stays allowed. Plan: a fixture server on 8721/8722 (8719 stays unused),
  expectations checked against the candidate APK's own `assets/shield/engine.bin`
  before the phone run, server logs as evidence.
- **Cosmetics can't be tested on loopback in release:** EasyList has
  `@@://127.0.0.1$generichide` and `@@://localhost/$generichide`, so the release engine
  returns no generic cosmetic rules there. That becomes an owner real-site check.
- Navigation: shell `am start -a android.intent.action.VIEW -c android.intent.category.BROWSABLE -d <url> <pkg>`
  opens a new normal tab (docs/INCOMING-LINKS.md). That writes a session/History entry,
  so the dry mode against the debug app must not launch or navigate. Dry mode =
  device/package/cert checks, fixture plus `adb reverse` setup, engine-expectation
  check, an idle UID-socket sample and before/after profile hashes. Release mode
  refuses without a preflight `PREFLIGHT_PASS_DEVICE_NOT_RUN` report, a matching
  installed APK/cert, and an explicit test-profile acknowledgement.

**After Maven/Gecko provenance (2026-10-19):** source acquisition is now as complete as
it can be without rebuilds or owner decisions. The release path is gated on §6:
signing key/release build approval, Play-services retention, and the GPL/source-offer
wording (the new evidence can back an "exact inputs" offer if the owner wants one).
Independent engineering while those are open: a release-specific phone harness
(current fixture tools assume the debug package and `run-as`), so the signed R8
candidate can be tested immediately after approval. Acceptance: harness runs against
the debug build in a dry mode without touching the debug profile, and refuses the
release package until a candidate exists. Earlier next-task notes below are history.

**After the 2026-10-19 audit:** unchanged — bounded Maven source-artifact acquisition/
reconciliation and mapping the pinned Gecko SCM revision to engine source provenance
(below). The BUG-061 full-suite proof is done (135/135 + 15 audits + restart). Release
signing/Play-services/GPL decisions in §6 still gate the actual release/R8 harness.

**After npm source acquisition (2026-10-18):** six archives are retained and
inspected; see `docs/NPM-SOURCE-ACQUISITION.md`. Next independent slice: bounded
Maven source-artifact acquisition/reconciliation and mapping the pinned Gecko SCM
revision to full engine source/build provenance. Preserve trusted hashes and
licences; do not treat source JARs as complete native Gecko sources. Upstream
rebuild/dependency closure and signature/tree validation remain explicit gaps.
After owner signing/dependency/distribution decisions, proceed to the actual
release/R8 phone acceptance harness. Earlier acquisition tasks below are history.

**After source/candidate preparation (2026-10-18):** acquire and inspect the six
exact npm repository trees from the inventory, preserving hashes/licences and
checking original sources/build inputs against the published tarballs. Continue
bounded Maven/Gecko source acquisition; no source-completeness or distribution
claim yet. After owner signing/dependency/distribution decisions, extend this
preflight into the release-specific phone fixture/performance harness and test
the actual signed/R8 candidate. See `docs/RELEASE-PREPARATION.md`.

**Landscape follow-up:** audio through portrait → landscape → portrait is now
owner-confirmed PASS (2026-10-18). Everyday reading/Tools feedback remains welcome;
other audio scenarios and accessibility checks keep their own recorded scope.
Next independent engineering slice: the source-preparation task below.

**After the local source-bundle slice (2026-10-18):** inspect the missing-source
index and prepare the remaining upstream source acquisition plan (exact Gecko SCM
revision and original npm repository commits), without changing the source-offer
wording or distributing anything. The proven bundle covers Shield rebuild inputs;
it does not finish corresponding-source coverage. Signing/Play-services/GPL gates
in §6 remain independent; proceed to actual release/R8 only after those decisions.

The exact-input archive task below is now delivered; retained for context.

**After the 2026-10-18 audit:** next independent slice is an exact-input source
archive/index prepared locally, without publishing or changing dependency/licence
policy; validate hashes against committed list/npm/Gecko provenance and reconcile
source pointers with offline notices. Keep release signing/licence gates in §6
pending against `docs/RELEASE-PLAN.md`. Once approved, prepare a release-specific
fixture/performance harness (current tools assume debug/run-as), build the local
signed arm64 candidate beside debug, and verify actual R8/startup/Shield/privacy/
media behavior on the phone. Acceptance requires server prevention evidence,
unchanged debug profile, reviewed self-traffic, real release mapping/configuration,
and separately recorded owner sensory checks. Do not represent debug-suite PASS
or merged release metadata as release runtime acceptance. Independent work while
answers are pending: prepare an exact-input source archive/index without publishing
or changing dependency/licence policy.

The following preflight task is now delivered; retained as historical context.

**After the licences screen (2026-10-15 night): finish the Phase 4 preflight without signing.**
Inspect the merged **release** manifest/backup rules/network security config and R8 keep needs
(GeckoView ships consumer ProGuard rules; check the app's own `isMinifyEnabled` and what release
would strip), verify `dataExtractionRules`/`fullBackupContent` exclusions against the current
profile files (`session.json`, `bookmarks.json`, `downloads.json`, `history.json`, Gecko profile),
and write `docs/RELEASE-PLAN.md`: release build steps, signing-key handling (owner gate), release
on-phone checklist (Shield fixtures, self-traffic, R8 smoke, startup/memory vs PERFORMANCE.md),
update/rollback strategy and documented gaps. Acceptance: no source behavior change unless a
defect is found (then Bug Tracker + patch); lint/unit/build PASS. Owner's licence answers (§6)
feed the notices; the EmojiCompat downloadable-font question (THIRD-PARTY) can be checked with
`Watch-UidSockets.ps1` on the Play services UID only with owner approval (other app).

**Superseded (licences screen delivered `2cd5e3a`):** After BUG-052/053 — the paragraph
"After verified HTTP exceptions" below is now current. First sub-slice: reconcile the shipped
runtime classpath (`.\gradlew.bat :app:dependencies --configuration debugRuntimeClasspath`, incl.
GeckoView's transitive AndroidX) and bundled Shield assets with `docs/THIRD-PARTY.md`; then an
offline in-app licence/notices screen (MPL-2.0 source locations, Apache-2.0/MIT texts, EasyList
CC BY-SA attribution, GPL-3.0 text + corresponding-source pointer for the uBO parts). No new
network request or dependency; release signing/APK stays an owner gate. Fixture runs now start on
a blank tab (BUG-053), so tests must not assume the owner's tabs exist.

**After BUG-052 (2026-10-15 afternoon): close BUG-052 with the full regression run.** Start
the five fixture servers and eight mappings per `docs/HTTP-EXCEPTIONS.md`, then the full
connected suite with `vhHttpFixtures=true` **and** `vhRealSites=true`, all 14 audits against
one start timestamp, and the `restartScope` verify stage. Acceptance: all tests PASS, all audits
PASS, owner profile hashes unchanged → BUG-052 Verified/Closed. Keep the run in the foreground
or watch PC memory (the background attempt was reaped). Then resume the Phase 4 preflight below.

**After verified HTTP exceptions (2026-10-15): Phase 4 preflight without signing.**
One bounded slice: reconcile shipped dependencies/assets with `docs/THIRD-PARTY.md`,
prepare the in-app licences/source notices, inspect release manifest/backup/network
policy and produce a concrete release verification/rollback plan. Acceptance:
offline notices expose actual shipped licences and source locations, no new network
requests/dependencies, lint/unit/debug build and relevant phone checks PASS, and
release-only limitations/gates recorded. Keep owner signing-key creation/use and
release APK/AAB generation blocked until that specific gate is answered; the HTTP
scope approval does not authorize release signing. Sensory checks in §6 can proceed
independently. Older next-task paragraphs below are retained history, superseded by
the implemented session-scoped, normal-only HTTP feature and verified BUG-049 fix.

**After HTTP API audit (2026-10-15):** consume the pending owner scope choice,
then implement the chosen bounded flow with Python patches. Native session-scope
choice: trusted local HTTPS-only error-page warning/action, exact origin displayed,
truthful expiry wording after device verification, no certificate bypass, Shield
still first, insecure indicator, normal/private/multi-tab/restart fixtures and full
audits. Isolated choice: first prove context isolation/cleanup before promising the
button. For zero HTTP before tap, verify the timeout-helper pref-off change against
slow HTTPS fixtures. Use ordinary controlled test hosts; localhost's exemption is
not a valid HTTPS-only failure fixture. No app change pending that choice.
See HTTP-EXCEPTIONS for API limits and acceptance details; older one-navigation
task below is historical pending the explicit decision, not silently broadened.

**After BUG-049 verification (2026-10-15 Codex):** the performance script is usable
again. Next coherent feature is the queued **"Open insecure site"** flow below:
first verify GeckoView 158's supported per-navigation HTTPS-only exception API,
then scope the warning/action to the exact failed origin/navigation, retain Shield
and private-session boundaries, and prove no HTTP before the tap using server logs.
Do not weaken the global HTTPS-only setting. If the API cannot provide the agreed
scope, document findings before changing the design. Release signing/builds remain
reserved to the owner under AGENTS §8. Earlier BUG-049 task/warnings are historical.

**After catch-up (2026-10-15 Codex): fix BUG-049 before any further performance
run.** Use a committed Python patch for `tools/perf/Measure-Performance.ps1`;
track validated backup/set-aside state and check native-command failures. Add
isolated failure-injection regressions for backup mismatch/copy/probe/removal and
restore errors. Acceptance: rejected backup never replaces intact original, failed
restore retains valid recovery bytes and reports failure, success restores exact
bytes, absent-original state is preserved. Use fake ADB first; never inject a
corrupt backup into the owner's profile. Only then consider a guarded successful
phone measurement, with device/media checks and before/after session hashes.
After that, resume the queued deliberate HTTP navigation feature below; Phase 4
signing/release generation remains an owner gate under AGENTS §8.

**After the performance baseline (2026-10-15 Claude Code):** if the owner answers the Phase 4
release gate, start there. Otherwise the owner-requested **"Open insecure site"** button
(decision 2026-10-12: HTTP-only sites get a deliberate button later; GeckoView reports
`ERROR_HTTPS_ONLY` to the app instead of showing Gecko's interstitial). Scope: on that load error
only, a clearly worded notice button that opens that one exact http origin for that one
navigation (no global HTTPS-only change, no persistence, never in private tabs without the
same explicit tap), with Shield still attached first. Acceptance: fixture with an HTTP-only
origin (debug cleartext config already allows localhost), server audit that nothing is fetched
over HTTP before the tap and that blocked requests still never arrive; full suite + audits.
Re-run `Measure-Performance.ps1` after any engine/startup change and compare with PERFORMANCE.md.

**After accessibility layout verification:** Phase 3 measured performance baseline:
  named device/build, controlled cold/warm startup, bounded memory before/after
  repeated tab open/close, media-state continuity while using chrome, and a short
  power/CPU observation. Use existing fixture hosts/ports; preserve saved tabs,
  cookies and downloads; keep raw logs local. Do not force Doze/change settings
  or claim a battery benchmark from one sample. If BUG-045 recurs, capture root/
  Activity/frame registration evidence before attempting another test workaround.

**After the downloads-list milestone:** Phase 3 accessibility/compact-chrome pass.
Review TalkBack semantics, 48dp targets, keyboard/Back behavior, narrow/landscape
layout and larger text without recreating sessions or interrupting media. Add
meaningful layout/semantics checks, exercise on the phone, and reserve actual
TalkBack/system-font-setting changes to the owner under AGENTS §8. Do not change
launcher artwork. The queued downloads-list description below is historical once
the current verification/commit is complete.

**2026-10-14 ~18:50:** find in page delivered. Next Phase 3 slice: **downloads list**
(app-owned record of downloads this app saved: name, size, time, status; open the Download
folder via the system Files app with `ACTION_VIEW` on the MediaStore URI only after a tap,
never auto-open APKs; delete entry/file only for this app's own MediaStore entries; private
downloads not listed). Alternatives: accessibility pass, measured performance.

**2026-10-14 late night:** share/VIEW delivered. Next Phase 3 slice: **find in page**
(GeckoView `SessionFinder`: bar with next/previous, match count, case option; closes on
navigation/tab switch; no page reload; private tabs fine). Acceptance: fixture page with
known matches across frames, instrumented test for counts/wrap/close-on-navigate, full suite.
Alternatives: downloads list, accessibility pass (TalkBack labels, font scaling).

**2026-10-14 night:** Phase 2 is delivered. Recommended first Phase 3 slice: **incoming
share/`VIEW` intents** (open links from other apps). Scope: export only http/https `VIEW`
+ `SEND` text; parse every intent as hostile (strip component/selector/extras, size bounds,
`.onion`/`.i2p` notice, no `intent://`, no auto-launch); open in a new normal tab that waits
for Shield and the stored-permission check; never in a private tab; no autoplay. Acceptance:
instrumented tests firing hostile/valid intents (`adb shell am start -a VIEW -d …`),
server audit that the first request is Shield-protected, FoundationLaunchTest/exported
components reviewed, owner check from a real app (e.g. Messages link). Alternatives: find
in page, downloads list.

**2026-10-14 evening:** camera/microphone gate done (owner-confirmed). Next: the
location consent slice described below. First establish whether GeckoView's
geolocation uses only Android's LocationManager or also a network geolocation
service (`geo.provider.*` prefs); a new self-initiated host is an owner gate.

**Codex continuation (historical):** owner-assisted camera/microphone grant/revocation check
(agent regression is complete: 84/84 + nine audits).
Restart the local capture server and targeted 8715 mapping per SITE-PERMISSIONS;
owner then answers Android prompts and verifies Block-and-reload ends capture.
Once that gate is satisfied, prepare location consent as
the next coherent Phase 2 permission slice (exact origin, Android permission,
navigation race, revocation, private isolation; no new self-initiated host).
Site notifications remain blocked under the existing push-disabled engine policy.
Earlier queue text below is historical.

**Next (2026-10-14):** the updater's device checks are complete. Optional small item: a clean-tab
self-traffic run (open a New Tab, select it, `Watch-UidSockets.ps1 -Seconds 60`, then close it) to
attribute or rule out the CloudFront endpoint seen with the Dailymotion tab. Then the next Phase 2 item: **permission controls** (camera/mic/location/notifications default deny, per origin,
revocable). Low priority: ETag conditional list downloads; the v2 `createAndroidComposeRule` migration.

Filter updater slice — delivered 2026-10-14 (`76cb79a`). Original text follows.

**Previous next slice:** prepare the safe filter updater: review exact HTTPS list
endpoints and mobile self-traffic disclosure for the AGENTS.md §8 owner gate, then
bounded background parse/validation/atomic activation with last-known-good rollback.
Acceptance: first-run offline baseline, failed/oversized/corrupt updates keep working
rules, no media interruption, fixture prevention evidence on phone. Do not ship new
self-initiated mobile traffic before its specific source/behavior is approved.
Private tabs below are now delivered; historical task descriptions are retained.

Collect the owner's feedback (Blocked on owner #2) first; a problem there
comes before new work. Before long device runs, confirm the phone is unlocked
and ask the owner not to let it lock (a lock screen mid-run makes Compose tests
fail with "No compose hierarchies found").

**History (Phase 2) — delivered `d6b7b9a`.** Original task: Add bounded local history of committed normal-page visits,
not attempted/failed navigations or downloads. Clear/history controls must be
explicit; private sessions never write history. Show a searchable history list
with open/new-tab actions. Reuse reviewed address validation and backup exclusions;
test hostile records, process restart, duplicates and delete-only-selected-entry
behavior on the phone with fixture data, preserving the owner's existing profile.

**Next: Phase 2 — private tabs with real isolation** (unless the owner reports a problem
from #8a/#8b/#10 first). Scope: a visibly marked private tab using a GeckoView private
session (`usePrivateMode`), never saved to `session.json` or History (already
excluded in code), its own Shield binding before first navigation, and proof on the
phone that cookies/storage set in a private tab are not visible to a normal tab and
are gone after the last private tab closes (fixture page that sets and reads a cookie
+ localStorage, server-observed). Media from a private tab must not survive its close
or appear after process death. Acceptance: new instrumented `PrivateTabsTest`, full
suite + audits green, socket check 0 unapproved; README/ARCHITECTURE updated.
Low-priority follow-up: migrate tests to the v2 `createAndroidComposeRule`.

Earlier "Next: owner checks, then BUG-027": done (`7586c94`). Original text: A problem the owner reports on
the YouTube lock screen or in History comes first. Otherwise BUG-027: add a
failure capture to `HistoryTest.panelSearchesOpensAndDeletesOnlyTheChosenEntry`
(screenshot + semantics dump of the panel when the wait times out, and assert row 1
is entry "a" before tapping), then run the full suite 3× and keep each run's
`androidTest-results` copy under `logs\`. Acceptance: cause identified (product or
test), fixed through a patch script, 3 consecutive full suites green + audits.
After that, the Phase 2 queue below (private tabs with real isolation, filter
updater). Before any long run, confirm the phone is unlocked and the cable seated.

Earlier "Next: BUG-024, then #8": both delivered this afternoon (`f178bca`, `d5f6088`).

Delivered (kept for reference) — **lock-screen previous/next media controls**
(`f1a2d17`, see `docs/MEDIA-CONTROLS.md`). Original queue note:

- What exists: `media/MediaPlayback.kt` bridges GeckoView's MediaSession to an
  Android MediaSession, advertising only PLAY/PAUSE/PLAY_PAUSE/STOP, state with
  unknown position, title/artist only. It ignores `onFeatures`, `onPositionState`
  and `Metadata.artwork`.
- GeckoView 158 offers (javap-verified): `Delegate.onFeatures(…, long)` with
  `Feature.NEXT_TRACK / PREVIOUS_TRACK / SEEK_FORWARD / SEEK_BACKWARD / SEEK_TO /
  SKIP_AD`; commands `nextTrack()`, `previousTrack()`, `seekForward()`,
  `seekBackward()`, `seekTo(double, boolean)`; `onPositionState` (duration,
  position, playbackRate).
- Build: keep the page's feature set per controlled session (reset on owner
  change/release); advertise `ACTION_SKIP_TO_NEXT/PREVIOUS` only when declared,
  and route `onSkipToNext/Previous` (platform callback + notification actions) to
  the **current owner** session only. Optional (Blocked on owner #7a): ±10 s seek
  fallback when no track list exists. Position state → real seek bar with
  `ACTION_SEEK_TO` when `SEEK_TO` is declared. Consider a Stop custom action, as
  Android 13+ cards don't draw the notification's Stop. Fix BUG-023 in the same
  slice (owner OK, #7b). Artwork (`Image.getBitmap`) is a separate, later
  item: check first whether Gecko fetches it and whether Shield applies.
- Audio is King: skip/seek never starts media in another tab, never resumes
  after Stop, process death or restore; stale callbacks after tab close do nothing.
- Void Browser (I2P) is a **visual reference only** — separate project; don't copy its code.
- Acceptance: fixture page with `navigator.mediaSession.setActionHandler`
  (`nexttrack`/`previoustrack`/`seekto`) logging each action to the fixture
  server; `adb shell cmd media_session dispatch next` / `previous` reaches the
  page (server log); a page without handlers shows no ⏮/⏭ (or seeks, per #7a);
  real YouTube playlist/up-next check; quick-settings screenshot; full connected
  suite; **owner-confirmed** on the lock screen with the screen off.

Previous default task, now delivered: normal address/title/order/selection
restore with lazy page loads; three-tab background process-kill acceptance PASS.
See `docs/SESSION-RESTORE.md`. Page history/forms/scroll are not restored.

Then: private tabs with real isolation, filter updater, a downloads
list and background-safe long downloads. Full private UI/storage isolation, filter updater
and further media milestones remain open. BFCache/history
without a network request needs explicit count/lifecycle coverage.

## 8. Safety notes

- **2026-12-25 evening:** the sideways test turns only the app's own window; no phone setting was changed. Pixel 10 not
  used.

- **2026-12-25 later:** only the debug app on the Pixel 9a was installed over and driven, by the suite runner. Phone never
  locked or slept; the Pixel 10 was only read.

- **2026-12-25:** only the debug app on the Pixel 9a was installed or driven; the Pixel 10 was only read. The share sheet was
  closed with Back, no app was picked. For the BUG-125 comparison the app source was reverted by patch and restored; the
  restore was compared byte for byte.

- **2026-12-15:** daily app: one install-over (`adb install -r`) and one cold launch, read through its own PID log
  only; no screenshot, page input, data clear or uninstall. `pm clear` used on the throwaway canary package only.
  Signing key used from its existing folder outside Git; nothing pushed. E: drive not touched. The D: backup copies
  the repo (with `local.properties` and `logs\personal-release`, as the 2026-12-13 backup did) but not the signing key.

- **2026-12-05:** only the debug app was driven (focused suite runs). `PrintSelectionTest` opens Android's print
  dialog, which defaults to the owner's saved network printer; the test never taps the dialog's Print and
  cancels with Back. It does not screenshot the dialog (it shows saved printers). The one dialog screenshot
  from development is only in ignored `logs/print-selection-run3/`; don't quote its printer name or address.

- **2026-12-01:** only the debug app was driven (VIEW intents to `192.168.88.1`, screenshots, two focused
  suite runs). Router probed read-only from the PC (TCP connect to 80/443); no credentials typed by the agent.
  Gecko sources for `FIREFOX_161_0_BUILD1` were fetched into the session scratchpad only.

- **2026-11-26 final:** daily app: one install-over (`adb install -r`) and one cold launch, read through its
  own PID log only; no screenshot, page input, data clear or uninstall. `pm clear` used on the throwaway
  canary package only. Signing key used from its existing folder outside Git; nothing pushed. The POM init
  script lived in the session scratchpad, not the repo.

- **2026-11-26 later:** read the debug profile's history/bookmarks read-only to count YouTube host names
  only; no titles or other addresses recorded. One tap and `input text you` in the debug app on the owner's
  debug profile, no Go; the field was left showing the completion for the owner to see.

- **2026-11-26:** debug app only: install-over by the runner, leave-installed, profile guard unchanged in
  every run; the tests put the owner's search settings back (provider, rows, inline switch). The idle Gradle
  daemon was stopped before the full run (5.5 GB free PC memory). No uninstall, data clear, settings change,
  global log clear, release build or key use. Fixture logs stay in ignored `logs\`.

- **2026-11-24:** daily app: one install-over (`adb install -r`) and one launch, read through its own PID log
  only; no screenshot, page input, data clear or uninstall. `pm clear` was used on the throwaway canary package
  only. `F:\VOID HORIZON Install Kit` is the desktop kit; it was not touched.

- **2026-11-05:** agents announce before doing anything on the phone and never lock or sleep it. On the daily
  app this session: Check for updates, opening and closing panels, Tools, the smoke's own New Tab, and closing
  the acceptance fixture tab. A failed smoke run left its New Tab open; a one-off script closed it, and the
  selected tab may have moved to a neighbour that one time. Tab labels never entered reports. No uninstall,
  data clear, key use or setting change. The daily profile is now the owner's real browsing: run anything
  that adds History or tabs there only with their approval.

- **2026-11-04:** all fixture logs/screenshots and research JS remain ignored/local.
  No daily-release install, signing-key use, clear-data or uninstall. Completed host
  diagnostics restored exact debug session/history and checked all four protected
  files. Each runner removes only its own port mappings. No private owner browsing
  content or device serials enter committed files. Automatic phone locking stopped
  after owner feedback; host helper now defaults to background-only.

- **2026-11-03 close:** BUG-104 device work used only the canary package, cleared before and after,
  with install-over including a debuggable downgrade (`-d`). Release app not touched; no worktree left.

- **2026-11-03 final:** no uninstall, data clear or key replacement. On the daily app, beyond the
  launch, the only input was opening the Shield panel, scrolling it, tapping **Check for updates**
  (approved `easylist.to`) and pressing Back. No page input; a UI dump was filtered to panel text.
  The Gradle daemon was stopped once idle (`--status`), since low PC memory killed one canary run.
  The earlier note about leaving it running is superseded. The killed canary run ended with about
  3 GB free of 23.7 GB; check PC memory before long runs and stop an idle daemon first.

- **2026-11-03 (earlier):** the killed canary run left its app in the foreground with data in place; only
  `com.voidhorizon.browser.canary` was then cleared, its approved isolation step. Release and
  debug apps were not stopped or cleared by that step. A Gradle daemon (about 3 GB) may still be
  running on the PC; it was not stopped, as `--stop` could affect other Gradle work. Another
  app's paused media session was present and was not touched. No mappings or settings changes.

- **Daily update:** no uninstall/data clear/key replacement. Existing daily profile kept
  via same-key update; no claim of byte-hashing the nondebuggable release profile. No
  owner-profile fixtures/input; basic launch only. Same signing material stays outside
  Git; APK/R8/preflight records are ignored/local. Canary isolation PASS; its data cleared,
  no project reverse mappings or remote UI/screenshot temporaries left.

- **Final:** protected profile and preference checks PASS; no project mappings or
  recovery copies left. APKs retained, no uninstall/wipe/settings change. Screenshots
  are normal synthetic fixtures only, local and ignored. No new endpoint/dependency/
  permission or native/page messaging bridge. Personal release 0.1.6 unchanged.

- **Slice 12:** install over only, retain APKs; recoverable page-display preference
  isolation in no_backup, synthetic fixtures only, no automatic page reload or media
  lifecycle change. No new dependency/endpoint/permission or personal release action.

- **2026-10-31 Codex:** no new app dependency/endpoint/permission; no signing or daily
  release change. Install-over only, profile guard, owned fixture cleanup and retained
  APKs. PDF contents are not claimed to be inspected; strict URL policy remains intact.
  Final profile guard PASS, no mappings/recovery copies left; normal synthetic PDF
  screenshots remain ignored/local. No private screenshot or owner browsing export.

- **2026-10-31 evening:** fixture ports and mappings were owned and removed by the runner; the
  canary script cleared only its own package. No uninstall, profile clearing, settings change,
  signing, release build or publishing. Canary screenshots stay in ignored `test-results`. The
  new `youtubeAds` preference is covered by the run guard; an interrupted run keeps a verified
  recovery copy in the existing guard location.

- **2026-10-31:** all original partial changes preserved and completed. The untracked
  temporary diagnostic is retained as ignored `logs/claude-TempBoldDiag.kt.txt`, not
  committed or discovered as a test. No profile clearing, uninstall, system settings,
  other-app UI, signing, release generation, publishing or artwork regeneration.
  Every device operation selects the authorized USB target. The runner owns only
  fixture ports 8711–8718, 8720, 8723, 8724; 8719 stays unlistened. Each completed batch
  removes only its mappings and stops its own helpers. Final batch cleanup confirmed:
  no reverse mappings or owner-recovery copies remain; four protected files identical
  to the session's first baseline. Fixture screenshots remain local test artifacts.
  Logs/XML/screenshots remain local and ignored. No owner keys or browsing data committed.

- **2026-10-30 Slice 7c:** installed over debug only with the leave-installed flag;
  no wipe/uninstall, owner account action, system setting, artwork regeneration,
  new dependency/source, release key/build or publishing. Four protected profile
  hashes match before/after all completed batches. Original Strict/list-choice
  keys restored and verified; session/download/filter-choice guard copies absent.
  Fixture helpers exited and zero listeners on reserved ports 8711–8719, 8720,
  8723/8724; zero project reverse mappings. Panel screenshot and known synthetic
  licence/HTTP cache images removed from the phone; ignored local logs/images
  retained. Other existing test diagnostic captures were not deleted. Phone media
  state NONE after cleanup; personal package still reports 0.1.5. No new owner
  edits appeared; the interrupted session's tracked/untracked work was preserved
  and completed. First two partial/failed reports remain as evidence, never PASS.

- **Slice 4:** all phone batches used debug install-over with leave-APKs-installed and
  profile guards. No release install/signing, data wipe, log clear or phone setting change.
  All runner mappings/listeners cleaned; performance reader stopped. Public fixture
  screenshot retained only under ignored logs; phone copy deleted. Desktop repo untouched.

- **2026-10-29 Codex:** tests use guarded debug install-over and synthetic loopback
  pages. Clipboard saved/restored in copy tests; share chooser cancelled without a
  recipient. Release 0.1.4 was inspected read-only; no signing/rebuild/reinstall.
  No owner profile clear, global log clear, phone setting change or desktop repo edit.
  All runner-owned mappings removed and loopback servers stopped. Public synthetic
  screenshot stays under ignored logs; its phone copy is removed after inspection.

- **2026-10-29 afternoon:**
  - **Clipboard:** the copy tests save the phone's clipboard (read only in memory, never
    logged) and put it back after each test.
  - **Phone files:** screenshots went to the debug app's own external files folder and were
    removed afterwards.
  - **Cleanup:** every run used leave-APKs-installed. The profile was unchanged in all five
    full runs. Mappings were removed by port and fixture servers stopped.
  - **Rule slip, recorded:** the agent ran `adb logcat -c` once before the repro. AGENTS.md
    prefers PID-scoped or time-scoped logs instead (`logcat -T`, `--pid`). Don't clear it.
  - **Full runs:** each takes about 10 minutes and must use a new `--output` folder.

- **2026-10-29:**
  - Every phone run used the debug package with leave-APKs-installed. Profile hashes were
    unchanged in both full-suite attempts. The project's own reverse mappings were removed
    one by one, and the fixture servers were stopped.
  - Temporary repro and screenshot tests were deleted before commit. The phone's
    `/data/local/tmp` screenshots were removed.
  - **Rule slip, recorded:** the agent once used a Bash heredoc (it wrote nothing) and once a
    multi-line `python -c`, in read-only result listing. Use script files (Write) instead.
  - The first full run was killed by the host for low PC memory. If that recurs, close heavy
    PC apps, or stop the Gradle daemon between runs.

- **2026-10-25 evening:** every phone batch used the guarded runner: debug package only,
  leave-APKs-installed, no uninstall, clear or settings change. Four profile hashes were
  unchanged in all 9 batches. Runner-owned mappings were removed and fixture processes
  stopped. The streamed logcat helpers (tag/event filtered, no URLs) were stopped and kept
  under ignored `logs\bug035-045\`. Shell probes are read-only (`ps`, `dumpsys activity
  processes <pkg>`).

- **2026-10-25:** all phone batches targeted the selected debug package with
  leave-APKs-installed; no uninstall/data clear/settings change. Saved session,
  bookmarks, download journal and History bytes unchanged across the entire session.
  Personal release 0.1.2 and its signing material untouched. All six fixture
  processes stopped; own reverse mappings removed, reserved 8719 remained unused.
  Evidence/synthetic scratch helpers remain ignored under `logs/`; no serial,
  private browsing content, key or password added to committed files.

- **Npm upstream acquisition:** phone read-only; no owner-profile reads or writes.
  PC downloads only from validated `codeload.github.com` commit URLs; no new app
  endpoint/dependency. Archives stay unextracted under ignored logs. No upstream
  script/install/build was executed. No key, release package or published artifact.

- **Source/provenance slice:** phone read-only, no profile data read or changed.
  No app endpoints/dependencies, signing key, release package or publishing. Only
  host registry version metadata fetched explicitly: HTTPS, no cookies/auth/proxy/
  redirects, 2 MiB/20s bounds. Original source was not fetched/executed. Scratch
  metadata/inventories/reports stay ignored under logs; output is no-overwrite.
  No helper/server/ADB mapping created. Disposable synthetic test folders are
  checked within project logs before cleanup. Owner rotation-audio PASS retained.

- **Landscape:** install-over only, no wipe/uninstall/signing/release or profile
  edits. Existing run guards preserve the owner session/download ledger and remove
  test-owned History visits. Four protected files hashed before/after. Scratch
  evidence remains ignored under logs. Ports 8711/8712/8719 and the two fixture
  processes were project-owned for this slice. Final cleanup: all three mappings
  removed on the selected device; both verified fixture processes stopped; no
  listener remains on those ports. Evidence files retained, no background helper.

- **2026-10-18 source-bundle slice:** phone read-only. No app/profile/engine/list/
  artwork, permission, settings, signing or publishing change. Artifacts, fresh npm
  caches and replay copies are under ignored `logs/source-inputs/`; tools refuse
  existing replay directories and differing existing archives. No background
  helper/server or ADB reverse mapping was created. Only disposable test-owned
  directories are cleaned by tests; replay evidence is retained for inspection.

- **2026-10-18:** all installs are over the existing debug identity with
  `leaveApksInstalledAfterRun=true`; no wipes/uninstalls, signing changes, system
  settings, account actions, other-app UI input, artwork or publishing. Test
  capability queries are synthetic; no owner grants are requested. Each completed
  run compares saved-tab/bookmark/download/history SHA-256 before/after. The final
  connected script owned only loopback ports/reverse mappings 8711–8718 and its five
  verified Python server PIDs; all cleaned in `finally` and verified absent.
  `vh-permission-startup.png`, `vh-http-warning.png`, `vh-licences.png` and
  `vh-licence-text.png` synthetic cache captures removed. No owner recovery copy remains.
  Comma-separated class selection executed only the first class in the observed
  run; use one explicit class and inspect XML counts, or run the unfiltered suite.

- **2026-10-15 night (Claude Code):** install-over only; no clears/uninstalls, settings, other-app
  input or agent `input` events. **New with BUG-053:** during a connected run `files/profile/session.json`
  is absent and the owner's tabs live only in `cache/vh-owner-session.json`. If a run is killed,
  the app opens on a blank tab; the next **completed** run restores the copy (or, with the app
  stopped and after checking the copy is valid JSON: `run-as com.voidhorizon.browser.debug cp
  cache/vh-owner-session.json files/profile/session.json`). Never delete that cache file by hand.
  The pre-fix restart run added one visit to the owner's real `m.youtube.com` History entry
  (left untouched). `HttpExceptionTest` leaves `cache/vh-http-warning.png` and `LicencesTest` leaves
  `cache/vh-licences.png` / `vh-licence-text.png` (synthetic, for agent inspection; the status bar
  may show the owner's notification icons — keep local, never commit); all removed after the runs.
  Licence source downloads live in ignored `logs/licence-src/`.
  Five verified fixture servers stopped, mappings 8711–8718 removed with `--remove`.

- **2026-10-15 afternoon (Claude Code):** install-over only; no clears/uninstalls, settings,
  other-app input or agent `input` events (instrumented tests only). A temporary fixture-host-only
  trace (`VHDiag52`, synthetic `.vh-http.invalid` URLs) was added to the working tree for two
  phone runs, then removed; never committed. Real site used by the opt-in test: `example.com`
  in normal + private tabs (normal visit lands in History). A killed host-side run does **not**
  stop the phone's instrumentation: wait for the app process to exit before judging profile
  state. Synthetic `cache/vh-http-warning.png` removed. Amazon Music session left untouched.

- **2026-10-15 HTTP implementation:** install-over only, no clears/uninstalls,
  phone settings/other-app input, signing/release APK, artwork or publishing.
  Fixture TLS certificate was generated under ignored logs only, never trusted or
  installed. All screenshots/XML/logs remain ignored; synthetic screenshot removed
  from phone cache, failed external copy created no retained file. Session-owned
  loopback ports 8711..8718 and targeted reverse mappings all cleaned up; five
  verified Python servers and Shield launcher stopped. App stopped with launcher
  focused, USB battery 80%. Owner normal session/download/bookmark guards passed;
  final safe performance run also kept history hash identical and left no recovery
  files. Private requests are not URL-logged. Do not interpret older historical
  one-navigation or pending-scope wording as current behavior/authorization.

- **2026-10-15 HTTP audit:** phone read-only; no exception, engine-pref, certificate,
  cleartext or permissions change. Upstream sources downloaded as text to ignored
  logs, never executed. No fixture servers/mappings, screenshots, profile writes,
  signing/release builds, artwork or publishing. Findings are static API evidence,
  not claims of runtime scope/expiration or observed HTTP leaks.

- **2026-10-15 BUG-049:** fix supersedes the prior do-not-run warning. All failure
  injection used fake ADB; no corrupt backup was planted on the phone. The successful
  phone run only used this app's private files and focus-guarded Home events, with
  no playing media. Owner session/downloads/bookmarks/history hashes match before/
  after. App stopped, no recovery files, mappings or fixture servers created. No
  install, settings, other-app input, release signing/build, artwork or publishing.
  If interrupted later, validate retained bytes before manual recovery; the older
  unconditional `cp` recovery example below is not sufficient validation.

- **2026-10-15 Codex catch-up:** BUG-049 supersedes unconditional trust in the
  performance tool/manual backup-restoration advice below: verify a backup before
  copying it, and do not run the current performance script. No real profile was
  touched in this session. Mock harness/shim and synthetic reports are local under
  ignored `logs/`; do not treat their fixture values as phone performance evidence.
  No installs, app stops, input, data clears, new mappings, signing or publishing.

- **2026-10-15 Claude Code:** install-over only; no clears, uninstalls, settings changes or
  other-app input. Agent input: only `KEYCODE_HOME` key events from `Measure-Performance.ps1`,
  each after confirming VOID HORIZON was the focused window; `am force-stop` of this app only.
  The perf script set the owner's `session.json` aside (cache/vh-perf-session.json) and restored
  it SHA-256-identical; no backup remains. Owner session/downloads/bookmarks hashes identical
  before and after all runs. If a perf run is ever killed midway, recover with the app stopped:
  `run-as com.voidhorizon.browser.debug cp cache/vh-perf-session.json files/profile/session.json`
  (the script refuses to start while that backup exists). Fixture mappings 8711–8715 removed and
  this session's four fixture servers stopped at session end. Audit worktrees removed.

- **2026-10-15 accessibility:** install-over only, no clears or
  uninstalls; no system settings, other-app input, signing, release, artwork or
  publishing. App-only 280dp / 2x overrides and Activity landscape test restored.
  Existing session/download run guards active. Project fixture servers listed
  in ignored logs/a11y-helper-pids.txt; all four verified server children and their
  launchers stopped, zero listeners on 8711–8715. Five targeted mappings removed.
  Phone screenshots a11y-narrow-tools/a11y-landscape removed from app external
  test-failures; local copies/XML stay ignored. Session/journal guards restored
  owner bytes; no owner file/profile/sign-in was cleared.

- **2026-10-14 — Codex downloads list:** profile retained; no clear,
  uninstall, system settings, other-app input, signing, release build, artwork
  regeneration or publishing. Fixture servers are session-owned hidden helpers
  recorded in ignored `logs/manager-helper-pids.txt`; all four verified Python
  server children and launchers stopped, zero listeners on 8711–8715; five targeted
  mappings removed. Phone fixture screenshot removed. Test screenshots/XML stay local.
  BUG-039 prevents prefix deletion; BUG-041 adds a recoverable journal snapshot
  at `cache/vh-owner-downloads.bin` (first byte presence flag, then original bytes).
  No guard backup remains now. If a future run is killed, preserve that backup
  for the next completed run's recovery. Cleanup initially refused a trailing-space
  command-line mismatch; full command lines and parent IDs were verified before
  stopping only this session's helpers. No unrelated process was stopped.

- **2026-10-14 late night:** manual `am start` intents add real tabs/History to the owner's
  profile. Back up `files/profile/session.json` with `run-as … cp` first and restore it with
  the app killed (done; hash verified, backup removed). Agent sent no `input` events. Old
  spike patch scripts are **not idempotent** and write without `patch_support`; never run
  them in bulk (two files were restored to HEAD this session).

- **2026-10-14 night (Claude Code):** installed over; no clears, uninstalls, settings
  changes or other-app input. The agent sent no `adb shell input` events; only instrumented
  tests inside the app. A camera app was briefly in front mid-session (owner's use); the
  agent did not interact. Startup now removes Gecko's stored site-permission records of the
  app-answered types from the owner's profile (intended; they were only denials, and
  fixture/test records). Port **8715** now also serves `kind=location`. All mappings removed,
  servers stopped. A test that fails midway in `storedAllowIsRemovedBy…` could leave a
  planted ALLOW for `http://localhost:8715`; the next app start removes it.

- **Codex continuation:** no owner edits, profile clearing, uninstall, signing
  work, release build, artwork regeneration, other-app input or publishing.
  Session guard preserves owner's saved tabs. Fixture ports 8711–8715 currently
  **unmapped**, with **zero remaining listeners**; only the verified helpers from
  this session were stopped. 8715 is newly reserved for capture permission fixtures.
  Own phone screenshot/UI temp files removed. Final focus-guarded Back closed the
  permission sheet; no system permission approved by automation. Local logs/screenshots
  remain ignored. UID self-traffic clean-tab attribution, positive hardware capture,
  TalkBack/large-font variations and release/R8 are NOT RUN in this slice.

- **2026-10-14 (Claude Code):** installed over (no clears/uninstalls); OwnerSessionGuard restored the
  owner's saved tab (m.youtube.com) after the runs. The fixture list channel was reset after every
  FilterUpdateTest; the live channel now holds the owner's real easylist.to update (intended, approved).
  The owner's **Automatic updates** setting was toggled by the panel test and restored (verified). Agent
  UI input: one tap opening the Shield panel, one swipe, two "Check for updates" taps, all
  focus-guarded; a third tap was **refused** by the guard (notification shade in front), and no input
  was sent after that. Port **8714** is now reserved for the list fixture origin; mappings 8711–8714
  removed and servers stopped. A connected run killed midway could leave the fixture channel active.
  It contains full copies of EasyList/EasyPrivacy (+1 marker rule), so protection stays complete, and
  the next live update or test run replaces it.

- **Earlier Codex session:** `a100041` installed over the existing debug-signing
  identity; owner cookies/sign-in/bookmarks retained. No profile clear, uninstall,
  settings change, other-app input, release build, artwork change or publish.
  Saved normal tabs restored by the existing listener after completed runs; the
  previously left fixture tab was preserved. Process-death harness only created
  its own private fixture, which is now gone. A focused tab-switcher tap was the
  final manual input; app is in front on the normal switcher, no private tabs/media.
  Project phone temp UI/screenshot files and mappings 8711–8713 removed; fixture
  helpers stopped. Local evidence remains ignored. Release/R8, real renderer death,
  private rotation/split screen and sensory checks are still unverified.

- **2026-10-13 late afternoon:** connected runs now restore the owner's saved tabs only
  when the run **completes**; a killed run leaves the tests' tabs, and the copy in
  `cache/vh-owner-session.json` is restored by the next completed run. Keep the single
  `listener` (comma lists drop entries). The agent cleared the phone's main logcat
  buffer once (`adb logcat -c -b main`), against AGENTS.md §7; no data lost, use
  time-bounded `logcat -d -T` instead. End state: VOID HORIZON not in front, nothing
  playing, 0 reverse mappings, fixture servers stopped, no failure captures left on the
  phone. Debug build of `b902076` installed (installed over by the connected runs).

- **2026-10-13 afternoon:** the app's restored selected tab is a real YouTube watch
  page (owner profile); tests open their own tabs and leave it alone. Debug build of
  `62545b0` installed over (Shield 0.4.3); no clears/uninstalls. Fixture visits from
  the runs are removed by `FixtureHistoryCleanup`. Mappings 8711–8713 removed with
  `--remove`, both fixture servers stopped, no phone temp files. Volume-key presses
  during the first test run show someone was handling the phone; the agent sent no
  `adb shell input` events this session (only instrumented tests inside the app and
  one package-scoped launch by `Watch-UidSockets.ps1 -Launch`). Local-only evidence: `logs\full-run2\`, `logs\*.txt`.
- Gecko match patterns cannot contain a port: debug fixture registrations must use
  `http://localhost/<path>*` (the Node test enforces this).

- **2026-10-13 incident (Claude Code):** during a scripted address-bar check,
  another app (`com.alarm.alarmmobile.android`, login screen, secure window so
  screenshots are black) came to the front. The agent's last input
  (`input text https://www.iana.org/help/example-domains`, Enter, one tap at
  300,377) may have gone into it. No password or personal data was typed. The
  agent stopped all phone input on discovery. Owner asked to check (Blocked #9).
  Lesson: before each scripted `input` batch, confirm VOID HORIZON is the
  focused window (`dumpsys window | Select-String mCurrentFocus`).
- 2026-10-13 agent-visible traces in the owner's profile: ~10 s of a YouTube
  music video played and stopped (watch page loaded in the selected tab); a
  diagnostic build is installed; the History list currently holds agent fixture
  visits (localhost, example.com/.org/.net) — delete them in History or with
  Clear history if you prefer. Reverse mappings 8711–8713 removed, fixture
  servers stopped, no phone temp files.

- Current Codex session: no owner edits existed at startup; no profile clear,
  uninstall, settings change, other-app interaction, icon regeneration, release
  build or publish. Cookies/sign-in/bookmarks preserved. Connected tests always
  used `leaveApksInstalledAfterRun=true`; raw XML/logs remain ignored.
- Current final UI: one New Tab, nothing playing. Saved schema contains one
  blank normal tab. Only the agent's `newtab tabpop` fixture tab was closed through
  the switcher. `cache/vh-restore-original.json` was removed after successful
  harness recovery. Project screenshots' phone temp file was removed; reverse
  mappings 8711/8712/8713 removed. Both verified project fixture helpers stopped;
  zero listeners on those ports. No harness backup or screenshot temp remains.

- Never uninstall or clear app data without a human gate (the one-time debug
  clear was approved and is done). Connected tests always with
  `leaveApksInstalledAfterRun=true`.
- `Invoke-AppCase.ps1` sends a hardware Enter → the phone leaves touch mode;
  tap the screen to restore before touch-sensitive tests.
- Fixture mappings: only `adb reverse --remove tcp:8711` / `tcp:8712` / `tcp:8713`.
  **None active now**; both project fixture helpers stopped and 0 listeners remain.
  Port **8719** is reserved as never-listened (LoadErrorTest's refused connection).
- **The app's normal profile now holds the owner's YouTube/Google sign-in**
  (owner logged in 2026-10-12). Never clear app data, uninstall, or drive
  account actions (like, subscribe, comment) in tests. Screenshots of signed-in
  pages and the notification shade stay local and are not quoted; two shade
  screenshots that captured an unrelated Gmail notification were deleted.
- Session end: app in front on a New Tab, nothing playing, fixture servers
  stopped, 0 reverse mappings, 0 project temp files on the phone. **One file left
  on purpose:** `Download/report.txt` (320,000 bytes of fixture text, created by
  the debug app) for the owner's Files-app check; delete it afterwards (Files
  app, or ask the agent: it is this app's own MediaStore entry). Downloads tests
  delete only entries this app created; never list or touch other Download files.
- Earlier this session: phone left in the app on the local scriptlet fixture page (servers now stopped,
  so a reload will fail with the new notice), Shield on, touch mode true. The
  app's normal profile has history for m.youtube.com (a Short from a mis-aimed
  agent tap; Despacito and Shape of You watch pages), badssl/neverssl test pages;
  no sign-in. The owner unmuted media mid-session: the two YouTube checks were
  briefly audible (~10 s each), then stopped by navigating away (0 started
  players). Localhost fixture site was restored to On by the tests. Pulled
  screenshots, UI dumps and logs remain local/ignored; phone temp files removed.
- Driving tip: `input tap 300 377` (Shield strip text) is a safe spot to restore
  touch mode; y≈2200 lands on page content (it opened a YouTube Short). On a
  watch page the play button is at about (538, 1103); YouTube does not autoplay.
- `Watch-UidSockets.ps1` requires a session-local `$env:ANDROID_SERIAL`; never
  commit or paste the serial.
- Manual taps paused when the owner showed the notification shade, then resumed
  after their “ready”. Automatic approval review later rejected an optional
  touch-mode-restoration tap; it was omitted. A subsequent read-only query
  observed touch mode already true. No system-setting change was used for tests.
- `dumpsys netstats` / `ps -A` output contains the owner's Wi-Fi name and
  other apps — use the byte/socket scripts, never paste raw output.
- Gecko `MOZ_LOG` files can contain API keys in URLs — local only.
