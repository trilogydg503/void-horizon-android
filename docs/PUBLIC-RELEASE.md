# Public release plan (not started)

Decisions and a to-do list for the first public VOID HORIZON APK. No APK is published yet, and publishing one
stays a human gate. For the owner's own phones, use [`INSTALL.md`](../INSTALL.md).

## Owner decisions, 2026-12-25

1. **No Google developer verification.** The project will not register the developer, the app or its signing key
   with Google, including through the free limited-distribution account. It would go against a privacy project.
   Don't propose it again.
2. **People get a plain install guide** with the download.
3. **Every download comes with its SHA-256**, so people can tell that their copy was not tampered with.
4. **Custom ROMs** (LineageOS and similar): the guide says to tap the APK and install it.
5. The public release on the owner's MyVibesRadio I2P site is **version 1.0**.

## What the install guide has to cover

Google's rules below were read on 2026-12-25. They are still changing: check them again before publishing.

| Phone | How to install | Notes |
| --- | --- | --- |
| Custom ROM without Google apps | Tap the APK, allow this source, **Install** | Not a Google-certified device. Test on a real one before promising it |
| Custom ROM with a Google apps package | Try tapping first; ADB if it is refused | LineageOS warns that such a package could bring the check along |
| Any phone, with a PC | ADB: `adb install -r <file>.apk` | Google: apps installed with ADB "won't require verification", and there is no waiting period |
| Certified phone, no PC | Tap the APK. Where Google enforces the check, turn on its **advanced flow** first | One-time setup: developer mode, restart, a one-day wait, then confirm with PIN or fingerprint. Can stay on for 7 days or indefinitely; a warning with **Install anyway** remains |

- Enforcement is announced from 2026-09-30 for some app stores in a few countries, and for all apps on certified
  phones worldwide during 2027. It covers Android 8 and later.
- **Updates count too.** Where the check applies, updating an unverified app needs ADB or the advanced flow. The
  guide must say so, because an outdated browser engine is a security risk.
- Updates install over the old version. Never tell people to uninstall first; that deletes their tabs and bookmarks.
- Needs an ARM64 phone with Android 8.0 or later.

## How people check their download

Two different values, both called SHA-256:

| Value | Changes | What it proves |
| --- | --- | --- |
| **File checksum** | With every version | This is exactly the file that was published |
| **Signing certificate fingerprint** | Never | It was signed with VOID HORIZON's key |

Current certificate: `d520df8c7aad18974730e17bb8b4020d332d02aa01549277f080805e5eba3ee5`, name
`CN=VOID HORIZON Personal Android` (no personal details). The private key is never published.

**Publish both values in two places: next to the download and in the GitHub repository.** Someone who could swap
the APK on a site could also swap a checksum printed beside it, so a checksum in one place proves little. After the
first install, Android itself refuses an update signed with a different key.

Commands for the guide:

```powershell
Get-FileHash "Void-Horizon-1.0-arm64.apk" -Algorithm SHA256
```

```bash
sha256sum Void-Horizon-1.0-arm64.apk
apksigner verify --print-certs Void-Horizon-1.0-arm64.apk
```

The first is for Windows and the second for Linux; `apksigner` comes with Android's build tools. The guide also
needs a way to check on the phone itself, tried out before it is recommended.

## Before version 1.0 can go out

- [ ] Google Play services libraries: decide to exclude them or add a licence permission. They are proprietary and
      the GPL alone does not cover handing out an APK with them (`docs/THIRD-PARTY.md`). Removing them affects passkeys.
- [x] **Licences & notices** in the app names the app's own licence and the source address (0.1.20).
- [ ] The exact source commit of the APK is on GitHub before the APK is offered.
- [ ] Decide on the signing key. Recommended: keep the current one, so the owner's phones update to 1.0 with their
      data kept. A new key could not install over the daily app.
- [ ] Version 1.0 has a higher `versionCode` than the last daily build.
- [ ] Check the APK itself for personal details (paths, account names), not only the source. 0.1.20 is clean; repeat for 1.0.
- [ ] Current GeckoView, and every release gate in AGENTS.md and `docs/PERSONAL-APK.md`.
- [ ] Decide how people hear about security updates. The app does not check for new versions of itself.
- [ ] The file is about 220 MB, which is slow over I2P: offer a download that can be resumed.
- [ ] Install guide written and followed step by step on a certified phone and on a custom ROM.
- [ ] Owner go-ahead for building, signing and publishing.

## Sources

- Google: [developer verification](https://developer.android.com/developer-verification),
  [FAQ](https://developer.android.com/developer-verification/guides/faq) and
  [help page](https://support.google.com/android-developer-console/answer/16561738). They disagree on whether Brazil
  is in the first group of countries.
- LineageOS: [Developer Verification](https://lineageos.org/Developer-Verification/), read only through a search
  summary because the page refused automated access. Read it by hand before quoting it.
