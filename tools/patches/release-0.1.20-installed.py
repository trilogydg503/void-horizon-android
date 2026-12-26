"""0.1.20 installed over 0.1.19 on the Pixel 9a and the Pixel 10 (2026-12-26)."""
from patch_support import apply

apply([
    ("INSTALL.md", [
        ("`Shield active` (Strict, 210,243 rules), no crash in the app log. Owner checks open |\n",
         "`Shield active` (Strict, 210,243 rules), no crash in the app log. Owner checks open |\n"
         "| 2026-12-26 | Pixel 9a | 17 (SDK 37) | 0.1.19 → 0.1.20 (code 21) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 199 ms, `Shield active` (Strict, 212,618 rules), no crash in the app log. Owner checks open |\n"
         "| 2026-12-26 | Pixel 10 | 17 (SDK 37) | 0.1.19 → 0.1.20 (code 21) | Method A | Update. `Success`, profile kept, installed hash matches, cold start 179 ms, `Shield active` (Strict, 211,922 rules), no crash in the app log. Owner checks open |\n"),
    ]),
    ("docs/PERSONAL-APK.md", [
        ("## Personal release 0.1.20 — 2026-12-25 (built and signed, not installed yet)\n",
         "## Personal release 0.1.20 — 2026-12-25 (installed over 0.1.19 on both phones, 2026-12-26)\n"),
        ("- **NOT RUN:** install and launch of 0.1.20 on either phone.\n",
         '''- Installs, 2026-12-26 (owner: "yes, install 0.1.20 on both phones"; Android 17 / SDK 37, nothing playing before):
  `adb install -r` **Success**, 0.1.20/21, installed APK SHA-256 equals the candidate, on both.
  - Pixel 9a: firstInstallTime unchanged 2026-10-23 15:42:09. Launch **device PASS (agent-observed)**: 199 ms cold start,
    `Shield active` with the saved Strict set (212,618 rules, YouTube ads on), nothing playing, no crash.
  - Pixel 10: firstInstallTime unchanged 2026-12-16 17:17:24. Launch **device PASS (agent-observed)**: 179 ms cold start,
    `Shield active` with the saved Strict set (211,922 rules, YouTube ads on), nothing playing, no crash.
  - Logs: `first-launch-0.1.20.txt`, `pixel10-first-launch-0.1.20.txt` (ignored `logs/personal-release/`).
- **NOT RUN:** owner checks on the daily app (tabs and bookmarks, background playback, Share), either phone.
'''),
    ]),
    ("README.md", [
        ("**2026-12-25 daily 0.1.20 built and signed, not installed yet** ([docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): brings the\n",
         "**2026-12-26 daily 0.1.20 installed on both phones, profiles kept** ([docs/PERSONAL-APK.md](docs/PERSONAL-APK.md)): brings the\n"),
        ("(BUG-125, BUG-124, debug app only so far):**", "(BUG-125, BUG-124, in daily 0.1.20):**"),
        ("phone sideways. Not in daily 0.1.19.\n", "phone sideways.\n"),
        ("(BUG-123, debug app only so far):**", "(BUG-123, in daily 0.1.20):**"),
        ("happened. Not in daily 0.1.19. Details:", "happened. Details:"),
        ("BUG-125, debug app only so far), the media card", "BUG-125, in daily 0.1.20), the media card"),
    ]),
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-26 — Claude Code: daily 0.1.20 installed on both phones** (owner: "yes, install 0.1.20 on both phones"). Latest
  app implementation is still `9d831a6`; `main` was pushed at `d315c87`, then the docs commit that carries this note. Open
  bugs: none. Next free **BUG-126**. Clean tree after the commit. This supersedes the entries below.
'''),
        ("## 2. Device\n", '''## 2. Device

- **2026-12-26:** Pixel 9a and Pixel 10 (Android 17 / SDK 37): daily app **0.1.20/21**, installed over 0.1.19, profiles kept.
'''),
        ("## 4. Verification\n", '''## 4. Verification

- **2026-12-26, daily 0.1.20 on both phones:** install, matching hash, cold start, `Shield active` (Strict) and no crash:
  **device PASS (agent-observed)**. Owner checks on the daily app **NOT RUN**.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-26:** daily 0.1.20 on both phones: tabs and bookmarks still there, a YouTube playlist going on by itself in the
  background, Share opening the share sheet. The install request below is done.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-26:** record the owner's 0.1.20 checks. No open bug; after that the owner picks the next feature or an item from
`docs/PUBLIC-RELEASE.md`. This replaces the tasks below.
'''),
    ]),
])
