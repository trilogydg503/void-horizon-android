# Personal APK installation

Owner scope (2026-10-23): local installation across the owner's own devices.
Keep the existing Play-services passkey support and third-party licence notices.
There is no store upload or public distribution in this scope. The source code is public since
2026-12-21 (GPL-3.0-or-later); the APKs are not published. Revisit source-offer
wording and source delivery before sharing outside your own devices: [`PUBLIC-RELEASE.md`](PUBLIC-RELEASE.md).

The release package is `com.voidhorizon.browser`, separate from the debug app.
It starts with its own profile; there is no automatic sign-in or bookmark transfer.
Requires ARM64 Android 8.0 or later. Tested on the Pixel 9a (Android 17); 0.1.18 was also
installed on a Pixel 10 (Android 17) on 2026-12-16. Step-by-step install on any of your devices:
[`INSTALL.md`](../INSTALL.md).

Build using Android Studio's JDK and the checked-in Gradle wrapper:

```powershell
$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'
.\gradlew.bat :app:assembleRelease
python tools\release\sign_personal_apk.py --input app\build\outputs\apk\release\app-release-unsigned.apk --output logs\personal-release\Void-Horizon-0.1.0-arm64.apk --key-directory "$env:USERPROFILE\.void-horizon-android-signing"
```

The signing helper generates a unique key once and reuses it. It keeps the key and
generated password outside Git, with an owner-only directory ACL. Keep an encrypted
offline backup of that whole directory: losing the key prevents installing compatible
updates over the existing app. Never commit it or share it with the APK.
`.\tools\backup\Backup-SigningKeys.ps1` (since 2026-12-16) makes that encrypted copy as
`signing-keys.7z` in the newest `D:\Void Horizon Android Backup\` folder, protected by a password
you choose and type yourself (see README, "Backup to D:").

Transfer only the APK to another device, open it and follow Android's installation
prompt. Android may require you to allow installations from the app opening that file.
Future releases must use the same signing key and a higher version code; install over
the old app. Do not uninstall to work around an update error.

Automation checks startup, Shield prevention, memory and traffic. Audible playback
and real YouTube ad behavior retain their stated limits; automated fixture results
do not prove what every live video or audio device will do.

## Personal release 0.1.20 — 2026-12-25 (installed over 0.1.19 on both phones, 2026-12-26)

Owner: "yes, merge, push, and build 0.1.20" (2026-12-25). Built from **`9d831a6`**, versionCode **21**, with the existing
personal key. Adds since 0.1.19: reliable next video in the background (BUG-125), Share buttons on pages (BUG-123), the date
picker sideways (BUG-124), and the app's own licence and source address in **Licences & notices**. Engine
(162.0.20261218144139) and Horizon Shield 0.7.2 unchanged; uAssets master at `7bc533580377` with YouTube +0/−0, not taken.

`logs/personal-release/Void-Horizon-0.1.20-arm64.apk` (main checkout), **219,398,030 bytes** (0.1.19: the same size).
SHA-256: `fd5de97079db534e41bcf0509481e75fb560faf3847f3ee641bfd89dee54f282`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.20/`.

- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **194 JVM**. Host 231/231,
  canary tools 24/24, `audit_release.py` PASS, notices current, prefs **26/26**.
- Shield `npm test`: 113 tests, 112 pass, 1 skipped (no cached lists in the worktree); that check run separately on the
  main checkout's lists: 34/34 bundled, 34/34 cached.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker. The signed APK holds none of the
  owner's personal details (account name, PC name, email, Windows user paths); the repository address is found, as intended.
- Debug gate (`logs/r0120-full` in the worktree): **301/301, 33/33 audits, restart 1/1**, debug profile unchanged.
- `preflight-0.1.20.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `9d831a6`.
- Live YouTube canary (`test-results/youtube-canary/2026-12-25_2017.json`, worktree): **5/5 PASS**.
- Fresh-profile self-traffic (canary, 60 s): the watcher could not match `199.232.145.91`; the phone's resolver maps both
  approved Mozilla settings hosts to it, as for 0.1.19. Attributed: **0 unapproved**. Delta 18,963,787 B in / 215,953 B
  out. PSS one sample: 768,566 KB / 5 processes (0.1.19: 763,316). Canary data cleared.
- Background autoplay, Pause and Share: **owner-confirmed PASS** on the debug app, 2026-12-25.
- Installs, 2026-12-26 (owner: "yes, install 0.1.20 on both phones"; Android 17 / SDK 37, nothing playing before):
  `adb install -r` **Success**, 0.1.20/21, installed APK SHA-256 equals the candidate, on both.
  - Pixel 9a: firstInstallTime unchanged 2026-10-23 15:42:09. Launch **device PASS (agent-observed)**: 199 ms cold start,
    `Shield active` with the saved Strict set (212,618 rules, YouTube ads on), nothing playing, no crash.
  - Pixel 10: firstInstallTime unchanged 2026-12-16 17:17:24. Launch **device PASS (agent-observed)**: 179 ms cold start,
    `Shield active` with the saved Strict set (211,922 rules, YouTube ads on), nothing playing, no crash.
  - Logs: `first-launch-0.1.20.txt`, `pixel10-first-launch-0.1.20.txt` (ignored `logs/personal-release/`).
- Owner checks on daily 0.1.20, both phones (tabs and bookmarks, YouTube playlist in the background, Share):
  **owner-confirmed PASS** 2026-12-26 ("all three checks pass on both phones").

## Personal release 0.1.19 — 2026-12-21 (installed over 0.1.18 on the Pixel 9a)

Owner: "there's an engine update out. lets get updated and run the gates" (2026-12-21). Built from **`c8c967f`** on
branch `claude/gecko-162.0.2` (GeckoView bump + version, on top of `main` `713ca93`), versionCode **20**, with the
existing personal key. Adds since 0.1.18: GeckoView **162.0.2** (162.0.20261218144139), a stability release with no
security advisory listed for it. Horizon Shield 0.7.2 unchanged; uAssets master at `0698ce2c6bdb` with YouTube
+0/−0, not taken.

`logs/personal-release/Void-Horizon-0.1.19-arm64.apk`, **219,398,030 bytes** (0.1.18: 219,479,950).
SHA-256: `6a83c416f305fc2502f68da2fcee71f6dcee69bf9a5fdf881e573e53aaf9c192`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.19/` (`mapping.txt` is byte-identical to 0.1.18's; its
`pg_map_id` equals the one in the new dex).

- **Audio backend changed** (Bug 2099037: cubeb AAudio asks `AudioManager` for sample rate and buffer size instead of
  opening a dummy stream), so the Audio is King checks are owner-confirmed before this goes on the daily app.
- Gecko bump routine: POM revision `b9752a64…` = `FIREFOX_162_0_2_BUILD1` = git `240969af…` (hg json-rev, Lando and
  GitHub agree); POM dependency set, `api.txt`, AAR file list, manifest and `proguard.txt` identical; `omni.ja` same
  4,103 entries, OneCRL dump refreshed, no Remote Settings collection added. Prefs **26/26** at that tag.
- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **191 JVM**, lint 0
  errors (28 warnings). Host **224/224** (after BUG-120). Canary tools 24/24. `audit_release.py` PASS. Notices current.
- Shield `npm test`: 112/112 on the older cached lists; 111/112 after the canary fetched EasyList 202612220135
  (BUG-121, a stale test case, not lost coverage); **113/113** after the fix.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- Debug gate (`logs/gecko1622-full`): **293/293, 33/33 audits, restart 1/1**, debug profile unchanged.
