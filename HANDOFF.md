# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
**`AGENTS.md`** (shared contract, wins on conflicts), then `CLAUDE.md`
(Claude-specific context). Update this file at session end and after every
milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-12
- **Branch:** `main` (Git initialized this session; local identity set and verified)
- **Latest implementation commit:** `fdb8d29` feat: add multi-origin Shield fixture servers
- **Working tree:** **dirty** — the Gradle/Compose scaffold is written but **not
  committed**, because it has not built yet (no Android SDK on this PC):
  `build.gradle.kts`, `settings.gradle.kts`, `gradle.properties`,
  `gradle/libs.versions.toml`, `gradle/wrapper/*`, `gradlew`, `gradlew.bat`,
  `app/build.gradle.kts`, `app/proguard-rules.pro`,
  `app/src/main/AndroidManifest.xml`, `app/src/main/java/**`,
  `app/src/main/res/values/*`, `app/src/main/res/xml/*`,
  `app/src/androidTest/**`, `README.md`, `docs/ARCHITECTURE.md`.

## 2. Device

- **Model / Android version / SDK:** not yet recorded
- **Connection:** BLOCKED — no adb on this PC (Android SDK not installed)
- **Last successful install:** none

## 3. What changed

- Owner confirmed **application ID `com.voidhorizon.browser`** (debug suffix
  `.debug`) and **minSdk 26**.
- Git initialized; first commit imports AGENTS.md, CLAUDE.md, this file (moved
  from `docs/` to the root), empty Bug Tracker, launcher icons, generator and
  provenance patches, `.gitignore`/`.gitattributes` (LF; CRLF for `.bat`).
- CLAUDE.md now points at AGENTS.md as the governing contract.
- Toolchain verified from upstream and pinned (details in `docs/ARCHITECTURE.md`):
  AGP 9.4.0, Gradle 9.6.1 (SHA-256 pinned), Kotlin 2.4.21 (AGP built-in Kotlin +
  Compose compiler plugin), Compose BOM 2026.09.00, compile/target SDK 37.
  Builds use Android Studio's JBR (OpenJDK 25.0.3).
- Scaffold (uncommitted): single activity, Compose + Material 3, VOID dark
  palette, honest foundation screen ("no engine, Shield not active"); no
  permissions; all backup/transfer excluded; cleartext off; config changes
  handled in-activity; instrumented test for launch, app ID and no permissions.
- Fixture servers for the spike: `tools/fixtures/shield_fixture_server.py`
  (ports **8711** first party `localhost`, **8712** third party `127.0.0.1`).

## 4. Verification

| Check | Result |
| --- | --- |
| Local Git identity | automated PASS |
| Gradle wrapper distribution SHA-256 vs published | automated PASS |
| `.\gradlew.bat --version` (Gradle 9.6.1, JBR 25.0.3) | automated PASS |
| AGP 9.4.0 / Kotlin 2.4.21 plugin resolution (during `wrapper` configuration) | automated PASS |
| Fixture servers: pages, redirect hop, request log (curl on PC) | automated PASS |
| `lintDebug`, `testDebugUnitTest`, `assembleDebug` | BLOCKED — Android SDK not installed |
| `installDebug`, launch, `connectedDebugAndroidTest` | BLOCKED — no SDK / adb / phone |
| Device check | BLOCKED — no adb |
| Icons regenerate identically on Windows | NOT RUN — numpy/Pillow not installed (Linux check from 2026-10-10 stands) |
| Launcher + themed icon on home screen | NOT RUN — owner-confirmed check |

## 5. Bugs

- **Open:** none
- **Next free ID:** `BUG-001`
- **Upstream / engine gaps:** to be recorded by the Phase 0 spike

## 6. Blocked on owner

1. **Android SDK:** open Android Studio once → Standard setup → accept the SDK
   licenses → Finish (SDK in `%LOCALAPPDATA%\Android\Sdk`).
2. **Phone:** plug in, unlock, USB debugging on, accept the RSA prompt.
3. Later: owner-confirm the launcher and themed icon on the home screen.
4. After the spike: **pick the engine** (WebView or GeckoView).

## 7. Next task

Finish Phase 0 scaffold verification once the SDK exists:

1. Write `local.properties` (`sdk.dir=...`), set `JAVA_HOME` to Studio's `jbr`.
2. `lintDebug`, `testDebugUnitTest`, `assembleDebug` → fix via patch scripts.
3. Device check → `installDebug` → launch → screenshot → `connectedDebugAndroidTest`.
4. Commit the scaffold with README/ARCHITECTURE; owner checks the icon.

**Acceptance:** build + lint pass; app installs over (never wipes) and launches
on the phone showing the foundation screen; instrumented tests pass on the
phone; scaffold committed. Then start the WebView spike.

## 8. Safety notes

- Never uninstall or clear app data on the phone without a human gate.
- Fixture mappings: remove only this project's (`adb reverse --remove tcp:8711`,
  `tcp:8712`); never `--remove-all`. None are active now.
- Debug-only network security config for fixtures; never in release.
- No serials, keystores, signing passwords, or browsing logs in Git.
- A verified Gradle 9.6.1 copy sits in the session scratchpad only (not in repo).
