"""BUG-124 fixed; BUG-123 and BUG-125 owner-confirmed; HANDOFF for the evening of 2026-12-25."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("**Open:** BUG-124 (low). BUG-125 (medium, background audio) Fixed — awaiting verification (owner; device PASS). BUG-123 Fixed — awaiting verification (owner; device PASS). BUG-122",
         "**Open:** none. BUG-123, BUG-124 and BUG-125 Verified/Closed 2026-12-25. BUG-122"),
        ('''- Status: **Fixed — awaiting verification** (owner: YouTube autoplay in the background). Not in daily 0.1.19. Not caused
  by BUG-123, see the comparison below.
''', '''- Status: **Verified/Closed** 2026-12-25. **Owner-confirmed PASS** (debug, real YouTube): "autoplay working" and "it stays
  paused". Not in daily 0.1.19. Fix commit `2980c2e`. Not caused by BUG-123, see the comparison below.
'''),
        ('''- **NOT RUN:** a real YouTube playlist in the background, by ear (owner).
''', '''- **Owner-confirmed PASS** 2026-12-25: real YouTube in the background, next video and Pause.
'''),
        ('''- Status: **Open**. Older than BUG-123 and unrelated to it.
''', '''- Status: **Verified/Closed** 2026-12-25 (device PASS). Not in daily 0.1.19. Older than BUG-123 and unrelated to it.
'''),
        ('''- Affected: the date dialog in `ui/PagePromptDialog.kt`.
- Workaround: hold the phone upright. Run the phone suite upright until this is fixed.
''', '''- Affected: the date dialog in `ui/PagePromptDialog.kt`.
- Root cause: Material's date dialog limits its height to the window, and the calendar inside did not scroll, so in a short
  window its last rows were pushed under the buttons.
- Fix (`tools/patches/BUG-124.py`, tests `BUG-124-tests.py`): the calendar area scrolls; the buttons stay in place.
- Verification: device PASS (agent-observed, Pixel 9a debug) — the new test turns only the app sideways and opens every
  picker. Before the fix 29 October had no visible area (`logs/bug124-red`); after it the class passes 20/20 upright and
  sideways, and the server got the right dates (`logs/bug124-green`). Full suite 301/301,
  33/33 audits, restart 1/1, profile unchanged (`logs/bug124-full`).
'''),
        ('''- Status: **Fixed — awaiting verification** (owner: share a video to a real app). Not in daily 0.1.19.
''', '''- Status: **Verified/Closed** 2026-12-25. **Owner-confirmed PASS** (debug, shared to a real app): "the share works". Not in
  daily 0.1.19. Fix commit `872ee24`.
'''),
    ]),
    ("docs/PAGE-PROMPTS.md", [
        ("Material date picker in the field's min/max range, **Clear / Cancel / OK** |",
         "Material date picker in the field's min/max range, **Clear / Cancel / OK**; the calendar scrolls when the phone is sideways (BUG-124) |"),
    ]),
    ("README.md", [
        ('''## Current state — browser and release preflight
''', '''## Current state — browser and release preflight

**2026-12-25 background play and date picker (BUG-125, BUG-124, debug app only so far):** the next video now follows
reliably when the app is in the background (owner-confirmed), and the date picker's last week can be reached with the
phone sideways. Not in daily 0.1.19.
'''),
    ]),
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-25 evening — Claude Code: BUG-124 fixed; BUG-123/125 owner-confirmed; public-release decisions recorded**
  (owner: "autoplay working ... it stays paused ... the share works. Next lets fix the open bug", and the release decisions
  in §3). Same branch **`claude/multi-device-youtube-share-654bde`**: `846227f`, `872ee24`, **`2980c2e`** (BUG-125), then
  a docs commit for the release plan and the BUG-124 commit that carries this note (latest app implementation). **Not
  merged, nothing pushed.** Daily app still **0.1.19** on both phones. Open bugs: **none**. Next free **BUG-126**. Clean
  tree after the commits. This supersedes the entries below.
'''),
        ("## 2. Device\n", '''## 2. Device

- **2026-12-25 evening:** Pixel 9a: debug app installed over (0.1.19-debug with BUG-124), profile unchanged, no `adb
  reverse` mappings. Pixel 10 not used. The suite no longer needs the phone upright for the date picker.
'''),
        ("## 3. What changed\n", '''## 3. What changed

- **2026-12-25, BUG-124:** the date dialog's calendar scrolls, so every day can be reached sideways. One line in
  `ui/PagePromptDialog.kt`.
- **2026-12-25, public release (owner decisions, nothing built):** no Google developer verification; an install guide and
  a SHA-256 with every download; custom ROMs tap and install; the first public release, on the owner's MyVibesRadio I2P
  site, is version 1.0. Plan, sources and open items: `docs/PUBLIC-RELEASE.md`; rule in AGENTS.md §15.
'''),
        ("## 4. Verification\n", '''## 4. Verification

- **2026-12-25, BUG-124** (Pixel 9a, raw output in the worktree's `logs/`):
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug`, JVM 194/194; host 231/231; `npm test` 113 (112 pass,
    1 skipped: no cached lists in the worktree); that check run separately on the main checkout's lists, 34/34.
  - **device PASS (agent-observed):** sideways test failed before the fix (`bug124-red`), class 20/20 after
    (`bug124-green`). Full suite 301/301, 33/33 audits, restart 1/1, profile unchanged (`bug124-full`).
  - **owner-confirmed PASS (debug):** BUG-125 on real YouTube (autoplay in the background, Pause stays paused) and BUG-123
    (share to a real app).
  - **NOT RUN:** YouTube canary, self-traffic, release build and release audits.
'''),
        ("## 5. Bugs\n", '''## 5. Bugs

- **2026-12-25 evening:** BUG-123, BUG-124 and BUG-125 Verified/Closed. Open: none. Next free **BUG-126**.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-25 evening:** merge this branch into `main` (and push), and build signed daily **0.1.20** for both phones. The
  BUG-123 and BUG-125 checks below are answered. For later: the open decisions in `docs/PUBLIC-RELEASE.md`, first the Play
  services libraries.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-25 evening:** after the owner's go-ahead, merge and prepare daily 0.1.20: add the app's own licence and source
address to **Licences & notices**, bump the version, then every release gate (self-traffic, YouTube canary, signed build,
preflight). Accept: all gates pass, then install over 0.1.19 on each phone. This replaces the tasks below.
'''),
        ("## 8. Safety notes\n", '''## 8. Safety notes

- **2026-12-25 evening:** the sideways test turns only the app's own window; no phone setting was changed. Pixel 10 not
  used. The site address of the public release is left out of the docs, because the repository is public.
'''),
    ]),
])