- `preflight-0.1.19.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `c8c967f` (first refused: BUG-120).
- Live YouTube canary (`test-results/youtube-canary/2026-12-21_1744.json`): **5/5 PASS**.
- Fresh-profile self-traffic (canary, 60 s): the watcher could not match `199.232.145.91`; the phone's resolver maps
  both approved Mozilla settings hosts to it. Attributed: **0 unapproved**. Delta 19,394,300 B in / 266,070 B out. PSS
  one sample: 763,316 KB / 5 processes (earlier fresh canary samples: 748,134 and 823,708). Canary data cleared.
- Audio check on the debug app (Pixel 9a): **owner-confirmed PASS** ("audio check passed, install 0.1.19 on the 9a").
- Install on the Pixel 9a: launcher in front, no started audio player before. `adb install -r` **Success** 17:56;
  0.1.19/20, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals the candidate.
- Basic launch **device PASS (agent-observed)**: 215 ms cold start (`am start -W`); `Shield active` with the saved
  Strict set (211,020 rules, YouTube ads on); nothing playing; no crash in the PID log (`first-launch-0.1.19.txt`).
  PSS: main process 266,673 KB; all 8 processes 789,216 KB (`Get-AppPss.ps1`). The samples in older entries are
  main-process only for 0.1.13 and are not labelled for later versions. No screenshot and no page input.
- Owner checks on daily 0.1.19, Pixel 9a (tabs and bookmarks, usual sites, background playback): **owner-confirmed
  PASS** 2026-12-21.
- Pixel 10 update (Android 17 / SDK 37): `adb install -r` **Success** 18:15, 0.1.19/20, firstInstallTime unchanged
  2026-12-16 17:17:24, installed SHA-256 equals the candidate. Launch **device PASS (agent-observed)**: 216 ms cold
  start, `Shield active` with the saved Strict set (210,243 rules, YouTube ads on), nothing playing, no crash
  (`pixel10-first-launch-0.1.19.txt`).
- **NOT RUN:** owner checks on the Pixel 10; Mozilla Bug 2102464 re-check on 162.0.2 (`RefusedWindow` workaround stays).

## Personal release 0.1.18 — 2026-12-15 (installed over 0.1.17)

Owner: "New engine update out. lets get it in. run the gates" (2026-12-15). Built from **`b96a716`** on branch
`claude/gecko-162.0.1` (GeckoView bump + version, on top of `main` `c6bb851`), versionCode **19**, with the existing
personal key. Adds since 0.1.17: GeckoView **162.0.1** (162.0.20261214154921; MFSA 2026-142, impact High:
CVE-2026-151049, invalid pointer in Layout: Generated Content, Lists, and Counters). Horizon Shield 0.7.2 unchanged;
uAssets master moved to `be7916f5b3af` with YouTube +0/−0, not taken.

`logs/personal-release/Void-Horizon-0.1.18-arm64.apk`, **219,479,950 bytes** (0.1.17: 219,418,510; the GeckoView
AAR grew 18,795 bytes, mostly `libxul.so`).
SHA-256: `4d96ea5f4a983ab5ea342f3ad4fb8347958e0a87297d250f7278b5f88349aa10`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.18/`.

- Gecko bump routine: POM revision `fdd738b6…` = `FIREFOX_162_0_1_BUILD1` / `FIREFOX-ANDROID_162_0_1_BUILD1` = git
  `ce6adfe3…` (hg json-rev and the GitHub tag agree). POM dependency set and `api.txt` identical to 162.0; AAR file
  list, manifest and consumer `proguard.txt` identical. `omni.ja`: same 4,103 entries; pref defaults change only for
  WebRTC SDP parsing and `media.peerconnection.allow_old_setParameters`; OneCRL dump refreshed; no Remote Settings
  collection added. `check_gecko_prefs.py --ref FIREFOX_162_0_1_BUILD1` **26/26**.
- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **191 JVM**, lint 0
  errors (26 warnings). Shield `npm test` **112/112** (incl. YouTube Layer 1). Host **223/223**. Canary tools 24/24.
- `audit_release.py` PASS; licences **0 undeclared**; notices regenerated with `--gecko-tag
  ce6adfe35a9021167733ceda961c17a59df8928b` (exact revision, BUG-118 rule) and `--check` current. Only the GeckoView
  entry changed; APKs rebuilt afterwards and checked to carry the new notices.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- Debug gate (`logs/gecko1621-full`): **293/293, 33/33 audits, restart 1/1**, debug profile unchanged.
- `preflight-0.1.18.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `b96a716`.
- Live YouTube canary on GeckoView 162.0.1 (`test-results/youtube-canary/2026-12-15_1625.json`): **5/5 PASS**.
- Fresh-profile self-traffic (canary package, data cleared by the canary script, launch, 60 s): one endpoint the
  watcher could not match, `199.232.145.91`; the phone's resolver maps both approved Mozilla settings hosts to it
  (`mozilla.map.fastly.net`, checked again). Attributed: **0 unapproved**; also seen
  `content-signature-2.cdn.mozilla.net` and `ublockorigin.github.io`. `Get-UidTraffic.ps1` delta 17,107,821 B in /
  169,331 B out. Canary data cleared afterwards.
- Before install: daily app in the background, launcher in front, its media session inactive, no started audio
  player. `adb install -r` **Success**; 0.1.18/19, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK
  SHA-256 equals the candidate.
- Basic launch **device PASS (agent-observed)**: 319 ms cold start (`am start -W`); `Shield active` with the saved
  Strict set (210,375 rules, YouTube ads on); media session inactive; no crash in the PID log
  (`first-launch-0.1.18.txt`). One PSS sample: 327,905 KB. No screenshot and no page input.
- Owner checks on daily 0.1.18 (tabs and bookmarks kept, usual sites, private tabs, background playback):
  **owner-confirmed PASS** 2026-12-16 on the Pixel 9a ("9a also all working well"). The Pixel 10 fresh install
  was also owner-confirmed the same day.
- **NOT RUN:** Mozilla Bug 2102464 re-check on GeckoView 162.0.1 (`RefusedWindow` workaround stays).
- Known open in this build: none.

## Personal release 0.1.17 — 2026-12-08 (installed over 0.1.16)

Owner: "merge only. wait until next Geckoveiw engine update" (2026-12-07), then "There's a new engine update out. so
lets get it in and run the release gates" (2026-12-08). Built from **`737fd9e`** on branch `claude/gecko-162`
(GeckoView bump + version `5e1260a`, BUG-118 notices fix `737fd9e`, on top of `main` `e02bc8d`), versionCode **18**,
with the existing personal key. Adds since 0.1.16: GeckoView **162.0** (162.0.20261204170453; Firefox 162, MFSA
2026-136, impact High: 61 high, 0 critical) and Horizon Shield **0.7.2** (uBlock filters at uAssets `a8a93908669f`,
engines byte-identical to 0.7.1). uAssets master moved again to `f55aaaec744b` with YouTube +0/−0; not taken.

`logs/personal-release/Void-Horizon-0.1.17-arm64.apk`, **219,418,510 bytes** (0.1.16: 218,091,406; the GeckoView
AAR grew 602,027 bytes, mostly `libxul.so` and `omni.ja`).
SHA-256: `7b8dc2ba53ef105c8c6891e7b9e1b7641803380887a18a7fd4f2758546703e3b`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.17/`.

- Gecko bump routine: POM revision `9fa68de0…` = `FIREFOX-ANDROID_162_0_BUILD2` / `FIREFOX-ANDROID_162_0_RELEASE` =
  git `28eab01a…` (hg json-rev). POM dependency set identical; AAR file list and manifest identical; consumer
  `proguard.txt` adds `-keepnames` for Play-services FIDO Parcelables (a WebAuthn hang fix) and SnakeYAML.
  `api.txt`: `setKeepActive` returns `boolean`; experimental CVV-capture settings, `onTokenRejected`,
  `SessionPdfFileSaver.save(boolean)`, `proguardUuid` added — none used. `check_gecko_prefs.py --ref
  FIREFOX-ANDROID_162_0_BUILD2` **26/26**.
- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **191 JVM**, lint 0
  errors. Shield `npm test` **112/112** (incl. YouTube Layer 1). Host **223/223**.
- `audit_release.py` PASS; licences **0 undeclared**; notices regenerated with `--gecko-tag
  28eab01ab96ba4885f9f693a946bf027b7d15658` (BUG-118: the Android-only tag failed `LicencesTest`) and `--check`
  current. Only the GeckoView entry changed.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- Debug gate (`logs/gecko162-full-2`): **293/293, 33/33 audits**, `--restart-only` **1/1**, debug profile unchanged.
  The first run (`logs/gecko162-full`, on `5e1260a`) found BUG-118 (1 failure) and its runner was stopped by
  Claude Code for low PC memory; rerun after the owner's "go".
