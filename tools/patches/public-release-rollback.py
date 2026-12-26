"""Withdraw the 2026-12-25 public-release decisions from HANDOFF; git revert of ebaf033 covers the other files."""
from patch_support import apply

apply([
    ("HANDOFF.md", [
        ('''## 1. Snapshot

- **2026-12-26 later — Claude Code: daily 0.1.20 owner-confirmed PASS on both phones**''', '''## 1. Snapshot

- **2026-12-26, docs only — Claude Code: the 2026-12-25 public-release decisions are withdrawn** (owner: "I made a mistake
  when I made this decision. I was in the wrong repo"). `ebaf033` is reverted; details in §3. Branch
  `claude/i2p-privacy-docs-rollback-34622e`, not merged, not pushed. No app change: latest app implementation is still
  `9d831a6`, daily **0.1.20** on both phones. Phone not connected, so the device check is BLOCKED. Open bugs: none. Next
  free **BUG-126**. Clean tree after the commit that carries this note.

- **2026-12-26 later — Claude Code: daily 0.1.20 owner-confirmed PASS on both phones**'''),
        ('''- **2026-12-25, public release (owner decisions, nothing built):** no Google developer verification; an install guide and
  a SHA-256 with every download; custom ROMs tap and install; the first public release, on the owner's MyVibesRadio I2P
  site, is version 1.0. Plan, sources and open items: `docs/PUBLIC-RELEASE.md`; rule in AGENTS.md §15.
''', '''- **2026-12-26, public-release decisions of 2026-12-25 withdrawn:** the owner made them in the wrong repository. This is a
  clear-web browser. There is no I2P release, no planned public 1.0 and no standing rule about Google developer
  verification; that question is simply undecided, not approved. The plan file and its rule in AGENTS.md §15 are removed.
  Unchanged: the public GPL-3.0 source on GitHub, APKs for the owner's own devices only, the licence notice in 0.1.20, and
  the `.onion`/`.i2p` separate-network message, which is older and unrelated.
'''),
        ('''- **2026-12-26 later:** the 0.1.20 checks below are answered (PASS). Open: what to do next, and the decisions in
  `docs/PUBLIC-RELEASE.md`, first the Play services libraries.
''', '''- **2026-12-26 later:** the 0.1.20 checks below are answered (PASS). Open: what to do next.
'''),
        ('''  are done, so the request below is answered. For later: the open decisions in `docs/PUBLIC-RELEASE.md`.
''', '''  are done, so the request below is answered.
'''),
        ('''  BUG-123 and BUG-125 checks below are answered. For later: the open decisions in `docs/PUBLIC-RELEASE.md`, first the Play
  services libraries.
''', '''  BUG-123 and BUG-125 checks below are answered.
'''),
        ('''**2026-12-26 later:** the owner picks. Suggested: the Play services decision for the public 1.0. Compare keeping
`play-services-fido` with a licence permission against excluding it; accept when the owner has both options with their
effect on passkeys and, for exclusion, a debug-app test that no page can crash the app. This replaces the tasks below.

**2026-12-26:** record the owner's 0.1.20 checks. No open bug; after that the owner picks the next feature or an item from
`docs/PUBLIC-RELEASE.md`. This replaces the tasks below.
''', '''**2026-12-26 later:** the owner picks the next feature; no bug is open and no public release is planned. This replaces the
tasks below.

**2026-12-26:** record the owner's 0.1.20 checks (done).
'''),
        ('''  used. The site address of the public release is left out of the docs, because the repository is public.
''', '''  used.
'''),
    ]),
])
