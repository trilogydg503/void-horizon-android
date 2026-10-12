# ARCHITECTURE — VOID HORIZON for Android

Status: **Phase 0 — Foundation.** The browser engine is **not chosen yet**.
This document records the verified toolchain, structural decisions, and (once
run) the engine spike evidence the owner uses to pick an engine.

## 1. Toolchain (verified 2026-10-12 against upstream release pages)

| Component | Version | Source / note |
| --- | --- | --- |
| Android Gradle Plugin | 9.4.1 | 9.4 line: Gradle ≥ 9.6.0, JDK ≥ 17, SDK Build Tools ≥ 36.0.0; max API 37. 9.4.0 → 9.4.1 after lint reported the patch release |
| Gradle (wrapper) | 9.6.1 | Distribution SHA-256 pinned in `gradle-wrapper.properties` |
| Kotlin / Compose compiler plugin | 2.4.21 | AGP 9 built-in Kotlin; `org.jetbrains.kotlin.android` is **not** applied |
| Compose BOM | 2026.09.00 | ui 1.12.1, material3 1.4.0 |
| androidx.activity (compose) | 1.13.0 | |
| androidx.core | 1.19.1 | `core-ktx` is now an empty compat artifact, so `core` is used |
| androidx.test runner / ext-junit | 1.7.0 / 1.3.0 | |
| espresso-core (androidTest) | 3.7.0 | Pinned: Compose ui-test pulls 3.5.0, which crashes on API 37 (BUG-001) |
| JUnit | 4.13.2 | |
| compileSdk / targetSdk | 37 (Android 17) | |
| minSdk | 26 (Android 8.0) | Owner-confirmed 2026-10-12 |
| JDK for builds | Android Studio JBR, OpenJDK 25.0.3 | `C:\Program Files\Android\Android Studio\jbr` |
| Android Studio | Quail 4, 2026.1.4 | Supports AGP 7.1–9.4 |

Gradle 9.8.1 exists; 9.6.1 is kept deliberately as the AGP 9.4 default line.
Known lint warnings (accepted, 2026-10-12): that Gradle notice, plus two on the
owner-gated icon set — `mipmap-anydpi-v26` is redundant at minSdk 26
(ObsoleteSdkInt), and the mdpi round icon fails lint's circle heuristic
(IconLauncherShape). The icons are not touched without owner approval.

Test device: **Pixel 9a, Android 17 (SDK 37, sdk_full 37.2, build
DP11.260918.006), System WebView `com.google.android.webview` 156.0.8078.25.**

Candidate engine dependency (spike only, not yet added): `androidx.webkit` 1.17.1
(stable 2026-09-23; minSdk 24). GeckoView version to be verified at spike time.

## 2. Application identity

- Application ID: `com.voidhorizon.browser` (owner-confirmed 2026-10-12).
- Debug builds: `com.voidhorizon.browser.debug`, so a debug build can coexist
  with a future release build without signature conflicts.
- Namespace: `com.voidhorizon.browser`. Visible name: **VOID HORIZON**.

## 3. Structure (current)

Single module `:app`, single activity, Jetpack Compose + Material 3.

| Boundary | Current state |
| --- | --- |
| Browser activity / UI (trusted) | `MainActivity` + `FoundationScreen` placeholder; no engine attached |
| Tab & session manager | not started |
| Horizon Shield | not started; UI states "not active in this build" |
| Profile storage | not started |
| Diagnostics | not started |

Decisions already in the manifest:

- **No permissions** in the scaffold. `INTERNET` arrives with the engine spike.
- **Backups:** `allowBackup="false"`, and both `dataExtractionRules` (Android
  12+) and `fullBackupContent` (≤ 11) exclude every domain, so profiles,
  cookies, history and private data never leave the device. A reviewed
  settings-only allow rule may be added later.
- **Cleartext off** (`usesCleartextTraffic="false"`). Fixture testing over
  `adb reverse` will use a debug-only network security config.
- **Config changes handled in-activity** (rotation, resize, split screen,
  dark/light, font scale, density, locale) so a browsing session and its media
  are never torn down by Activity recreation. Compose recomposes on the new
  configuration.
- `launchMode="singleTask"` so the launcher returns to the existing browser.
- Predictive back opted in; edge-to-edge with `safeDrawingPadding`.
- Release builds: R8 minify + resource shrinking enabled (unverified until
  Phase 4; release builds are a human gate).

## 4. Engine spike — plan (NOT RUN)

Two bounded prototypes, not two browsers. Measure on the owner's phone.

| Area | Android System WebView | GeckoView |
| --- | --- | --- |
| Network blocking | `shouldInterceptRequest` coverage: top-level, iframe, XHR/fetch, media, redirects hops, service workers (`ServiceWorkerController`), WebSockets | Current WebExtension / request-filter APIs |
| Cosmetics / scriptlets | Injection timing, frames, SPAs | Bundled extension/engine support |
| Private browsing | androidx.webkit multi-profile at runtime; isolation proof | Native private sessions; cleanup proof |
| Maintenance | Provider/version on the phone; Play-updated | Bundled; app owns engine updates |
| Packaging | APK size, startup, memory | APK size (per ABI), startup, memory, licenses (MPL-2.0 + any filter engine) |

Fixtures: PC-hosted servers on loopback, two genuinely distinct origins/sites,
mapped with targeted `adb reverse tcp:<port> tcp:<port>` and removed with
`adb reverse --remove tcp:<port>`. Evidence = the fixture server's own request
log showing a blocked cold-load request **never arrived**, while allowed
content did. Cases: first navigation, iframe, popup, redirect, restored tab,
private session.

## 5. Spike findings

Not yet run. Results will be recorded here with labels: automated PASS,
device PASS (agent-observed), owner-confirmed PASS, NOT RUN, BLOCKED, FAIL.

## 6. Engine decision

🛑 Owner decision after the spike. Not made.