- `preflight-0.1.17.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `737fd9e`.
- Live YouTube canary on GeckoView 162 (`test-results/youtube-canary/2026-12-08_1133.json`): **5/5 PASS**.
- Fresh-profile self-traffic (canary package, data cleared by the canary script, launch, 60 s): one endpoint the
  watcher could not match, `199.232.145.91`; the phone's resolver maps both approved Mozilla settings hosts to it
  (`mozilla.map.fastly.net`, checked again). Attributed: **0 unapproved**; also seen
  `content-signature-2.cdn.mozilla.net` and `ublockorigin.github.io`. `Get-UidTraffic.ps1` delta 16,014,250 B in /
  182,360 B out. Canary data cleared afterwards.
- Before install: daily app in the background, launcher in front, media session inactive, no audio player for its
  UID. `adb install -r` **Success**; 0.1.17/18, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK
  SHA-256 equals the candidate.
- Basic launch **device PASS (agent-observed)**: 311 ms cold start (`am start -W`); `Shield active` with the saved
  Strict set (206,268 rules, YouTube ads on); media session inactive; no crash in the PID log
  (`first-launch-0.1.17.txt`). One PSS sample: 286,537 KB. No screenshot and no page input.
- **NOT RUN:** owner checks on daily 0.1.17 (tabs and bookmarks kept, usual sites, private tabs, background
  playback); Mozilla Bug 2102464 re-check on GeckoView 162 (`RefusedWindow` workaround stays).
- Known open in this build: none.

## Personal release 0.1.16 — 2026-12-05 (installed over 0.1.15)

Owner: "1. Print and save to .PDF and reading it works well! 2. Yes, make it print in a private tab. 3. Merge to
main and rebuild the daily app". Built from **`77e3a48`** on `main` (version only, on top of Print for selected
text `3491092` + private tabs / BUG-117 `beed352`), versionCode **17**, with the existing personal key. Adds since
0.1.15: **Print for selected text** in normal and private tabs (`docs/PRINT-SELECTION.md`). GeckoView 161.0.1
and Horizon Shield 0.7.1 unchanged (`Get-GeckoRelease.ps1` up to date; uAssets master at `cb49a9e14a80` with
YouTube +0/−0, not taken).

`logs/personal-release/Void-Horizon-0.1.16-arm64.apk`, **218,091,406 bytes** (0.1.15: the same; zip alignment
absorbed the change, while `classes.dex` grew 5,271,080 → 5,277,648 bytes and the R8 mapping lists the `print`
classes; `aapt2` shows versionCode 17 / 0.1.16).
SHA-256: `07674210bbf0e940e854d11f357074c6182607acc396e4b70665784e2780908e`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.16/`.

- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **191 JVM**, lint 0
  errors. Shield `npm test` **112/112** (YouTube Layer 1 cached 34/34). Host **223/223**. Canary tool tests 24/24.
- `audit_release.py` PASS; licences **0 undeclared**; `make_notices.py --gecko-tag FIREFOX_161_0_1_BUILD1 --check`
  current (no dependency change).
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- Debug gate on the release source (`logs/release-0.1.16-full`): **293/293, 33/33 audits, restart 1/1**, debug
  profile unchanged.
- `preflight-0.1.16.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `77e3a48`.
- Live YouTube canary on `77e3a48` (`test-results/youtube-canary/2026-12-05_1109.json`): **5/5 PASS**.
- Fresh-profile self-traffic (canary package, data cleared by the canary script, launch, 60 s): one endpoint the
  watcher could not match, `199.232.145.91`; the phone's resolver maps both approved Mozilla settings hosts to it
  (`mozilla.map.fastly.net`, checked again this time). Attributed: **0 unapproved**; also seen
  `content-signature-2.cdn.mozilla.net` and `ublockorigin.github.io`. `Get-UidTraffic.ps1` delta 16,633,569 B in /
  170,450 B out. Canary data cleared afterwards.
- Before install: daily app not running, launcher in front, no media session. `adb install -r` **Success**;
  0.1.16/17, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals the candidate.
- Basic launch **device PASS (agent-observed)**: 201 ms cold start (`am start -W`); `Shield active` with the saved
  Strict set (207,680 rules after the in-app list update, YouTube ads on); no media session; no crash in the PID log
  (`first-launch-0.1.16.txt`). One PSS sample: 338,161 KB. No screenshot and no page input.
- **Owner-confirmed PASS 2026-12-07** ("go all working well!"): tabs and bookmarks kept, Print → Save as PDF from
  a normal and a private tab, usual sites, background playback.
- Known open in this build: none.

## Personal release 0.1.15 — 2026-12-02 (installed over 0.1.14)

Owner: "2. Merge to main 3. There's a new engine update, lets get that in. 4. update the daily to the latest
bump". Built from **`9443ef6`** on branch `claude/gecko-161-1130` (GeckoView bump + version on top of `main`
`ccc3e3b`), versionCode **16**, with the existing personal key. Adds since 0.1.14: GeckoView **161.0.1**
(161.0.20261130185826; `Get-GeckoRelease.ps1` up to date), Horizon Shield 0.7.1 (Ghostery 2.20.3, uBlock filters
at uAssets `00e7663ed6f1`), BUG-114 (blank pop-ups open), BUG-115 (private window refusals no longer keep private
data), BUG-116. uAssets master moved again to `8292919a4fa4` with no YouTube rule change (+0/−0); not taken.

`logs/personal-release/Void-Horizon-0.1.15-arm64.apk`, **218,091,406 bytes** (0.1.14: 218,148,750).
SHA-256: `58bc9d0541e75efd723fbb2be6a52b7811f7e1970ac175ec783d602eb941d7ee`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.15/`.

- Gecko bump routine: POM revision `7a5e357c…` = `FIREFOX_161_0_1_BUILD1` (a desktop Wayland backout); no
  separate security advisory for 161.0.1 (MFSA 2026-131 for 161 was already in 0.1.14). POM dependency set and
  AAR manifest identical; no native or asset file added or removed. `check_gecko_prefs.py --ref
  FIREFOX_161_0_1_BUILD1` **26/26**.
- `lintDebug testDebugUnitTest assembleDebug :app:assembleRelease :app:assembleCanary` PASS, **182 JVM**, lint 0
  errors. Shield `npm test` **112/112** (incl. YouTube Layer 1). Host **223/223**. Canary tool tests 24/24.
