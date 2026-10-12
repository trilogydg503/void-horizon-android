# VOID HORIZON for Android

**Own your horizon.**

VOID HORIZON is a clear-web browser with built-in ad and tracker blocking,
**Horizon Shield**. This repository is the Android edition. It is separate from
the desktop edition and from the I2P-only Void Browser (Android): no shared
application IDs, profiles, signing keys or network settings.

## Current state — Phase 0, Foundation

What exists today:

- A Kotlin + Jetpack Compose + Material 3 single-activity scaffold that shows a
  VOID-styled foundation screen.
- The VOID HORIZON launcher icon (adaptive, themed/monochrome, legacy, store),
  generated from the same artwork as the desktop icon.

What does **not** exist yet:

- **No browsing engine.** This build loads no web pages and requests no
  permissions, including `INTERNET`.
- **Horizon Shield is not active.** The app says so on screen.
- Tabs, address bar, private browsing, downloads, media — all later phases.

**Engine: GeckoView** (owner decision 2026-10-12, after a measured spike of
both engines; see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) §5–7). It is
not wired into the app yet. GeckoView is bundled, so the project ships engine
security updates itself — check with `.\tools\gecko\Get-GeckoRelease.ps1` and
follow the Gecko bump routine in `CLAUDE.md`.

Engine network policy: certificate-revocation data and Gecko's tracker lists
are kept (Mozilla Remote Settings); Google Safe Browsing is **off by default**
and will become a visible opt-in.

### Engine spikes (Phase 0, not part of the app)

`spike-webview/` (`com.voidhorizon.spike.webview`) and `spike-gecko/`
(`com.voidhorizon.spike.gecko`, GeckoView 158, arm64 only, ~200 MB debug APK)
are throwaway prototypes that measure what each engine lets an app block.
Results and the side-by-side comparison: `docs/ARCHITECTURE.md` §5–6.
They are driven from the PC (WebView shown; for Gecko add
`-Package com.voidhorizon.spike.gecko -Activity .GeckoSpikeActivity -Gate ready`,
optionally `-Private`):

```powershell
python tools\fixtures\shield_fixture_server.py          # separate window
adb reverse tcp:8711 tcp:8711
adb reverse tcp:8712 tcp:8712
.\gradlew.bat :spike-webview:assembleDebug
adb install -r "spike-webview\build\outputs\apk\debug\spike-webview-debug.apk"
$env:ANDROID_SERIAL = "<serial from adb devices>"
.\tools\spike\Invoke-SpikeCase.ps1 -Case cold -Run wv-cold-1 -Fresh
adb reverse --remove tcp:8711
adb reverse --remove tcp:8712
```

Cases: `cold`, `popup-auto`, `redirect`, `redirect-nav`, `media`, `sw`
(`-SwClient $false` for the control run), `ws`. A **LEAK** line means a
blocked request reached the fixture server. Server logs land in
`logs\fixtures\`, spike logs in `logs\spike\` (both git-ignored).

Engine self-traffic: `.\tools\spike\Get-UidTraffic.ps1 -Package <spike package>`
prints the bytes Android counted for that app on Wi-Fi/mobile (run
`adb shell dumpsys netstats --poll` first). Fixture traffic over `adb reverse`
is loopback and is not counted, so any increase is the engine talking to the
outside world on its own.

| | |
| --- | --- |
| Application ID | `com.voidhorizon.browser` (debug: `com.voidhorizon.browser.debug`) |
| minSdk / targetSdk | 26 (Android 8.0) / 37 (Android 17) |
| Toolchain | AGP 9.4.1 · Gradle 9.6.1 · Kotlin 2.4.21 · Compose BOM 2026.09.00 |
| Verified on | Pixel 9a, Android 17 (SDK 37) — install, launch, instrumented tests |

## Setup (Windows 11, PowerShell, no admin)

1. Install **Android Studio Quail 4 (2026.1.4) or newer**, open it once, choose
   **Standard** setup and accept the SDK licenses. The SDK lands in
   `%LOCALAPPDATA%\Android\Sdk`.
2. Point Gradle at Studio's bundled JDK for the current PowerShell session:

   ```powershell
   $env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
   ```

3. Tell Gradle where the SDK is (creates the git-ignored `local.properties`):

   ```powershell
   $sdk = ("$env:LOCALAPPDATA\Android\Sdk" -replace '\\', '/') -replace ':', '\:'
   Set-Content -Encoding ascii "local.properties" "sdk.dir=$sdk"
   ```

   The result looks like `sdk.dir=C\:/Users/<you>/AppData/Local/Android/Sdk`;
   the drive colon must be escaped or lint fails with `PropertyEscape`.

   Opening the project in Android Studio also writes this file.

4. adb, if it is not on `PATH`:

   ```powershell
   $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
   & $adb devices -l
   ```

## Build, test, install

From the repository root:

```powershell
.\gradlew.bat lintDebug
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
.\gradlew.bat installDebug
.\gradlew.bat connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
```

⚠️ **Always pass the `leaveApksInstalledAfterRun` property to
`connectedDebugAndroidTest`.** Without it, the Android Gradle Plugin
**uninstalls the app after the test run**, which deletes the browser profile
on the phone.

With exactly one phone connected, `installDebug` installs over the existing
app and **keeps its data**. With more than one device, set the target first:
`$env:ANDROID_SERIAL = "<serial>"`. Never uninstall or clear app data to fix an
install problem — investigate instead.

Launch on the phone:

```powershell
adb shell monkey -p com.voidhorizon.browser.debug -c android.intent.category.LAUNCHER 1
```

Debug APK output: `app\build\outputs\apk\debug\app-debug.apk`.

## Privacy and network behaviour (current build)

- No permissions, no network requests, no telemetry, no accounts.
- Cloud backup and device-to-device transfer exclude all app data.
- Cleartext HTTP is disabled.

## Launcher icon

Generated by `tools\make_android_icons.py` from the desktop artwork
(`python tools\make_android_icons.py`; needs `numpy` and `Pillow`). The two
scripts in `tools\patches\icons_*.py` record how the themed (monochrome) layer
was reworked; they are already applied. Do not hand-edit the icons; changing or
regenerating them needs owner approval. Home-screen and themed-icon appearance
is verified by the owner on the phone.

## Working on this repository

- [`AGENTS.md`](AGENTS.md) — shared contract for Codex and Claude Code (wins on conflicts).
- [`CLAUDE.md`](CLAUDE.md) — Claude-specific context.
- [`HANDOFF.md`](HANDOFF.md) — live session state and next task.
- [`Bug Tracker.md`](Bug%20Tracker.md) — every product defect.
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — toolchain, structure, engine spike.

Changes to existing source go through Python patch scripts in `tools\patches\`.

## Troubleshooting

- `SDK location not found` → do Setup step 3, or open the project in Android Studio once.
- `JAVA_HOME is not set` / wrong Java → do Setup step 2 in the same PowerShell window.
- `adb devices` shows `unauthorized` → unlock the phone and tap **Allow** on the USB debugging prompt.
