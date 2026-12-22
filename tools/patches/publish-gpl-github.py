"""Prepare the public GitHub repository (owner, 2026-12-21: "we now push to my github ... make sure any personal info
stays out ... GPL-3.0 license. public repo"). Same terms and layout as the desktop repository.

LICENSE itself (the unmodified GPL text) is a separate new file. Scripts find the Android SDK through LOCALAPPDATA and
the signing folder through the user profile, so no tracked file names a Windows account. The old account folder is
derived at run time and never written here.
"""
import os

from patch_support import apply

HOME = "C:\\Users\\" + os.environ["USERNAME"]
ADB = 'Android\\Sdk\\platform-tools\\adb.exe'


def adb(quote):
    return (f"ADB = Path(r{quote}{HOME}\\AppData\\Local\\{ADB}{quote})",
            f"ADB = Path(os.environ[{quote}LOCALAPPDATA{quote}]) / r{quote}{ADB}{quote}")


apply([
    ("tools/fixtures/check_background_chain.py", [("import json\nimport re\n", "import json\nimport os\nimport re\n"), adb('"')]),
    ("tools/fixtures/watch_media_handoff.py", [("import json\nimport re\n", "import json\nimport os\nimport re\n"), adb('"')]),
    ("tools/release/check_bookmark_guard_refusal.py", [("import json\nfrom pathlib", "import json\nimport os\nfrom pathlib"), adb("'")]),
    ("tools/release/resolve_bookmark_guard.py", [("import json\nfrom pathlib", "import json\nimport os\nfrom pathlib"), adb("'")]),
    ("tools/release/run_phone_suite.py", [adb("'")]),
    ("tools/release/sign_personal_apk.py", [
        (f"sdk = Path(r'{HOME}\\AppData\\Local\\Android\\Sdk\\build-tools\\36.0.0')",
         "sdk = Path(os.environ['LOCALAPPDATA']) / r'Android\\Sdk\\build-tools\\36.0.0'"),
    ]),
    ("tools/release/source_bundle.py", [('"INSTALL.md", "build.gradle.kts"', '"INSTALL.md", "LICENSE", "build.gradle.kts"')]),
    ("INSTALL.md", [(f"`{HOME}\\.void-horizon-android-signing`", "`%USERPROFILE%\\.void-horizon-android-signing`")]),
    ("docs/PERSONAL-APK.md", [
        (f"--key-directory {HOME}\\.void-horizon-android-signing", '--key-directory "$env:USERPROFILE\\.void-horizon-android-signing"'),
        ("There is no store upload or public distribution in this scope. Revisit source-offer\nwording",
         "There is no store upload or public distribution in this scope. The source code is public since\n"
         "2026-12-21 (GPL-3.0-or-later); the APKs are not published. Revisit source-offer\nwording"),
    ]),
    ("docs/THIRD-PARTY.md", [
        ("## Obligations to carry into Phase 4\n",
         "## Obligations to carry into Phase 4\n\n"
         "- **The app's own code is GPL-3.0-or-later since 2026-12-21** (`LICENSE`, owner decision; source public on GitHub).\n"
         "  Only source is published. Before giving anyone an APK: its exact source commit must be on GitHub, and the\n"
         "  proprietary Play services client libraries below need a decision (exclude them, or add a GPL section 7\n"
         "  permission for them), because the GPL alone does not cover combining them in a distributed build.\n"
         "  The in-app **Licences & notices** screen does not name the app's own license yet.\n"),
    ]),
    ("AGENTS.md", [
        ("local profiles. Never push or rewrite shared history without authorization.\n",
         "local profiles.\n\n"
         "**GitHub (owner decision 2026-12-21):** public repository\n"
         "<https://github.com/trilogydg503/void-horizon-android>, GPL-3.0-or-later. Push `main` with `git push origin main`\n"
         "after each verified milestone that is merged into `main`. Only `main` is pushed: the older local `claude/*` and\n"
         "`archive/*` branches and `refs/codex/*` carry pre-publication history with personal details. Never use\n"
         "`git push --all`, `--mirror` or `--tags`, never push from an older backup or clone, and never force-push or\n"
         "rewrite history without the owner's explicit OK. Keep the real email, PC name, Windows account folder, phone\n"
         "serials, router model and private screenshots out of every tracked file and commit message; the only identity\n"
         "is `jass3n1337` with GitHub's no-reply address (section 3, rule 3).\n"),
    ]),
    ("CLAUDE.md", [
        ("- Never push, rebase, amend shared history, `reset --hard`, or `clean -fd`\n  without explicit authorization.\n",
         "- Push only `main`, to `origin`, after a verified milestone is merged (owner decision 2026-12-21; AGENTS.md §15\n"
         "  has the full GitHub and personal-info rules). Never force-push, rebase, amend shared history, `reset --hard`,\n"
         "  or `clean -fd` without explicit authorization.\n"),
    ]),
    ("README.md", [
        ("""**Own your horizon.**

VOID HORIZON is a clear-web browser with built-in ad and tracker blocking,
**Horizon Shield**. This repository is the Android edition. It is separate from
the desktop edition and from the I2P-only Void Browser (Android): no shared
application IDs, profiles, signing keys or network settings.

**Installing on another phone or tablet:** see [`INSTALL.md`](INSTALL.md) (USB/adb or
copy-and-tap, updates, moving bookmarks, troubleshooting).

## Current state""",
         """**Own your horizon.** An Android web browser with ad and tracker blocking built in, made for everyday browsing. It
is built with Kotlin, Jetpack Compose and GeckoView (the Firefox engine), and its blocker is called **Horizon Shield**.
The Windows edition is [void-horizon](https://github.com/trilogydg503/void-horizon).

> **Status: personal project, early version (0.1.19).** Its author uses it daily, but it has not had an outside
> security review and is not presented as a replacement for Brave, Chrome or Firefox. There is no ready-made
> download: you build it from source.

## What it does

- **Blocks ads and trackers** before the request is sent, using EasyList, EasyPrivacy and uBlock filters. **Strict**
  mode adds Fanboy's Annoyance List. You can turn blocking off for one site and back on again.
- **Removes YouTube video ads** (on by default). YouTube changes often, so this can stop working at any time.
- **Keeps audio playing** in the background and with the screen off, with media controls.
- **Private tabs** use an isolated session that is cleared when the last one closes.
- **Site permissions** such as camera, microphone and location are blocked until you allow them.
- **Everyday browsing:** tabs, bookmarks, history, session restore, find in page, downloads, a PDF viewer, printing
  selected text, dark and light themes.
- **No account, telemetry, cloud sync or paid service.**

## What to know first

- Needs an ARM64 phone or tablet with Android 8.0 or later. Tested on a Pixel 9a and a Pixel 10 (Android 17).
- No blocker catches every ad, and some sites may need Shield turned off to work.
- It does not make you anonymous. Websites, your network and your internet provider can still see your traffic.
- Google Safe Browsing is off, so there is no phishing or malware warning service.

## Try it

You need Windows 11, Git and Android Studio. In PowerShell:

```powershell
git clone https://github.com/trilogydg503/void-horizon-android.git
cd void-horizon-android
```

Follow [Setup](#setup-windows-11-powershell-no-admin) from inside that folder, then build:

```powershell
.\\gradlew.bat assembleDebug
```

## Find your way around

- [Setup](#setup-windows-11-powershell-no-admin), [build, test, install](#build-test-install) and
  [troubleshooting](#troubleshooting)
- [Privacy and network behaviour](#privacy-and-network-behaviour-current-build)
- [Installing on another phone or tablet](INSTALL.md), [architecture](docs/ARCHITECTURE.md) and the
  [Bug Tracker](Bug%20Tracker.md)
- [License](#license): GPL-3.0-or-later

"The owner" in these docs is the project's author. Commit IDs quoted before December 21, 2026 are from before the
history was cleaned for publishing; [docs/COMMIT-MAP.txt](docs/COMMIT-MAP.txt) lists the old and new IDs.

This edition is separate from the desktop edition and from the I2P-only Void Browser (Android): no shared
application IDs, profiles, signing keys or network settings.

## Current state"""),
        ("## Working on this repository\n",
         """## License

VOID HORIZON is Copyright (C) 2026 jass3n1337.

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [LICENSE](LICENSE) for the full text (SPDX:
`GPL-3.0-or-later`).

GeckoView, the filter lists and the other bundled components are not covered by that notice. They keep their own
licenses, listed in [docs/THIRD-PARTY.md](docs/THIRD-PARTY.md). The license is for the code: it does not grant
trademark rights in the VOID HORIZON name or icon.

## Working on this repository
"""),
    ]),
])