- `audit_release.py` PASS; licences **0 undeclared**; notices regenerated for the new tag and `--check` current.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- Debug gate on the bump (`logs/gecko1611-full`): **288/288, 33/33 audits**, debug profile unchanged.
- `preflight-0.1.15.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `9443ef6`.
- Live YouTube canary on GeckoView 161.0.1 (`test-results/youtube-canary/2026-12-02_1007.json`): **5/5 PASS**.
- Fresh-profile self-traffic (canary package, data cleared by the canary script, launch, 60 s): one endpoint the
  watcher could not match, `199.232.145.91`; the phone's resolver maps both approved Mozilla settings hosts to it
  (`mozilla.map.fastly.net`), as for 0.1.14. Attributed: **0 unapproved**; also seen
  `content-signature-2.cdn.mozilla.net`. `Get-UidTraffic.ps1` delta 13,811,690 B in / 141,919 B out. Canary data
  cleared afterwards.
- Before install: daily app in the background, launcher in front, media session inactive. `adb install -r`
  **Success**; 0.1.15/16, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals the
  candidate.
- Basic launch **device PASS (agent-observed)**: 383 ms cold start (`am start -W`); `Shield active` with the
  saved Strict set (206,268 rules, YouTube ads on); media session inactive; no crash in the PID log
  (`first-launch-0.1.15.txt`). One PSS sample: 349,512 KB. No screenshot and no page input.
- **Owner-confirmed PASS** on the daily app (2026-12-02): tabs and bookmarks kept, usual sites, private tabs,
  background playback — "All working well and checks out".
- Known open in this build: none (BUG-115's engine bug is worked around; upstream draft `docs/UPSTREAM-BUG-115.md`).

## Personal release 0.1.14 — 2026-12-01 (installed over 0.1.13)

Owner: "Merge to main and then do the $popup rules next. Build the daily app last". Built from **`ab90d45`**
on branch `claude/shield-popup` (version bump and two audit/test fixes on top of BUG-113 `9e2a02a`, which sits on
`main` `e429ccf`), versionCode **15**, with the existing personal key. Adds since 0.1.13: BUG-110 router /
local-network pages, Paste and go, Appearance (Dark / Light / System default), Horizon Shield 0.6.0 (uBlock
filters, site scriptlets, procedural rules) and 0.7.0 (pop-up rules, BUG-113). Engine GeckoView
**161.0.20261118180411** (latest; `Get-GeckoRelease.ps1` exit 0). uAssets `f45385df3d73` and Ghostery v2.20.3
(`ubo-freshness.mjs` exit 2) not taken; still the owner's call.

`logs/personal-release/Void-Horizon-0.1.14-arm64.apk`, **218,148,750 bytes** (0.1.13: 213,433,789).
SHA-256: `26cd4821d9ccf404750da4b060cfcfb90d8f62da3662517c6cbefb0a9b217e23`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged, checked by
preflight). R8 evidence: `logs/personal-release/r8-0.1.14/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, **182 JVM**, lint 0 errors.
  Shield `npm test` **111/111** (incl. YouTube Layer 1). Host **223/223** after fixing the list-selection
  audit's own test, which still described the download plans before uBlock filters (broken since `5cd348a`).
  Canary tool tests 24/24. `check_gecko_prefs.py --ref FIREFOX_161_0_BUILD1` 26/26.
- `audit_release.py` PASS after one fix to the new BUG-113 check (recipes with EasyList off carry only uBlock
  filters' ~100 pop-up rules; the first threshold of 1,000 refused them).
- Licences **0 undeclared** (122 modules); `make_notices.py --check` **current**.
- Debug gate on the same app source (`9e2a02a`; the release adds only the version): `logs/popup-full-2`
  **281/281, 32/32 audits, restart 1/1**, debug profile unchanged.
- Release APK, unsigned and signed, **CLEAN**; canary control found every probe marker.
- `preflight-0.1.14.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `ab90d45`.
- Live YouTube canary on the release source (`test-results/youtube-canary/2026-12-01_1229.json`; the table row
  says `ab90d45+dirty` because only docs were uncommitted): **5/5 PASS**; no ad or refusal seen in these plays.
- Fresh-profile self-traffic (canary package, data cleared by the canary script, launch, 60 s): one endpoint
  the watcher could not match, `199.232.145.91`. The phone's own resolver maps both approved Mozilla settings
  hosts to it (`mozilla.map.fastly.net`); the watcher resolves the approved hosts with the PC's DNS, which gave
  other Fastly addresses. Attributed: **0 unapproved**; also seen `content-signature-2.cdn.mozilla.net`.
  `Get-UidTraffic.ps1` delta 23,749,257 B in / 254,239 B out. Canary data cleared afterwards.
- Before install: daily app not running, launcher in front, no media session playing. `adb install -r`
  **Success**; 0.1.14/15, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals the
  candidate.
- Basic launch **device PASS (agent-observed)**: 199 ms cold start (`am start -W`); `Shield active` with the
  saved Strict set (206,268 rules, YouTube ads on); the app's media session inactive, nothing playing; no crash
  in the PID log (`first-launch-0.1.14.txt`). One PSS sample: 341,647 KB. No screenshot and no page input.
- **NOT RUN / owner checks on the daily app:** tabs and bookmarks kept, Appearance, sites with Shield 0.7.0
  (pop-ups), background playback, release acceptance on the owner's profile.
- Known open in this build: BUG-115 (a private page's refused window to an app link, `.onion` or a blank
  address keeps private data until the app restarts; Shield's pop-up refusals avoid it), BUG-114.

## Personal release 0.1.13 — 2026-11-26 (installed over 0.1.12)

Owner: "works!! Now merge to main. run the release gates", then "Yes, rebuild daily" (asked during the
gate). Built from **`9d7ba2c`** on `main` (version only, on top of inline completion `1e47b42` and BUG-109
`d9ecac3`), versionCode **14**, with the existing personal key. Engine GeckoView **161.0.20261118180411**
and rules unchanged (uAssets `36fc9f83ebcf`, resources v2.20.1; uAssets `9d8bdc758097` and Ghostery v2.20.3
not taken).

`logs/personal-release/Void-Horizon-0.1.13-arm64.apk`, **213,433,789 bytes** (the same size as 0.1.12, with
a different hash; `aapt2` reads 0.1.13/14; cause of the equal size not examined, likely alignment padding).
SHA-256: `4c1a975dea30f78d4a96950840b0eee64b4a46ccf107de01c1351cc7ec3525ef`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.13/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, **169 JVM**, lint 0 errors.
  Shield `npm test` 17 + 95 (Layer 1: 34/34 bundled + 34/34 cached), host **222/222**, canary tool tests
  24/24, merged-release audit PASS, 26/26 engine prefs at `FIREFOX_161_0_BUILD1`.
- Licences **0 undeclared** (122 modules) and `make_notices.py --check` **current**, after a throwaway init
  script outside the repo put the release POMs and 3 parent POMs into the Gradle cache (same cause as 0.1.12).
- Debug gate on `main` at `2af6af7` (same app source as the release): `logs/release-0.1.13-phone-full`
  **271/271, 31/31 audits, restart 1/1**, debug profile unchanged. No full gate on the exact release build.
- Fresh-profile self-traffic (canary package cleared, launch, 60 s): **0 unapproved**; seen
  `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net`. `Get-UidTraffic.ps1`
  delta 24,757,499 B in / 312,113 B out (0.1.12: 22,786,968 / 237,788). Canary data cleared afterwards.
- Release APK, unsigned and signed, **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.13.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `9d7ba2c`.
- Live YouTube canary on the release source (`test-results/youtube-canary/2026-11-26_1745.json`): **5/5 PASS**;
  no ad or refusal seen in these plays.
- Before install: daily app not running, launcher in front, no media session playing. `adb install -r`
  **Success**; 0.1.13/14, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals
  the candidate.
- Basic launch **device PASS (agent-observed)**: 234 ms cold start from `am start -W`; `Shield active` with the
  saved Strict rule set (181,660 rules, YouTube ads on); no app media session; no crash in the PID log
  (`first-launch-0.1.13.txt`). One PSS sample: 278,080 KB (main process). No screenshot and no page input.
- **Owner-confirmed PASS (debug), 2026-11-26:** inline completion with Gboard: "works!!"
- **NOT RUN:** release acceptance on the owner's profile (needs the owner's yes), BUG-077 UI smoke, owner
  checks on the daily app (inline completion, profile kept, sites, background playback).

## Personal release 0.1.12 — 2026-11-24 (installed over 0.1.11)

Owner: "Yes, rebuild daily" (asked during the gate). Built from **`2f92850`** (branch `claude/gecko-161`),
versionCode **13**, with the existing personal key. Adds GeckoView **161.0.20261118180411** (Firefox 161,
MFSA 2026-131, impact High: 59 high, 0 critical; bump `0dec72f`). Rules unchanged by owner choice: uAssets
`36fc9f83ebcf`, resources v2.20.1 (uAssets `75d15d1703e9` and Ghostery v2.20.3 not taken).

`logs/personal-release/Void-Horizon-0.1.12-arm64.apk`, **213,433,789 bytes** (+4,616,345 vs 0.1.11; the
GeckoView AAR grew 2,001,328 bytes, mostly the dormant ANGLE libraries).
SHA-256: `e0d2e6a917a70bf4555c4d79ad2793c563db1c5e8a0350f431d65ac878e880ca`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.12/`. These files are in the main checkout's ignored `logs/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, 155 JVM, lint 0 errors
  (8 warnings, 1 note). Shield `npm test` 95/95, host 220/220 + canary tool tests OK, merged-release audit PASS,
  26/26 engine prefs at `FIREFOX_161_0_BUILD1`, licences 0 undeclared.
- Notices: `make_notices.py --check` **current** at `FIREFOX_161_0_BUILD1`. Gradle's cache held no POMs for
  most AndroidX modules (it keeps only `.module` metadata), so a throwaway init script outside the repo first
  resolved the 125 release POMs with `ArtifactResolutionQuery` from the build's own repositories.
- Debug gate on the bump `0dec72f`: `logs/gecko161-phone` **268/268, 30/30 audits, restart 1/1**, debug
  profile unchanged. No full gate on the exact release build.
- Fresh-profile self-traffic (canary package cleared, New Tab, 60 s): **0 unapproved**; seen
  `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net`, system DNS.
  `Get-UidTraffic.ps1` delta 22,786,968 B in / 237,788 B out (160.0.1: 22,729,123 / 282,017). PSS one sample,
  canary main process: 404,321 KB (160.0.1: 395,906).
- Release APK, unsigned and signed, **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.12.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `2f92850`.
- Live YouTube canary: **5/5 PASS** on the bump (`2026-11-24_0921.json`) and **5/5 PASS** on the release source
  (`2026-11-24_0932.json`); no ad or refusal seen in these plays.
- Before install: daily app not running, launcher in front, no media session playing. `adb install -r`
  **Success**; 0.1.12/13, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals
  the candidate.
- Basic launch **device PASS (agent-observed)**: 214 ms cold start from `am start -W`; `Shield active` with the
  saved Strict rule set (EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube, 181,801 rules, YouTube
  ads on); app media session idle (`active=false`, no playback state); no crash in the PID log
  (`first-launch-0.1.12.txt`). One PSS sample: 283,093 KB (main process). No screenshot and no page input.
- **Owner-confirmed PASS (YouTube), 2026-11-24:** "Happy with Youtube videos. They are loading much faster now.
  Not getting the, Experiencing interruptions pop up." Loading speed not measured.
- **Owner-confirmed PASS (profile, sites, background), 2026-11-24:** "Tabs and bookmarks are there. All sites I
  use looks good. Everything plays in the background."
- **NOT RUN:** release acceptance on the owner's profile (needs the owner's yes), BUG-077 UI smoke.

