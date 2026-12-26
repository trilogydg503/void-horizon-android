"""HANDOFF for BUG-125, 2026-12-25: background tracks whose end arrives only as a pause."""
from patch_support import apply

apply([
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-25 later — Claude Code: BUG-125 fixed in debug, background tracks no longer miss the next-video wait** (owner
  handed over the previous session's report, which proposed this bug next). Same branch
  **`claude/multi-device-youtube-share-654bde`**: `846227f` (BUG-122), **`872ee24`** (BUG-123), then the BUG-125 commit
  that carries this note (latest app implementation). **Not merged, nothing pushed.** Daily app still **0.1.19** on both
  phones, without either fix. Open: **BUG-124** (low); BUG-123 and BUG-125 wait for the owner. Next free **BUG-126**.
  Clean tree after the commit. This supersedes the entry below.
'''),
        ("## 2. Device\n", '''## 2. Device

- **2026-12-25 later:** same two phones on USB. Pixel 9a: debug app installed over (0.1.19-debug with BUG-125), profile
  unchanged, 76 %, no `adb reverse` mappings. Pixel 10: status read only, nothing installed or driven.
'''),
        ("## 3. What changed\n", '''## 3. What changed

- **2026-12-25, BUG-125:** `MediaPlayback.endedAsPause` starts the BUG-105 wait when a hidden page pauses itself within 1 s
  of its media's end, because Gecko may report the end only as a pause. Pauses the app asked for never count. Decision:
  handled in the app from the reported position; no page script, engine preference or native bridge. Not reported to
  Mozilla. `docs/YOUTUBE-BACKGROUND.md`.
'''),
        ("## 4. Verification\n", '''## 4. Verification

- **2026-12-25, BUG-125** (Pixel 9a, raw output in the worktree's `logs/`):
  - **automated PASS:** `lintDebug testDebugUnitTest assembleDebug`, JVM 194/194; host 231/231; `npm test` 113 (112 pass,
    1 skipped: no cached lists in the worktree); that skipped check run separately on the main checkout's lists, 34/34.
    GeckoView up to date; uAssets moved to `1f3057df3f20` with no YouTube rule change.
  - **device PASS (agent-observed):** the forced case failed before the fix (`bug125-red`) and passes after. Background
    class **12/12** runs, 9/9 each (`bug125-fixed-1` to `-12`); the engine misreported a natural end 4 times in 3 of them,
    all caught. Full suite **300/300**, 33/33 audits, restart 1/1, profile unchanged (`bug125-full`).
  - **NOT RUN:** real YouTube in the background by ear (owner), YouTube canary, self-traffic, release build and audits.
'''),
        ("## 5. Bugs\n", '''## 5. Bugs

- **2026-12-25 later:** **BUG-125** Fixed — awaiting verification (owner); engine cause, present since at least 159.0.1.
  BUG-123 Fixed — awaiting verification (`872ee24`). Open: **BUG-124** (low). Next free **BUG-126**.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-25 later:** in the debug app on the Pixel 9a, play YouTube with autoplay on, lock the phone, and let two or
  three videos follow each other; also check that Pause on the media card stays paused (BUG-125). The BUG-123 share
  check and the merge / daily 0.1.20 decision below are still open.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-25 later:** BUG-124: the date picker's last week must be reachable with the phone sideways. Reproduce:
`PagePromptsTest#dateTimeAndColorPickersReturnExactInputValues` with the Pixel 9a in landscape. Accept: passes in both
orientations, then the full suite. After the owner's checks: merge and prepare daily 0.1.20 (signed build is a human
gate), with the Licences & notices item. This replaces the BUG-125 task below.
'''),
        ("## 8. Safety notes\n", '''## 8. Safety notes

- **2026-12-25 later:** only the debug app on the Pixel 9a was installed over and driven, by the suite runner. Phone never
  locked or slept; the Pixel 10 was only read.
'''),
    ]),
])
