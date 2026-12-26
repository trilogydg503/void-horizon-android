"""Record the owner's 2026-12-25 public-release decisions where both agents and readers will find them."""
from patch_support import apply

apply([
    ("AGENTS.md", [
        ('''Use focused `feat:`, `fix: BUG-00N ...`, `docs:` and `chore:` commits after
''', '''**Public APK (owner decision 2026-12-25):** no Google developer verification, in any form; do not propose it again.
The first public release, on the owner's MyVibesRadio I2P site, is version **1.0**, with an install guide and a
SHA-256 for every download. Plan and open items: `docs/PUBLIC-RELEASE.md`. Building, signing and publishing it stay
human gates.

Use focused `feat:`, `fix: BUG-00N ...`, `docs:` and `chore:` commits after
'''),
    ]),
    ("README.md", [
        ('''- [License](#license): GPL-3.0-or-later
''', '''- [Public release plan](docs/PUBLIC-RELEASE.md): no APK is published yet; no Google developer verification
- [License](#license): GPL-3.0-or-later
'''),
    ]),
    ("INSTALL.md", [
        ('''[`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md) first.
''', '''[`docs/PERSONAL-APK.md`](docs/PERSONAL-APK.md) first. The guide for other people comes with the public version 1.0:
[`docs/PUBLIC-RELEASE.md`](docs/PUBLIC-RELEASE.md).
'''),
    ]),
    ("docs/PERSONAL-APK.md", [
        ('''wording and source delivery before sharing outside your own devices.
''', '''wording and source delivery before sharing outside your own devices: [`PUBLIC-RELEASE.md`](PUBLIC-RELEASE.md).
'''),
    ]),
])