## Personal release 0.1.11 — 2026-11-19 (installed over 0.1.10)

Owner: "Yes, rebuild daily" (asked before the gate finished). Built from **`42a8d79`** (branch
`claude/engine-update-release-gate-ddc969`), versionCode **12**, with the existing personal key. Adds
GeckoView **160.0.20261116130455** (Firefox 160.0.1, MFSA 2026-130, impact High; bump `c5df328`). Rules
unchanged: uAssets `36fc9f83ebcf`, resources v2.20.1.

`logs/personal-release/Void-Horizon-0.1.11-arm64.apk`, **208,817,444 bytes** (+36,864 vs 0.1.10).
SHA-256: `741d02532be4ce7cfa4c4457a374915260a86d3a38d26a141a804c8f538b974f`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.11/`. These files are in the worktree's ignored `logs/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, 155 JVM, lint 0 errors.
  Shield 17 engine + 95 Node, host 214/214 + canary 24/24, merged-release audit, 26/26 engine prefs at
  `FIREFOX_160_0_1_BUILD1`.
- Notices: `make_notices.py --check` could not run because Gradle's automatic cache cleanup (2026-11-19 18:07)
  removed the cached POMs it reads. Checked instead: `releaseRuntimeClasspath` resolves the same 122 modules as
  0.1.10 apart from GeckoView, GeckoView's POM dependencies are unchanged, and `notices.json` differs only in
  GeckoView's version and source tag.
- Debug gate on the bump `c5df328`: `logs/run4-phone-full` **265/265, 30/30 audits, restart 1/1**, debug
  profile unchanged. Three earlier attempts that day were interrupted (USB cable, BUG-108, PC memory); see
  BUG-108. No full gate on the exact release build.
- Fresh-profile self-traffic (canary package, 60 s): **0 unapproved**; seen
  `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net`. `Get-UidTraffic.ps1`
  delta 22,729,123 B in / 282,017 B out (160.0: 17,509,408 / 234,155); which download grew was not measured.
  PSS one sample, main process: 395,906 KB.
- Release APK, unsigned and signed, **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.11.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `42a8d79`.
- Live YouTube canary: **5/5 PASS** on the bump (`2026-11-19_1926.json`) and **5/5 PASS** on the release source
  (`2026-11-19_1937.json`); no ad or refusal seen in these plays.
- Before install: daily app not running, launcher in front, no media session playing. `adb install -r`
  **Success**; 0.1.11/12, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256 equals
  the candidate.
- Basic launch **device PASS (agent-observed)**: 213 ms cold start from `am start -W`; New Tab shows
  "Version 0.1.11" and "Engine: GeckoView 160.0.20261116130455"; `Shield active` with the saved Strict rule set
  (EasyList + EasyPrivacy + Fanboy's Annoyance + uBlock YouTube, 180,196 rules, YouTube ads on); no media
  service; no crash in the PID log (`first-launch-0.1.11.txt`). The log has one Gecko console line about
  storage after the built-in extension restarted, also present on 0.1.10's first launch. The tab counter
  showed **1** tab; the release profile is not readable from adb, so whether that matches the owner's
  tabs before the update is for the owner to confirm. One PSS sample: 328,073 KB (main process). No page input
  was sent.
- **NOT RUN:** release acceptance on the owner's profile (needs the owner's yes), BUG-077 UI smoke, and owner
  sensory checks on 160.0.1 (audio, background next video, real sites).

## Personal release 0.1.10 — 2026-11-10 (installed over 0.1.9)

Owner: "Yes, rebuild daily". Built from **`d7a57dc`** (branch `claude/void-horizon-debug-rename-b7ea93`,
not yet merged into `main`), versionCode **11**, with the existing personal key. Adds GeckoView
**160.0.20261104181552** (Firefox 160, MFSA 2026-125, impact High). Rules unchanged: uAssets `36fc9f83ebcf`,
resources v2.20.1. uAssets master moved (YouTube subset −1 cosmetic rule) and Ghostery v2.20.3 is out with
unchanged resources; neither was taken. The debug-only name "Void Horizon Debug" does not affect
release: `aapt2` reads `label='VOID HORIZON'`.

