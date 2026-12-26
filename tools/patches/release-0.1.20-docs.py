"""Record the 0.1.20 build and its gates (built and signed 2026-12-25; not installed on any phone)."""
from patch_support import apply

apply([
    ("docs/PERSONAL-APK.md", [
        ("## Personal release 0.1.19 — 2026-12-21 (installed over 0.1.18 on the Pixel 9a)\n", '''## Personal release 0.1.20 — 2026-12-25 (built and signed, not installed yet)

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
- **NOT RUN:** install and launch of 0.1.20 on either phone.

## Personal release 0.1.19 — 2026-12-21 (installed over 0.1.18 on the Pixel 9a)
'''),
    ]),
    ("docs/THIRD-PARTY.md", [
        ("  The in-app **Licences & notices** screen does not name the app's own license yet.\n",
         "  The in-app **Licences & notices** screen names the app's own license and source address since 0.1.20.\n"),
    ]),
    ("docs/PUBLIC-RELEASE.md", [
        ("- [ ] **Licences & notices** in the app names the app's own licence and the source address.\n",
         "- [x] **Licences & notices** in the app names the app's own licence and the source address (0.1.20).\n"),
        ("- [ ] Check the APK itself for personal details (paths, account names), not only the source.\n",
         "- [ ] Check the APK itself for personal details (paths, account names), not only the source. 0.1.20 is clean; repeat for 1.0.\n"),
    ]),
    ("README.md", [
        ('''## Current state — browser and release preflight
''', '''## Current state — browser and release preflight

**2026-12-25 daily 0.1.20 built and signed, not installed yet** ([docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): brings the
background play, Share and date picker fixes below to the daily app, and **Licences & notices** now names the app's own
licence and source address.
'''),
    ]),
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-25 night — Claude Code: merged, pushed, and daily 0.1.20 built and signed** (owner: "yes, merge, push, and build
  0.1.20"). `main` was fast-forwarded to `cf2e194` and pushed. Then **`9d831a6`** (latest app implementation: licence
  notice, version 0.1.20/21) and the docs commit that carries this note, merged and pushed the same way. **0.1.20 is not
  installed on any phone**; both still run 0.1.19. Open bugs: none. Next free **BUG-126**. This supersedes the entries below.
'''),
        ("## 2. Device\n", '''## 2. Device

- **2026-12-25 night:** Pixel 9a: debug app installed over (0.1.20-debug), profile unchanged; canary app data cleared; no
  `adb reverse` mappings. Pixel 10: not used.
'''),
        ("## 3. What changed\n", '''## 3. What changed

- **2026-12-25, 0.1.20:** the app's own licence (GPL-3.0-or-later) and source address come first in **Licences & notices**
  (`ui/LicencesPanel.kt`, `strings.xml`).
'''),
        ("## 4. Verification\n", '''## 4. Verification

- **2026-12-25, 0.1.20:** every release gate PASS; commands and numbers in `docs/PERSONAL-APK.md`. Suite 301/301 with 33/33
  audits, YouTube canary 5/5, self-traffic 0 unapproved after attribution, preflight PASS, personal-detail scan of the APK
  clean. **NOT RUN:** install and launch on a phone.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-25 night:** go-ahead to install 0.1.20 over 0.1.19 on the Pixel 9a, then on the Pixel 10. Merge, push and build
  are done, so the request below is answered. For later: the open decisions in `docs/PUBLIC-RELEASE.md`.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-25 night:** after the owner's go-ahead, install 0.1.20 with `adb install -r` on each phone, one at a time. Accept:
`Success`, first install time unchanged, installed SHA-256 equals the one in `docs/PERSONAL-APK.md`, `Shield active`, no
crash; then the owner's own check. Add the rows to the `INSTALL.md` log. This replaces the tasks below.
'''),
    ]),
])
