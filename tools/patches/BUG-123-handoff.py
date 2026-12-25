"""HANDOFF for 2026-12-25: BUG-122 tools, BUG-123 page sharing, BUG-124/125 logged."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("  audits, and on real YouTube **Share** opened Android's sheet with the video's `youtu.be` link. Nothing was sent.\n",
         "  audits, and on real YouTube **Share** opened Android's sheet with the video's `youtu.be` link. Nothing was sent.\n"
         "  Full suite: first run 296/297 (BUG-125), rerun 297/297, 33/33 audits, restart 1/1 (`logs/full-share-2`).\n"),
        ("  `PAUSED` updates and no `handoff: waiting for next media`.",
         "  `PAUSED` updates and no `handoff: waiting for next media`; that the engine callback is missing is inferred from this."),
    ]),
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-25 — Claude Code: tools work with both phones plugged in; Share buttons on pages work (debug app)** (owner: "I
  have both pixel 9a and pixel 10 plugged in ... fix the tools"; "share youtube videos. Right now, you press the share
  button on youtube and it does nothing"). Branch **`claude/multi-device-youtube-share-654bde`** off `main` at `c7a20ac`:
  **`846227f`** (BUG-122, tools), then the BUG-123 commit that carries this note (latest app implementation). **Not merged,
  nothing pushed.** Daily app still **0.1.19** on both phones, without the Share fix. Open: **BUG-125** (medium,
  background audio), **BUG-124** (low); BUG-123 waits for the owner. Next free **BUG-126**. Clean tree after the commit.
'''),
        ("## 2. Device\n", '''## 2. Device

- **2026-12-25:** USB **Pixel 9a** and **Pixel 10** together, both Android 17 / SDK 37. Pixel 9a: debug app installed over
  (0.1.19-debug), profile unchanged, 80 %, no `adb reverse` mappings; its History holds a YouTube visit from the check.
  Pixel 10: read only; 0.1.19 from 2026-12-21 18:15, no debug or canary app. Hold the 9a upright during the suite (BUG-124).
'''),
        ("## 3. What changed\n", '''## 3. What changed

- **2026-12-25, BUG-122 (`846227f`):** `tools/device/phone.py` picks the phone by model. Test packages only go to the Pixel
  9a; daily-app tools need a choice when both are connected. A Gradle guard refuses install and connected-test tasks
  without `ANDROID_SERIAL`. AGENTS.md §6.
- **2026-12-25, BUG-123:** `PagePrompts.onSharePrompt` opens Android's share sheet with the page's text and link. Decisions:
  no dialog of our own; the link stays as the page gave it (YouTube's `si=` included), like **Share via Android**; works
  in private tabs; no files; dropped after 5 s; the page never learns which app was chosen. `docs/PAGE-PROMPTS.md`.
'''),
        ("## 4. Verification\n", '''## 4. Verification

- **2026-12-25, BUG-122 and BUG-123** (Pixel 9a and Pixel 10 connected; raw output in the worktree's `logs/`):
  - **automated PASS:** host 231/231; canary tools 24/24; performance safety 25/25; `npm test` 113 (112 pass, 1 skipped);
    JVM 193/193; lint 0 errors (28 warnings); `Get-GeckoRelease.ps1` up to date.
  - **device PASS (agent-observed):** tools chose the right phone with both connected. BUG-123: the test failed before the
    fix (`red-share`); real YouTube **Share** opened Android's sheet with the video's link, nothing sent.
  - **Full suite:** first run **FAIL** 296/297 (`full-share`, BUG-125; audits not reached). Rerun **PASS** 297/297, 33/33
    audits, restart 1/1, profile unchanged (`full-share-2`). BUG-125 is intermittent, so the pass does not clear it.
  - **BUG-125 comparison:** the background-chain class failed 4 of 10 runs with BUG-123 and 3 of 12 without.
  - **NOT RUN:** YouTube canary, self-traffic, release build and release audits; sharing to a real app (owner).
'''),
        ("## 5. Bugs\n", '''## 5. Bugs

- **2026-12-25:** BUG-122 Verified/Closed (`846227f`). BUG-123 Fixed — awaiting verification. **BUG-125** (medium) Open:
  background media sometimes ends without the engine reporting it. **BUG-124** (low) Open: date picker cut off in
  landscape. Next free **BUG-126**.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-25:** in the debug app on the Pixel 9a, share a YouTube video to an app you use and check that the link opens
  (BUG-123). Decide when to merge and build daily 0.1.20; the signed build is a human gate. The 2026-12-21 checks of
  0.1.19 on the Pixel 10 are not recorded as answered.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-25:** BUG-125 before daily 0.1.20. Find out whether GeckoView 162.0.2 introduced it (same class on 162.0.1, about
ten runs) and whether a real YouTube playlist stalls in the background. Reproduce: `python tools/release/run_phone_suite.py
--output logs/<name> --class-name com.voidhorizon.browser.YouTubeBackgroundChainTest`, several times. Accept: root cause
recorded, and at least 12 class runs in a row without a failure. Then BUG-124. The 2026-12-21 Licences & notices item still
goes with the next app build.
'''),
        ("## 8. Safety notes\n", '''## 8. Safety notes

- **2026-12-25:** only the debug app on the Pixel 9a was installed or driven; the Pixel 10 was only read. The share sheet was
  closed with Back, no app was picked. For the BUG-125 comparison the app source was reverted by patch and restored; the
  restore was compared byte for byte.
'''),
    ]),
])