`logs/personal-release/Void-Horizon-0.1.10-arm64.apk`, **208,780,580 bytes** (+483,328 vs 0.1.9).
SHA-256: `896c01c65e1865c8aee4284a9266ba3e12f0d92e89a9fbfe99bb4a51ced84810`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.10/`. Copies of the release files are in the main checkout's
`logs/personal-release`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, 155 JVM, lint 0 errors.
  Shield 17 engine + 95 Node, host 214/214 + canary 24/24, merged-release audit, notices `--check` current,
  26/26 engine prefs at `FIREFOX_160_0_BUILD1`.
- Debug gate on the bump commit `30d5986`, before the version-only bump: `logs/gecko160-phone-full`
  **265/265, 30/30 audits, restart 1/1**, debug profile unchanged. No full gate on the exact release build.
  Fresh-profile self-traffic (canary package, 160): 0 unapproved.
- Release APK, unsigned and signed, **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.10.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `d7a57dc`.
- Live YouTube canary on `d7a57dc`, `test-results/youtube-canary/2026-11-10_0946.json`: **5/5 PASS**, no
  ad or refusal seen in these plays.
- Before install: daily app not running, launcher in front, no media session or service. `adb install -r`
  **Success**; 0.1.10/11, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256
  equals the candidate.
- Basic launch **device PASS (agent-observed)**: 232 ms cold start from `am start -W`; the Shield strip reads
  "Horizon Shield is on · Strict" (saved setting); no media service; no crash in the PID log
  (`first-launch-0.1.10.txt`). One PSS sample with the owner's tabs restored: 899,256 KB across 8 processes.
  This is not comparable with 0.1.9's acceptance figure (different tab state). No page input was sent.
- **NOT RUN:** release acceptance on the owner's profile (it adds a `localhost:8721` fixture tab and a
  History entry, so it needs the owner's yes), BUG-077 UI smoke, and owner sensory checks on 160 (audio,
  background next video, real sites).

## Personal release 0.1.9 — 2026-11-04 (installed over 0.1.8)

Owner: "Lets rebuild the app now. run the full release gate". Built from **`a2a7c85`**, versionCode
**10**, with the existing personal key. Adds BUG-104 (lists refresh after an app update), BUG-105 and
BUG-106 (YouTube next video in the background) and BUG-107 (Save-as time limit). Same engine
(159.0.20261102144711) and uAssets `36fc9f83ebcf`: uAssets master moved +0/-0 YouTube rules, and
Ghostery v2.20.3 has unchanged scriptlet resources, so no filter update was taken.

`logs/personal-release/Void-Horizon-0.1.9-arm64.apk`, **208,297,252 bytes** (same as 0.1.8; a
different hash, and `aapt2` reads 0.1.9/10).
SHA-256: `828529dcff9eaf042172c66e96166ebc8a2b54a61a2ec0c51d21f6d647fa727d`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.9/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, 155 JVM, lint 0 errors.
  Shield 17 engine + 95 Node, host 194/194, merged-release audit, 26/26 engine prefs PASS.
- Debug gate on this source: first run `logs/release-0.1.9-phone-full` **263/264** found BUG-107, fixed
  in `a2a7c85`. Rerun `logs/release-0.1.9-full2`: **265/265, 30/30 audits, restart 1/1**, debug
  profile unchanged. No full gate on the exact release build.
- Release APK, unsigned and signed, **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.9.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `a2a7c85`.
- Live YouTube canary `test-results/youtube-canary/2026-11-04_1953.json`: **5/5 PASS**, no ad or refusal
  seen in these plays, on the canary package with Balanced-style lists (134,625 rules).
- Before install: daily app not running, launcher in front, nothing playing. `adb install -r`
  **Success**; 0.1.9/10, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256
  equals the candidate.
- Basic launch **device PASS (agent-observed)**: 210 ms cold start from `am start -W`; saved Strict
  protection active, YouTube video ads on; no media service, no playback. One PSS sample: 261,024 KB,
  main process only. No page input sent.
- Rule count 179,704 against 183,643 at 0.1.8's first launch. Likely the owner's Nov 3 list update
  replacing the older bundled lists; not confirmed, since a release app's data is not readable from adb.
  No `List update` line in the first 15 s or so, as expected when the last check is recent.
- Release acceptance on the owner's profile (owner: "Yes, run it"),
  `logs/personal-release/phone-0.1.9/acceptance.json`: **RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN**. Installed
  APK/signer equal the preflighted candidate, not debuggable. Controls 10/10 against the APK's bundled
  engine; 4/4 allowed arrived, 0 of 6 blocked arrived, 1 document, nothing unattributed. First frame
  144–182 ms, ready 790–918 ms (5 cold starts); PSS 615,080 KB / 7 processes (one sample); self-traffic
  1 approved endpoint, 0 unapproved; 0 mappings left.
- Profile note: acceptance left its `localhost:8721` fixture tab open and in front (3 tabs in all) and
  one fixture visit in History. Both are the owner's to remove; no agent taps were sent.
- **2026-11-05, fixture tab:** closed by the BUG-077 smoke; the fixture visit is still in History.
- **2026-11-05, UI smoke:** `logs/personal-release/ui-smoke-0.1.9-portrait.json` **device PASS
  (agent-observed)**, portrait, with `--no-fixture-tab`: offline licences panel, MPL text, own tab closed,
  original selected again.
- **2026-11-05, lists:** owner asked for updated dates. **Check for updates** on the daily app: "newer lists
  installed", from easylist.to. EasyList, EasyPrivacy and Fanboy's Annoyance List all `202611051429`;
  uBlock filters (YouTube subset) unchanged at uAssets `36fc9f83ebcf`, resources v2.20.1. The lists bundled
  in this APK stay older until the next build.
- **NOT RUN:** fresh-profile self-traffic.
- **Owner-confirmed on 0.1.9 (2026-11-05):** "Videos play fine and switch to the next video quickly";
  "Sites look good". The owner confirmed the next-video test was with **the screen off**, which closes
  the open check for background next video on the release build.

## Personal release 0.1.8 — 2026-11-03 (installed over 0.1.7)

Owner approved the engine update, canary rerun, uBlock rule refresh and rebuild ("yes to all").
Built from **`325f1f0`**, versionCode **9**, with the existing personal key. Adds GeckoView
**159.0.20261102144711** (Firefox 159.0.1, MFSA 2026-123, high impact) and the uAssets
`36fc9f83ebcf` YouTube rules.

`logs/personal-release/Void-Horizon-0.1.8-arm64.apk`, **208,297,252 bytes** (+126,976 vs 0.1.7).
SHA-256: `e735c45e40e66510b376fbd0ff3895dd847c4658d81cc73142baf2fe8b024ac1`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 evidence: `logs/personal-release/r8-0.1.8/`.

- `lintDebug testDebugUnitTest :app:assembleRelease :app:assembleCanary` PASS, 146 JVM. Shield offline
  tests 91/91 and host 194/194 on the same rules and engine.
- Debug gate on those rules and engine, before the version-only bump: **258/258, 30/30 audits,
  restart 1/1 + audit**, debug profile unchanged. No full gate on the exact release build.
- Release APK **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.8.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, checked against `325f1f0`.
- Live YouTube canary `test-results/youtube-canary/2026-11-03_0955.json`: **5/5 PASS**, no ad or
  refusal seen in these plays; rule coverage 34/34 bundled and cached. Canary data cleared before and
  after; the owner's release and debug apps recorded in its isolation report.
- Before install: daily app not running, launcher in front, 0 started players. `adb install -r`
  **Success**; 0.1.8/9, firstInstallTime unchanged **2026-10-23 15:42:09**. Installed APK SHA-256
  equals the candidate.
- Basic launch **device PASS (agent-observed)**: 190 ms cold start from `am start -W`; saved Strict
  protection active (183,643 rules, YouTube video ads enabled); 0 started players; no media service.
  One PSS sample: 505,176 KB across 6 processes.
- **BUG-104 on first launch:** the rule change made the stored list download stale, so the app fell
  back to bundled EasyList/EasyPrivacy `202610121919` with no check due until about Nov 5. Fixed on
  this phone by the panel's **Check for updates**: all three lists now `202611031750`. The code fix
  is `913c484`, after this build; it applies from the next rebuild's first launch, so no manual check
  should be needed then.
- **Owner-confirmed PASS:** YouTube on 0.1.8, no ad or refusal while switching several videos.
- Fresh 0.1.8 self-traffic, owner-profile fixture acceptance and BUG-077 UI smoke **NOT RUN**
  (159.0.1 fresh-profile self-traffic, measured before the rule refresh: 0 unapproved). Sensory and
  real-site checks remain the owner's.

## Personal release 0.1.7 — 2026-11-01 (installed over 0.1.6)

Owner requested the daily rebuild after Slice 12. Built from **`00fce2c`**,
versionCode **8**, with the existing personal key. Adds bookmark HTML import
(6b), third-party cookie controls (9), request inspection (8), image actions and
save-as choice (10), inline PDFs (11), page text/force zoom (12), and the reviewed
YouTube settings/direct-uAssets work completed since 0.1.6.

`logs/personal-release/Void-Horizon-0.1.7-arm64.apk`, **208,170,276 bytes**
(+73,784 vs 0.1.6). SHA-256:
`2bd02da36890c06a783dc69275af17da11a6abc6d65646f10486119fd62c1940`.
Certificate SHA-256:
`d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5`.
The installed 0.1.6 APK was pulled and its signature independently verified:
same certificate. R8 evidence: `logs/personal-release/r8-0.1.7/`.

- Release/canary build, lint and 146 JVM tests PASS; Shield offline tests 17 + 91 PASS.
- Version-only bump follows Slice 12's debug **258/258, 30/30 audits, restart 1/1 +
  audit PASS** (`15556e9`); no full debug rerun claimed for the metadata-only bump.
- Release APK **CLEAN**; positive canary control found every probe marker.
- `preflight-0.1.7.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN**, 0.1.7/8, 25 assets,
  certificate/source/R8 evidence checked against `00fce2c`.
