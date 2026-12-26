"""Owner checks on daily 0.1.20, both phones: owner-confirmed PASS (2026-12-26)."""
from patch_support import apply

apply([
    ("INSTALL.md", [
        ("`Shield active` (Strict, 212,618 rules), no crash in the app log. Owner checks open |\n",
         "`Shield active` (Strict, 212,618 rules), no crash in the app log. **Owner-confirmed PASS** the same day |\n"),
        ("`Shield active` (Strict, 211,922 rules), no crash in the app log. Owner checks open |\n",
         "`Shield active` (Strict, 211,922 rules), no crash in the app log. **Owner-confirmed PASS** the same day |\n"),
    ]),
    ("docs/PERSONAL-APK.md", [
        ("- **NOT RUN:** owner checks on the daily app (tabs and bookmarks, background playback, Share), either phone.\n",
         "- Owner checks on daily 0.1.20, both phones (tabs and bookmarks, YouTube playlist in the background, Share):\n"
         "  **owner-confirmed PASS** 2026-12-26 (\"all three checks pass on both phones\").\n"),
    ]),
    ("HANDOFF.md", [
        ("## 1. Snapshot\n", '''## 1. Snapshot

- **2026-12-26 later — Claude Code: daily 0.1.20 owner-confirmed PASS on both phones** ("all three checks pass on both
  phones": tabs and bookmarks, YouTube playlist in the background, Share). Docs only; latest app implementation is still
  `9d831a6`. Open bugs: none. Next free **BUG-126**. Clean tree after the docs commit that carries this note.
'''),
        ("## 6. Blocked on owner\n", '''## 6. Blocked on owner

- **2026-12-26 later:** the 0.1.20 checks below are answered (PASS). Open: what to do next, and the decisions in
  `docs/PUBLIC-RELEASE.md`, first the Play services libraries.
'''),
        ("## 7. Next task (default if no other priority is given)\n", '''## 7. Next task (default if no other priority is given)

**2026-12-26 later:** the owner picks. Suggested: the Play services decision for the public 1.0. Compare keeping
`play-services-fido` with a licence permission against excluding it; accept when the owner has both options with their
effect on passkeys and, for exclusion, a debug-app test that no page can crash the app. This replaces the tasks below.
'''),
    ]),
])