- Gecko pinned = latest 159; uAssets master moved +0/-0 YouTube rules, newer Ghostery
  resources unchanged. No dependency/filter update performed for this rebuild.
- Live YouTube canary `test-results/youtube-canary/2026-11-01_0704.json`: **5/5 PASS**,
  no ad/refusal detected in this run, 0 failures/inconclusive. Bundled and freshly
  cached rule coverage **34/34**; EasyList/EasyPrivacy 202611011455. Canary data cleared
  before/after; protected app PIDs/install times unchanged. The run's `+dirty` marker
  reflects this documentation draft; app/build/assets stayed at committed `00fce2c`.
- Before install: daily app not running. Targeted `adb install -r` **Success**;
  version 0.1.7/8, firstInstallTime unchanged **2026-10-23 15:42:09**. Pulled installed
  APK SHA-256 equals the candidate above. No uninstall, profile wipe or key replacement.
- Basic launch **device PASS (agent-observed)**: MainActivity resumed, 305 ms launch
  reported by `am start -W`; saved Strict protection active (183,643 rules,
  YouTube video ads enabled), automatic list update completed. Media session NONE(0),
  no playback service. No page input sent. Bounded evidence in
  `logs/personal-release/first-launch-0.1.7.txt`; no reverse mappings/temp captures left.
- Owner-profile fixture acceptance and BUG-077 UI smoke **NOT RUN**; sensory and
  real-site checks remain separate. No public distribution or profile transfer.

## Personal release 0.1.6 — 2026-10-30 (installed over 0.1.5)

Adds per-list Shield controls (Slice 7c, Codex), local address-bar suggestions and Bing
(Slice 5) and bookmark folders with HTML export (Slice 6a). Built from committed `e4fb8c8`
(versionCode 7) with the same personal key (owner: "Do Slice 6a and then rebuild the app").

`logs/personal-release/Void-Horizon-0.1.6-arm64.apk`, 208,096,492 bytes (+6,984,004 vs 0.1.5,
mostly the four extra Slice 7c list engines). SHA-256:
`503095a02c5365e90cd10823be447fb679f64a188d6976f4a636e48af2c221e9`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.6/`.

- Gecko pinned = latest 159.0.20261022150525. `npm test` (tools\shield) **63/63**.
- Debug suite on the same source (`7bab509`): **207/207**, 22/22 audits, restart 1/1,
  profile unchanged.
- `check_release_clean.py` on the unsigned release APK: **CLEAN**; control on the canary APK
  from the same Gradle run found every marker.
- Preflight `preflight-0.1.6.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (version 0.1.6/7,
  certificate, 25 assets, bound to `e4fb8c8`, R8 evidence).
- YouTube canary `test-results\youtube-canary\2026-10-30_1159.json`: **5/5 PASS** (Balanced,
  EasyList 202610301856 / EasyPrivacy 202610301843).
- Before install: release app not running, launcher in front, no playback.
  `adb install -r` over 0.1.5: Success; `firstInstallTime` unchanged (2026-10-23 15:42:09).
- First launch (device PASS, PID-scoped `first-launch-0.1.6.txt`): `Shield active` with the
  owner's saved **Strict** level carried over (EasyList + EasyPrivacy + Fanboy's Annoyance +
  uBlock YouTube, 183,633 rules); media session inactive; MainActivity in front. No input sent.
- **Not yet on the release build:** suggestions while typing, Bing, folders/export, the
  per-list switches. Release acceptance was not run on the owner's profile (ask first).

## Personal release 0.1.5 — 2026-10-29 night (installed over 0.1.4)

Adds Horizon Shield **Strict** with Fanboy's Annoyance List (Slice 7b, owner-approved),
**Use previous lists** (7a), page sharing (Slice 3), reopen closed tabs (Slice 4) and the
BUG-082/083 Shield-status fixes. Built from committed `25eccf3` (versionCode 6) with the
same personal key (owner: "approved, bundle Fanboy's list for Strict and then rebuild
daily app").

`logs/personal-release/Void-Horizon-0.1.5-arm64.apk`, 201,112,488 bytes (+3,412,045 vs 0.1.4,
mostly the Strict engine). SHA-256: `48187e2cc3ae50c8fd21421f141f69fe7e9abd5333674c83a750acc40e9bceb0`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.5/`.

- Gecko pinned = latest 159.0.20261022150525. `npm test` (tools\shield) **44/44**.
- Debug suite on the same source: **193/193**, 20/20 audits, restart 1/1, profile unchanged.
- `check_release_clean.py` on the unsigned release APK: **CLEAN**; control on the canary APK
  from the same Gradle run found every marker.
- Preflight `preflight-0.1.5.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (version 0.1.5/6,
  certificate, 21 assets incl. `engine-strict.bin`, bound to `25eccf3`, R8 evidence).
- YouTube canary `test-results\youtube-canary\2026-10-29_1943.json`: **5/5 PASS** (Balanced,
  EasyList 202610300237 / EasyPrivacy 202610300232); Layer 1 exit 0. Strict is not part of
  the canary.
- Before install: release app not running, launcher in front, no playback.
  `adb install -r` over 0.1.4: Success; `firstInstallTime` unchanged (2026-10-23 15:42:09).
- First launch (device PASS, PID-scoped `first-launch-0.1.5.txt`): `Shield active` Balanced,
  128,340 rules; media session inactive; MainActivity in front. No input was sent.
- **Not yet on the release build:** switching to Strict (owner: Shield panel → Protection
  level → Strict), real-site look of Strict, Use previous lists, sharing and reopen.
  Release acceptance and UI smoke were not run on the owner's profile.

## Personal release 0.1.4 — 2026-10-29 (installed over 0.1.3)

Adds page dialogs and form pickers (BUG-078), the long-press menu for links and images
(Slice 2) and no Android text actions in private tabs. Built from committed `1ee40c3`
(versionCode 5) with the same personal key (owner: "rebuild daily app next").

`logs/personal-release/Void-Horizon-0.1.4-arm64.apk`, 197,700,443 bytes (+299,008 vs 0.1.3).
SHA-256: `d4747c665f2a26c3056e50bd342aec37d85192253ef848f61a441c8cab031c53`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.4/`.

- Gecko pinned = latest 159.0.20261022150525. `npm test` (tools\shield) **40/40**.
- `check_release_clean.py` on the unsigned release APK: **CLEAN**. The control run on the
  canary APK built in the same Gradle run found every marker.
- Preflight `preflight-0.1.4.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (version 0.1.4/5,
  certificate, 20 assets bound to `1ee40c3`, R8 evidence).
- YouTube canary `test-results\youtube-canary\2026-10-29_1329.json`: **5/5 PASS**. Layer 1 had
  34/34 bundled and 34/34 cached; lists EasyList/EasyPrivacy 202610292024.
- Before install, the release app was not running, the launcher was in front, and there was no
  media session. `adb install -r` over 0.1.3: Success; `firstInstallTime` unchanged
  (2026-10-23 15:42:09, profile kept).
- First launch (device PASS, agent-observed, PID-scoped log `first-launch-0.1.4.txt`):
  `Shield active` (128,340 rules at startup), media session inactive, MainActivity in front.
- **Owner-confirmed on the debug build, not yet on 0.1.4:** real-site upload and dropdown
  (BUG-078); real-site long-press, open in a new tab and private copy/paste (Slice 2).
- Release acceptance was subsequently run with the owner's approval; results below.
  UI smoke remains NOT RUN and affected by BUG-077.

### Later verification of 0.1.4 (2026-10-29, Codex review)

The owner's manual command produced `logs/personal-release/phone-0.1.4/acceptance.json`,
status `RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN`: 10/10 Shield controls, no blocked
arrivals, zero unapproved endpoints and no reverse mappings left. APK/signature
match the preflighted 0.1.4. First frames 159–301 ms; readiness 679–881 ms over
five cold starts. One PSS sample: 612,532 KB across 8 processes. Sensory checks
remain owner-only; BUG-077 UI smoke was not rerun. This supersedes the earlier
0.1.4 NOT RUN line; acceptance was not repeated by Codex.

## Personal release 0.1.3 — 2026-10-27 evening (installed over 0.1.2)

GeckoView **159.0.20261022150525** security update (MFSA 2026-118) plus the BUG-073 Shield
re-enable and BUG-076 notice fix. Built from committed `5a11e09` (versionCode 4) with the
same personal key (owner: "Install newer version on the pixel").

`logs/personal-release/Void-Horizon-0.1.3-arm64.apk`, 197,401,435 bytes (+348,160 vs 0.1.2).
SHA-256: `204b906d63db2be14482b61e0b025f97309d3af6192e7b0bbad29ba6a1174cb4`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.3/`.

- `check_release_clean.py` on the unsigned release APK: **CLEAN** (no canary probe, hook or
  package); control run on the canary APK found every marker.
- Preflight `preflight-0.1.3.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (version 0.1.3/4,
  certificate, 20 assets bound to `5a11e09`, R8 evidence).
- `adb install -r` over 0.1.2: Success; `firstInstallTime` unchanged (2026-10-23 15:42:09,
  profile kept). Release app not running, launcher in front, nothing playing beforehand.
- First launch on the 0.1.2 profile (device PASS, agent-observed): `Shield active` (138,497
  rules) and `List update outcome=updated`. The BUG-073 re-enable did **not** trigger: this
  profile kept Shield enabled across 158 → 159, unlike the debug profile. Saved tab restored,
  "Horizon Shield is on", nothing auto-played (no active media session, 0 started players).
- YouTube canary: the 5/5 PASS run of 2026-10-27 19:40 used the same code minus the version
  bump (`docs/YOUTUBE-CANARY.md`).
- Release acceptance `phone-0.1.3/acceptance.json` (owner: "yes run the acceptance checks on
  my profile"): **RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN**. Installed APK/signer equal the
  preflighted candidate, not debuggable. Controls 10/10; 4/4 allowed arrived, 0 of 6 blocked
  arrived, 1 document, nothing unattributed. First frame 158–305 ms, ready 684–765 ms
  (5 cold starts); PSS 727,253 KB / **8** processes (one sample; 0.1.2 had 7 processes and
  550,258 KB, likely the owner's restored web tab adding a content process, not compared as
  a regression); self-traffic 1 approved endpoint, 0 unapproved; 0 mappings left.
- Release UI smoke: **FAIL (tooling, BUG-077)**. It closed the fixture tab, then could not
  find `Licences & notices`, which exists only on a New Tab; the owner's remaining tab is a web
  page. No `ui-smoke-0.1.3.json` written. Licence screen not re-checked on 0.1.3.
- Profile note: as before, acceptance leaves one `localhost` fixture visit in History.

## Personal release 0.1.2 — 2026-10-23 evening (installed over 0.1.1)

Adds the portrait **Tools ▾** menu with Shield details inside it (`dcce26b`, see
[ACCESSIBILITY.md](ACCESSIBILITY.md)). Built from committed `692b2a8` (versionCode 3) with
the same personal key (owner: "rebuild").

`logs/personal-release/Void-Horizon-0.1.2-arm64.apk`, 197,053,275 bytes.
SHA-256: `c810572a63c776eba17e99fc04f60d30e960d530c80e4b140c1714a638bb26f6`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.2/`.

- Preflight `preflight-0.1.2.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (version 0.1.2/3,
  certificate, 20 assets bound to `692b2a8`, R8 evidence).
- `adb install -r` over 0.1.1: Success; `firstInstallTime` unchanged (profile kept). Nothing
  was playing and the launcher was in front before install.
- Release acceptance `phone-0.1.2/acceptance.json`: **RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN**.
  Controls 10/10; 4/4 allowed arrived, 0 of 6 blocked arrived, 1 document, nothing
  unattributed. First frame 131–209 ms, ready 721–872 ms (5 cold starts); PSS 550,258 KB /
  7 processes (one sample); self-traffic 1 approved endpoint, 0 unapproved.
- Release UI smoke `ui-smoke-0.1.2.json` PASS. As with 0.1.1 the licences sheet stayed open;
  one Back press (release app verified in front) closed it.
- Portrait Tools in the shrunk build (UI dump, no tap): one row "Horizon Shield is ready ·
  site status pending" + **Tools ▾**; no Bookmarks/History/Find/Downloads buttons until
  expanded. Device left on the release New Tab, 1 tab, nothing playing.
- Profile note: acceptance again adds one `localhost` fixture visit to History.

## Personal release 0.1.1 — 2026-10-23 (installed over 0.1.0)

Adds the New Tab **Check for engine update** ([ENGINE-UPDATE-CHECK.md](ENGINE-UPDATE-CHECK.md)).
Built from committed `a0fd708` (versionCode 2) with the same personal key.

`logs/personal-release/Void-Horizon-0.1.1-arm64.apk`, 197,053,275 bytes.
SHA-256: `315b43962223fca71373fbcc54256ef713d39c119a7c670000d1acf1ce15ccb2`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5` (unchanged).
R8 mapping/configuration/usage for this exact APK: `logs/personal-release/r8-0.1.1/`.

- Preflight `preflight-0.1.1.json`: **PREFLIGHT_PASS_DEVICE_NOT_RUN** (package, version 0.1.1/2,
  certificate, 20 assets bound to `a0fd708`, R8 evidence).
- `adb install -r` over 0.1.0: Success; `firstInstallTime` unchanged (profile kept); 0.1.1 / 2.
- Release acceptance `phone-0.1.1/acceptance.json`: **RELEASE_DEVICE_PASS_OWNER_CHECKS_OPEN**.
  Controls 10/10 vs the candidate engine; 4/4 allowed arrived, 0 of 6 blocked arrived,
  1 document, nothing unattributed. First frame 152–185 ms, ready 651–718 ms (5 cold starts);
  PSS 591,747 KB / 7 processes (one sample); self-traffic 1 approved endpoint, 0 unapproved.
- Release UI smoke `ui-smoke-0.1.1.json` PASS (fixture tab closed, offline MPL licence text).
  The licences sheet stayed open afterwards; one Back press closed it.
- Engine check in the shrunk build: real tap → "The engine is up to date."
  (`engine-check-0.1.1.png`, New Tab only).
- Profile note: acceptance adds one `localhost` fixture visit to this release profile's
  History (the fixture tab itself was closed). Remove it in History if you like.

## First personal candidate — 2026-10-23

`logs/personal-release/Void-Horizon-0.1.0-arm64-fixed.apk`, 197,049,179 bytes.
SHA-256: `0580c1d7c12056613701f836b6925387c5ea5e09dbcfbdcbd8d93ebd866e66e9`.
Certificate SHA-256: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5`.
Installed beside debug on Pixel 9a / Android 17 SDK 37; no debug-profile migration.

Packaged manifest/assets/cert/R8 preflight PASS. The initial candidate crashed in
SnakeYAML after R8 repackaging (BUG-066); the fixed candidate retains library names.
Phone release acceptance PASS: first frames 176/158/182 ms, ready 662/664/636 ms;
7-process PSS 577,088 KB (one fixture sample). All four allowed controls arrived,
all six blocked controls had zero arrivals; UID sockets saw one approved endpoint
and zero unapproved endpoints. These samples are not general performance guarantees.
Debug measurements in `PERFORMANCE.md` use a different profile/workload.

Evidence: `logs/personal-release/preflight-fixed.json`, `phone-final2/acceptance.json`,
`release-screen.png`, `r8/` and `signature.txt`. R8 mapping belongs to this exact APK.
Full debug instrumentation results are recorded separately in HANDOFF; release
acceptance covers production rules/startup, not every debug-only test hook.
