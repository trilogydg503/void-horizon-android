# ARCHITECTURE — VOID HORIZON for Android

Status: **Phase 1 deliverables plus Phase 2 bookmarks/history/restore/private tabs; further gates remain.** Engine: **GeckoView** (owner decision
2026-10-12, §7). This document records the verified toolchain, structural
decisions, and the engine spike evidence behind that decision.

2026-10-29 Slice 3 adds local `browser/PageShare` rules and trusted
`ui/PageShareButton`. Only the committed loaded document can be shared; text/plain
leaves the app through Android's chooser after an explicit tap. Clean-link copies
use reviewed parameter rules without fetching, reloading or changing the document.
No new dependency, permission or endpoint. See [PAGE-SHARING.md](PAGE-SHARING.md).

Slice 4 keeps a bounded process-local URL list in `TabManager` using
`ClosedTabRules`; it is never serialized. `TabsPanel` exposes normal-only undo,
selection and clear controls in a single scrolling sheet. Reopen creates a new
normal session through the existing navigation/Shield gate. Session/media/form
objects are never retained in the undo list. See [REOPEN-TABS.md](REOPEN-TABS.md).

## 1. Toolchain (verified 2026-10-12 against upstream release pages)

Slice 7c adds fixed list selection in native Shield preferences/INIT. Six prebuilt
recipes per variant cover Balanced/Strict with both core lists or either core list;
the reviewed uBO subset always remains. Startup, update and rollback use only the
selected recipe, with separate stored slots. Bundled loads verify SHA-256 and
canaries (BUG-084). No new list, dependency, permission or network source. See
[SHIELD-LIST-SELECTION.md](SHIELD-LIST-SELECTION.md).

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
| GeckoView | 162.0.20261218144139 | **162.0.2** since 2026-12-21: stability release, no security advisory listed for it (SVG text tab crash, reversed right-to-left text, blank page after a link, WebRTC fingerprint case, `dom.fetch.streaming_upload` now off). Android audio backend changed: cubeb AAudio asks `AudioManager` for sample rate and buffer size instead of opening a dummy stream (Bug 2099037). POM revision `b9752a64…` = git `240969af…` = tag `FIREFOX_162_0_2_BUILD1` / `FIREFOX-ANDROID_162_0_2_BUILD1` (hg json-rev, Lando and GitHub agree); 26/26 prefs at that tag. POM dependency set and `api.txt` identical to 162.0.1. AAR: same file list, manifest and consumer `proguard.txt` identical, -58,198 bytes (94,011,155; `libxul.so` -84,288). `omni.ja`: same 4,103 entries; only build identity, `WebRequestUpload.sys.mjs` (streamed bodies are no longer read) and the OneCRL revocation dump changed; no Remote Settings collection added. Before: **162.0.1** since 2026-12-15: MFSA 2026-142 (impact High: CVE-2026-151049, invalid pointer in Layout: Generated Content, Lists, and Counters). POM revision `fdd738b6…` = git `ce6adfe3…` = tag `FIREFOX_162_0_1_BUILD1` / `FIREFOX-ANDROID_162_0_1_BUILD1` (hg json-rev and GitHub agree); 26/26 prefs at that tag. POM dependency set and `api.txt` identical to 162.0. AAR: same file list, manifest and consumer `proguard.txt` identical, +18,795 bytes (94,069,353; `libxul.so` +62,080). `omni.ja`: same 4,103 entries; default-pref changes only in WebRTC SDP parsing (`webrtc-sdp` with failover) and `media.peerconnection.allow_old_setParameters` (off, `*.google.com` allowlist); OneCRL revocation dump refreshed; no Remote Settings collection added. Before: **162.0** since 2026-12-08: Firefox 162 (MFSA 2026-136, impact High: 61 high, 0 critical; one Android item, CVE-2026-147105 Reader Mode in Firefox for Android, moderate, a Fenix feature we do not use). POM revision `9fa68de0…` = git `28eab01a…` = tag `FIREFOX-ANDROID_162_0_BUILD2` / `FIREFOX-ANDROID_162_0_RELEASE` (hg json-rev); 26/26 prefs at that tag. POM dependency set identical to 161.0.1. `api.txt`: `PictureInPictureController.SessionPictureInPicture.setKeepActive` now returns `boolean`; added experimental credit-card security-code capture settings, `IPProtectionController.AuthProvider.onTokenRejected`, `SessionPdfFileSaver.save(boolean)`, `proguardUuid` — none used (no autocomplete storage delegate, so no card capture). AAR: same file list, manifest identical, +602,027 bytes (94,050,558); consumer `proguard.txt` adds `-keepnames` for Play-services FIDO Parcelables (a WebAuthn hang fix) and SnakeYAML. Offline notices: only the GeckoView entry changed. Before: **161.0.1** since 2026-12-02: POM revision `7a5e357c…` = tag `FIREFOX_161_0_1_BUILD1` (hg-edge; a desktop Wayland backout); Mozilla's index later lists MFSA 2026-139 for 161.0.1; POM dependency set and AAR manifest identical, no native or asset file added or removed; 26/26 prefs at that tag. Before: Firefox 161 (MFSA 2026-131, impact High: 59 high, 0 critical). POM revision `b00bde68…` = git `9c70d5d4…` = tag `FIREFOX_161_0_BUILD1` (hg-edge tags and Lando hg↔git agree); bumped 2026-11-24, 26/26 prefs at that tag. POM dependency set and `api.txt` identical to 160.0.1; changelog adds only `ScrollCaptureCallback` (Android scrolling screenshots, no API to call). AAR manifest: the non-exported `socket` child-process service is gone (socket process removed, with `network.process.enabled` and its prefs); the already-reviewed `GeckoClipboardContentProvider` is unchanged. New native `libEGL_angle.so`/`libGLESv2_angle.so` (ANGLE) ship but stay off on Android (`webgl.disable-angle` true, `gfx.webrender.enable-angle` false). `network.http.dictionaries.enable` (HTTP Compression Dictionaries) now true in release. AAR +2,001,328 bytes (93,505,568). Offline notices: only the GeckoView entry changed. From 160.0.1: Mali `BlitFramebuffer` and `ChannelMediaDecoder` fixes (MFSA 2026-130). From 160.0: `api.txt` added experimental picture-in-picture API (unused), removed `IPProtectionController.SERVICE_STATE_OPTED_OUT` (unused); `network.captive-portal-service.enabled` lives in `StaticPrefList.yaml`; `onExternalResponse` receives a Gecko-validated download file name. Needs the BUG-073 re-enable of the built-in Shield after updating a 158 profile (GAP-GK-10) |
| JUnit | 4.13.2 | |
| compileSdk / targetSdk | 37.2 / 37 (Android 17) | GeckoView AAR requires the minor API level |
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

Spike-only engine dependency: `androidx.webkit` 1.17.1 (stable 2026-09-23;
minSdk 24). Shipped engine is GeckoView; the release checker reports pinned =
latest 158.0.20261007201254 on 2026-10-13. Mozilla's advisory index and the
[AGP compatibility table](https://developer.android.com/build/releases/agp-9-4-0-release-notes)
and [Compose compiler setup](https://developer.android.com/develop/ui/compose/setup-compose-dependencies-and-compiler)
were rechecked; no toolchain bump this session.

## 2. Application identity

- Application ID: `com.voidhorizon.browser` (owner-confirmed 2026-10-12).
- Debug builds: `com.voidhorizon.browser.debug`, so a debug build can coexist
  with a future release build without signature conflicts.
- Namespace: `com.voidhorizon.browser`. Visible name: **VOID HORIZON**.

## 3. Structure (current)

2026-12-05 adds `print/`: `PrintSelectionDelegate` extends GeckoView's
`BasicSelectionActionDelegate` with a **Print** toolbar action (after Select all; normal and
private tabs, never password fields or where Copy is refused). The GeckoView host attaches it to the shown
session and detaches it on switch/release. `TextPrintAdapter` renders only the selection's plain
text to a PDF (`StaticLayout` + `PdfDocument`, worker thread) for Android's `PrintManager`;
`SelectionPrint` holds the unit-tested rules. No permission, dependency, engine pref or network
change. See [PRINT-SELECTION.md](PRINT-SELECTION.md).

BUG-105 (2026-11-04) adds an event-driven handoff to the existing static YouTube
background script: a trusted natural end of an observed playing hidden finite
video refreshes only the site's existing idle guard. `media/MediaPlayback` also holds
the media foreground service, audio focus and a timed wake lock for at most 45 s when
hidden media ends by itself, because Android refuses a new foreground service from the
background and freezes the app without one. BUG-106 also makes that page's session active for
the wait only, because Gecko otherwise throttles or suspends the hidden page's timers. BUG-125 starts
the same wait when Gecko reports a hidden track's end only as a pause. No new
permission, autoplay permission, engine preference, filter rule or dependency changes.
Candidate verification and live limitations: [YOUTUBE-BACKGROUND.md](YOUTUBE-BACKGROUND.md).

Slice 12 adds `engine/PageDisplaySettings` and `ui/PageDisplayButton`: global local
web text size and force zoom via public native runtime APIs, applied before first
navigation and without a settings-triggered reload/session replacement. Follow Android
is the default; fixed text disables automatic following before setting its factor.
The supported `browser.display.os-zoom-behavior=2` pref selects text-only scaling;
Firefox 159's default mode 1 otherwise magnifies the entire page (BUG-099).
Normal/private sessions share only these explicit preferences. No page bridge or new
dependency/endpoint. See [PAGE-DISPLAY.md](PAGE-DISPLAY.md).

Slice 11 uses GeckoView's existing bundled PDF.js viewer. `PdfDocumentState` guards
native `isPdfJs()` recognition across navigation/session changes and bounds event-driven
queries. The strip/notice distinguishes PDFs from ordinary HTML Shield bindings; no
page bridge, custom renderer or dependency is added. Explicit attachment responses
keep the existing confirmation/storage path via the source-verified
`browser.download.open_pdf_attachments_inline=false` preference (BUG-097), preserving
strict navigation policy. Engine pref check: 25/25 at Firefox 159. Verification and
documented limits: [PDF-TABS.md](PDF-TABS.md).

Slice 8 adds the request inspector. The Shield background keeps one optional inspected tab
(`inspector.js`) and, only for that tab, reports each `onBeforeRequest` decision as a `REQUEST`
event on the existing native port, already reduced to a scheme plus registrable site or a
generic label. `shield/RequestInspector` validates it against that closed vocabulary and keeps
at most 200 rows in memory; the port reconnecting, tab changes and tab close end it. No new
port, permission or network path. See [REQUEST-INSPECTOR.md](REQUEST-INSPECTOR.md).

Slice 9 adds `engine/CookiePolicy`: `BrowserEngine.create` sets `cookieBehavior` and
`cookieBehaviorPrivateMode` explicitly (5 = isolate, the default; 1 = block third-party on the
owner's opt-in) before the runtime starts, and the Shield-panel switch updates the live
`ContentBlocking.Settings`. No new pref in `engine-prefs.json`; the GeckoView API is
compile-checked on every bump. See [THIRD-PARTY-COOKIES.md](THIRD-PARTY-COOKIES.md).

Slice 6b adds a bounded inert `profile/BookmarkImport` tokenizer and pure merge
plan, a content-document reader on the IO dispatcher, and trusted preview/confirm
UI. Atomic persistence precedes publication; no engine/navigation API is invoked.
There is no HTML renderer, new dependency or manifest component. The final write
uses the existing synchronous bookmark writer. See [BOOKMARK-IMPORT.md](BOOKMARK-IMPORT.md).

2026-10-18 landscape layout, BUG-056: short, wide available windows (at least
480dp wide, under 480dp high) collapse
secondary tool rows behind Tools. Shield state/details remain in a compact row;
startup/privacy errors and normal warnings remain visible. The address editor
and GeckoHost retain their composition positions across expansion/rotation.
No engine, media, profile, dependency or network-policy change. Tests and layout
limits: [`ACCESSIBILITY.md`](ACCESSIBILITY.md).

2026-10-18 audit: BUG-054 makes startup permission cleanup fail closed. Errors,
null lists and a 5-second timeout keep navigation blocked, show a retry action,
and ignore late timed-out results. A successful real query releases queued pages;
the explicit Shield bypass does not override this privacy gate. Release manifest,
backup-resource/asset audit, R8 consumer rules and pending signing/device gates:
[`RELEASE-PLAN.md`](RELEASE-PLAN.md). No release APK/R8 runtime evidence is claimed.

2026-10-15 HTTP exceptions: owner approved session-scoped normal-origin consent.
`browser/HttpErrorPage` returns a self-contained CSP-restricted local error document
only for HTTPS-only failures with active Shield. Its trusted button calls Gecko's
supported API; certificate errors never get it. BrowserTab tracks the warning as
an error, not a History commit (BUG-051), and shows a committed HTTP indicator.
Gecko force-strips private/container IDs for this permission; a container attempt
failed on the phone. Private exceptions are unavailable. `PrivateTransport` plus
the extension's pre-readiness/pre-Off guard deny private ordinary HTTP/WS across
all request types (BUG-050), preserving HTTPS/WSS and loopback behavior. Native
private storage/lifecycle architecture is unchanged. The HTTP timeout probe is now
explicitly off in engine-prefs. API findings, limits and fixtures:
[`HTTP-EXCEPTIONS.md`](HTTP-EXCEPTIONS.md).

Single module `:app`, single activity, Jetpack Compose + Material 3.

2026-10-15 accessibility layout slice: `ui/ResponsiveToolbar` measures five stable
children into one or two rows without replacing the editor or engine view. Tool
rows use FlowRow; Find gets a full-width input and IME-aware bring-into-view group.
Browser chrome scrolls within 65% of inset/IME-adjusted height, preserving page
space; start-page text scrolls. Tabs expose `Role.Tab`/selected semantics and a
panel heading. No engine, media architecture, profile or network-policy change.
Device tests/audit and outstanding TalkBack checks: [`ACCESSIBILITY.md`](ACCESSIBILITY.md).

2026-10-15 performance baseline: `MainActivity` reports the platform's Fully drawn
via `ReportDrawnWhen { engine.navigationAllowed }` (activity-compose, no new
dependency), so startup "ready" means Shield attached and BUG-036 cleanup done.
`tools/perf/Measure-Performance.ps1` (cold/hot start, PSS, idle CPU; owner session
set aside and restored) and `PerformanceBaselineTest` (tab-churn memory, media while
using chrome). Measured process model: one Gecko content process per open tab
(~100 MB each), plus main, GPU and crash-helper processes. Results and limits:
[`PERFORMANCE.md`](PERFORMANCE.md).

2026-10-14 downloads-list slice: `download/DownloadLedger` persists only terminal
normal-transfer metadata (schema v1, 100 rows / 256 KiB, serialized/fsynced atomic
writes, damaged copies retained and newer versions protected). No source URLs or
private downloads are journaled. `download/DownloadFiles` validates exact MediaStore
row ownership/identity before tap-driven ACTION_VIEW or confirmed Delete; program
files cannot open. `ui/DownloadsPanel` shows active Cancel plus saved outcomes,
Remove entry and Delete file. No new permission, endpoint, service or dependency.
Android 8–9 retains the existing app-folder save path and list metadata without
Open/Delete file controls. Background-safe transfers remain later work. Details:
[`DOWNLOADS.md`](DOWNLOADS.md). Historical basic-download table entry below describes
the original response-streaming implementation; it remains the transfer mechanism.

2026-10-14 permission slice: `permissions/CapturePermissions` is attached before
every GeckoSession opens and owns exact-origin per-document camera/microphone
consent. `CaptureRuntime` holds one Android permission callback; MainActivity
owns its ActivityResult launcher. Pending requests are invalidated on navigation,
selection/lifecycle changes and close (BUG-032 synchronizes trusted UI navigation).
`ui/SitePermissions` adds Blocked / Ask for this page and explicit Block-and-reload
revocation. No permission grants or private origins are persisted by the app.
Site notifications remain denied; autoplay/DRM retain engine policy.
Android grant/revocation owner-confirmed 2026-10-14 (normal + private).

2026-10-14 location slice: the same controller answers `PERMISSION_GEOLOCATION`
for the top-level origin only (site consent first, then Android's dialog; Precise or
Approximate). Gecko's following Android-permission step is granted once, for that
document. `permissions/StoredSitePermissions` (BUG-036) removes GeckoView's stored
answers for app-answered types at startup (navigation waits, bounded 5 s), after
each answer and on page commit, using `setPermission(…, 0)` (UNKNOWN_ACTION =
removal; documented `VALUE_PROMPT` would store a new record). Location source:
Android `LocationManager` only; `geo.provider.use_mls`/`geo.provider.testing`
pinned false in `engine-prefs.json`. No dependency or endpoint change. See
`SITE-PERMISSIONS.md`.

| Boundary | Current state |
| --- | --- |
| Engine spikes (not shipped) | `:spike-webview` (`com.voidhorizon.spike.webview`), `:spike-gecko` (`com.voidhorizon.spike.gecko`) |
| Application | `VoidHorizonApp` — owns the single `BrowserEngine` and the tab; creates nothing in `onCreate` (Gecko child processes also run it) |
| Engine | `engine/BrowserEngine` — one `GeckoRuntime`, prefs from `assets/gecko/engine-prefs.json` rendered by `engine/EngineConfig` into `files/gecko/engine-config.yaml` (`configFilePath`), Shield install + truthful `ShieldStatus` |
| Horizon Shield | Built-in extension `assets/shield/` 0.4.0 (MV2 `webRequestBlocking`, synchronous listener, decisions await engine + local exception config). Ghostery 2.20.3 (since 2026-12-01) + bundled EasyList/EasyPrivacy + uBO YouTube subset and uBO scriptlet/redirect resources (GPL-3.0, BUG-005), debug fixture rules, cosmetics via `tabs.insertCSS`. Scriptlets: per-host MAIN-world `document_start` registrations via MV2 `contentScripts.register` (normal: Off sites excluded; private: separate registration); READY waits for them. `site-policy.js` handles PSL-scoped normal exceptions and bounded per-document counts; `shield/ShieldController` validates background controls and read-only session binding. `ui/ShieldPanel` displays actual state/list versions separately from Gecko engine data. Details: `docs/FILTER-ENGINE.md`, `docs/SHIELD-PANEL.md` |
| Tabs | `browser/TabManager` (owned by `VoidHorizonApp`; ≥1 tab, cap 32; new/select/close; page new-window requests → new tab with an unopened session for Gecko, bound to Shield first; `close()` releases media, Shield binding, session and ready-listener). One `GeckoView` shows the selected tab's session (`setSession` releases the previous one). `ui/TabsPanel` switcher |
| Tab | `browser/BrowserTab` — one `GeckoSession` owned outside Compose; first navigation waits for Shield READY or an explicit "browse without Shield" choice; crash → notice, nothing reloads/plays until Reload; load error → `LoadFailure` notice with Retry, no bypass (BUG-015) |
| Address bar / navigation policy | `browser/AddressInput` (HTTPS-first, local hosts http, `.onion`/`.i2p` guard before every fallback, unsafe schemes refused, malformed explicit URLs stay local), `browser/SearchProvider` (DuckDuckGo or Bing HTTPS query on Go), `browser/SearchSettings` (local DuckDuckGo/Bing/Disabled choice and the local-suggestions switch), `browser/AddressSuggestions` (local bookmark/history rows, Slice 5), `browser/NavigationPolicy` (external schemes denied, never auto-launched) |
| Browser activity / UI (trusted) | `MainActivity` + `ui/BrowserScreen` (toolbar, Shield strip, notices, Compose-hosted `GeckoView`, predictive back walks history) |
| Downloads | `download/DownloadController` (app-owned): `ContentDelegate.onExternalResponse` → confirmation (one pending offer; extra offers closed unread) → worker thread copies Gecko's `WebResponse.body` to MediaStore Downloads (`IS_PENDING` until complete; API 29+, no permission) or the app's external Download folder (< 29); cancel/failure deletes the entry. `download/DownloadNames` (pure) sanitizes names and flags apps/executables. `ui/DownloadsUi` prompt + status. Never opens files; no notification permission used |
| Profile storage | `profile/BookmarkStore`: `files/profile/bookmarks.json`, `{"version":1,…}`, atomic temp-file + `ATOMIC_MOVE` writes; unreadable file renamed aside and kept; newer version read-only; only policy-allowed http(s) URLs; bounded sizes. `ui/BookmarksPanel` manager. `profile/SessionStore`: versioned `files/profile/session.json`, 32-tab/1 MiB bounds, coalesced worker writes with fsync + atomic replacement, damaged files kept/newer files protected, visible recovery errors. Normal address/title/order/selection restore; only selected page loads through Shield, background pages wait until selected; no history/forms/scroll/media state serialization. Private Gecko sessions excluded. GeckoView keeps its own profile (cookies, site data). See `docs/SESSION-RESTORE.md`. `profile/HistoryStore`: `files/profile/history.json` v1, fed only by GeckoView `HistoryDelegate.onVisited` top-level, non-redirect-source, non-error visits of normal sessions; one entry per address, 5,000 entries/4 MiB, coalesced fsync'd atomic writes, hostile records dropped, damaged file kept aside (purged by Clear), newer schema untouched; no `getVisited`. `ui/HistoryPanel`. See `docs/HISTORY.md` |
| Private browsing | Native `usePrivateMode(true)` sessions; popups and recovery retain mode; shared temporary private context ends on last close. No private History/session persistence; private media metadata generic; `FLAG_SECURE` while any private tab is alive. Details and evidence: `docs/PRIVATE-TABS.md` |
| Diagnostics | Normal blocked requests may appear in debug-only `VHEngine` log; private URLs excluded. Gecko network file logging disabled in all builds for private browsing; prior project `net.log*` files removed on startup. Per-UID socket sampling remains available |
| Media (BUG-016) | `media/MediaPlayback` (app-owned): GeckoView `MediaSession.Delegate` → platform `MediaSession` + MediaStyle notification, Android audio focus forwarded via `notifySystemAudioFocusChange`, becoming-noisy pause. `media/MediaPlaybackService`: `mediaPlayback` foreground service only while media is active, not sticky, task removal stops. YouTube visibility shim `assets/shield/youtube-background.js` (MAIN world, manifest content script). |

**Permissions (merged manifest):** `INTERNET`, `FOREGROUND_SERVICE`,
`FOREGROUND_SERVICE_MEDIA_PLAYBACK` (ours) plus three normal, install-time
permissions merged from GeckoView: `ACCESS_NETWORK_STATE`, `WAKE_LOCK`,
`MODIFY_AUDIO_SETTINGS`. Runtime (dangerous) permissions, requested only after
explicit per-page consent: `CAMERA`, `RECORD_AUDIO` (2026-10-14) and
`ACCESS_COARSE_LOCATION`, `ACCESS_FINE_LOCATION` (2026-10-14, location slice;
hardware location features `required="false"`). The media notification is exempt
from `POST_NOTIFICATIONS`. Pinned by `FoundationLaunchTest`.
`MainActivity` is exported; the merged release manifest also exports AndroidX's
`ProfileInstallReceiver`, guarded by the privileged `android.permission.DUMP`
(corrected by the 2026-10-18 release audit). `MediaPlaybackService`, all GeckoView
services and the Startup provider are `exported="false"`. Since 2026-10-14 `MainActivity` also declares `VIEW`
(http/https, DEFAULT + BROWSABLE) and `SEND` (`text/plain`) filters. `browser/IncomingLinks`
re-validates every incoming intent, because explicit intents bypass filters, and
`TabManager.openIncoming` opens a new normal tab (link) or a shared-text card that waits
for the user. See `docs/INCOMING-LINKS.md`.

**Background media evidence (2026-10-12):** without a foreground service the
cached-app freezer froze all app processes 60–90 s after Home; GeckoView sets
the session inactive when its surface is destroyed, so pages see `hidden`
(YouTube then pauses itself). See Bug Tracker BUG-016.

**Engine config delivery:** an explicit `configFilePath` is honoured in all
builds (GeckoRuntime.java 158, lines 512–534; the debuggable check applies only
to the default `/data/local/tmp` path). The mechanism is Gecko's `DebugConfig`,
so a future Gecko could restrict it — the bump routine's self-traffic check
would catch that.

**Single-tab simplifications (slice 1):** popups/`target=_blank` open in the
same tab; **DuckDuckGo search** (owner's later instruction on 2026-10-12,
superseding the earlier “none for now” decision; no suggestions; configurable
to Disabled with a local persistent setting); HTTPS-only mode is on. The
owner decided on 2026-10-12 to **keep** Gecko's "continue to HTTP" option, but
GeckoView does not show Gecko's interstitials: every top-level failure, incl.
`WebRequestError.ERROR_HTTPS_ONLY`, reaches `NavigationDelegate.onLoadError`,
and returning null halts the load. Since BUG-015 the tab shows a trusted
notice with Retry (`browser/LoadFailure.kt`) and **no** bypass. Owner
decision 2026-10-12: a deliberate per-site "Open insecure site" button comes
later (needs an engine exception mechanism); no
downloads, prompts (alerts are dismissed) or site permissions (GeckoView
default: denied).

### 3.2 Search slice verification (Pixel 9a, Android 17, 2026-10-12)

- Automated PASS: `:app:lintDebug :app:testDebugUnitTest :app:assembleDebug
  :app:assembleDebugAndroidTest`; 17 unit tests, 0 lint errors (5 warnings,
  2 hints; toolchain/icons/arm64 scope and SharedPreferences KTX suggestion).
- Device PASS (agent-observed): `:app:connectedDebugAndroidTest
  -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true`, 12/12.
  Submit-only search, disabled mode, persistent selection without navigation,
  BUG-006 malformed separate-network guard, BUG-007 settings keyboard dismissal,
  and existing startup/focus checks.
- First device run 10/11: privacy test raced the preceding real DuckDuckGo
  redirect; isolated with a stable local fixture and rerun successfully.
- DuckDuckGo result page visibly loaded after address-bar Go; local ignored
  screenshot `logs/duckduckgo-results.png`. No profile wipe or media changes.
- Bundled Gecko release check: 158.0.20261007201254 still current; unchanged.
- Shield `Invoke-AppCase.ps1 -Case cold -Run ddgcold1` and `-Case engine
  -Run ddgengine1`: device PASS, 0 LEAKs, all allowed controls arrived; exception
  arrived and cosmetic report was hidden. `Watch-UidSockets.ps1 -Package
  com.voidhorizon.browser.debug -Launch -Seconds 30`: device PASS, one approved
  endpoint, 0 unapproved. Fresh profile traffic not rerun (no data wipe).
- YouTube ads remain owner-reported BUG-005; reproduction/fix NOT RUN.

### 3.1 Phase 1 slice 1 device verification (Pixel 9a, Android 17, 2026-10-12)

| Check | Result |
| --- | --- |
| `installDebug` over the Phase 0 app | device PASS — `firstInstallTime` unchanged (data kept) |
| Launch, Shield READY before any page, truthful strip text | device PASS (screenshot `vh_shot_shell1.png`) |
| Fixture `cold` page typed into the app's own address bar (run `app2`, `app3`) | device PASS — 7 requests reached the server, **0 LEAKs**, 8 Shield blocks |
| Instrumented tests (8) incl. IME Go → focus released, search text sends nothing, `.onion` notice, Shield active with pipeline rules, policy prefs written, exact permission set | device PASS 8/8 (`leaveApksInstalledAfterRun=true`) |
| Engine self-traffic, fresh launch, 60 s (`tools\spike\Watch-UidSockets.ps1`) | device PASS — 1 endpoint, `content-signature-2.cdn.mozilla.net:443` (approved), 0 unapproved; ~10.8 KB in / 2 KB out per launch |
| App first-run (fresh profile) host list — owner-approved one-time `pm clear` of the debug app | device PASS — 120 s, 20.8 MB in / 265 KB out; endpoints: `firefox-settings-attachments.cdn.mozilla.net`, `content-signature-2.cdn.mozilla.net` (approved) and UDP/53 to the phone's own configured DNS server (Gecko `network.dns.native_https_query`; see GAP-GK-6) |

**Self-traffic method:** `Watch-UidSockets.ps1` (per-UID `/proc/net/*`
sampling matched against the approved hosts' DNS answers) is the primary
check. In-app `MOZ_LOG` proved unreliable for this (partial, NUL-padded file
spanning processes) and is supplementary only.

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

## 4. Engine spike — plan (run 2026-10-12; results in §5–6)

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

Labels: automated PASS, device PASS (agent-observed), owner-confirmed PASS,
NOT RUN, BLOCKED, FAIL. "Leak" = a request the spike rules block was found in
the **fixture server's own log** (`logs/fixtures/requests.jsonl`).

### 5.1 Android System WebView — run 2026-10-12

Module `:spike-webview` (`com.voidhorizon.spike.webview`, never released).
Pixel 9a, Android 17 (SDK 37), `com.google.android.webview` 156.0.8078.25,
androidx.webkit 1.17.1. Safe Browsing and WebView metrics disabled in the spike
(manifest meta-data + `safeBrowsingEnabled = false`) so the engine made no
self-initiated traffic during measurement. Reproduce with
`tools\spike\Invoke-SpikeCase.ps1` (see its header).

Mechanism: `WebViewClient.shouldInterceptRequest` returning an empty 403 for
blocked URLs; `shouldOverrideUrlLoading` cancelling blocked navigations;
`ServiceWorkerController.setServiceWorkerClient` for worker fetches. The client
is set on every WebView (including `onCreateWindow` popups) before its first
navigation.

| Case (run id) | Result | Evidence |
| --- | --- | --- |
| Cold load: script, image, fetch, XHR, iframe (`wvcold1`) | device PASS — 0 leaks, 7/7 allowed arrived | All six blocked requests offered to the app and blocked |
| Blocked image inside an allowed cross-site iframe (`wvcold1`) | device PASS — 0 leaks | `/ads/frame-inner.gif` intercepted; `/ok/frame-inner.gif` arrived |
| Popup via `window.open`, no gesture (`wvpopup1`) | device PASS — 0 leaks | Popup WebView created with the client before its first navigation |
| Media `<audio>` source (`wvmedia1`) | device PASS — 0 leaks | Blocked source intercepted; allowed source arrived |
| Main-frame redirect allowed → blocked (`wvrnav1`) | device PASS — 0 leaks | `shouldOverrideUrlLoading` saw the hop (`redirect=true`) and cancelled it |
| **Subresource redirect allowed → blocked (`wvredir1`)** | **FAIL — 1 leak** | The 302 hop to `/ads/after-redirect` was **never offered** to `shouldInterceptRequest` |
| Service-worker fetch, SW client on (`wvswon1`) | device PASS — 0 leaks | Worker's `/track/sw-beacon` intercepted (`source=sw`) |
| Service-worker fetch, SW client off — control (`wvswoff1`) | FAIL as expected — 1 leak | Proves the test is sensitive; the SW client is mandatory |
| **WebSocket `ws://` (`wvws1`)** | **FAIL — 1 leak** | WebSocket handshakes are never offered to the app |
| `WebStorage.deleteAllData()` reset | observation | Did not remove the service-worker registration before the next load |
| Engine features at runtime | recorded | `MULTI_PROFILE`, `SERVICE_WORKER_*`, `DOCUMENT_START_SCRIPT`, `WEB_MESSAGE_LISTENER`, `SAFE_BROWSING_ENABLE` all **true** |
| Private profile isolation (multi-profile) | NOT RUN | Feature present; isolation still to be proven |
| Cosmetic filtering | NOT RUN | `DOCUMENT_START_SCRIPT` available for injection |

**Engine gaps (WebView, not app bugs):**

1. **Subresource redirect hops bypass interception.** A blocked URL reached via
   a redirect from an allowed URL is fetched. Real-world impact: trackers
   behind allowed redirectors/CDNs. No supported API sees the hop; re-fetching
   resources ourselves is ruled out by AGENTS.md §9. Possible partial
   mitigation: none at network level.
2. **WebSockets bypass interception.** Partial mitigation only: a
   document-start script wrapping `WebSocket` (page-level, bypassable).
3. Service workers are covered only if the process-wide SW client is installed
   before any worker starts.

**Size / memory (debug build, single sample):** spike APK 1.4 MB (engine is
the system WebView). After a cold load: app process 176 MB PSS + renderer
30 MB PSS ≈ 206 MB.

### 5.2 GeckoView — run 2026-10-12 (owner-approved)

Module `:spike-gecko` (`com.voidhorizon.spike.gecko`, never released).
`org.mozilla.geckoview:geckoview-arm64-v8a:158.0.20261007201254` (MPL-2.0)
from `maven.mozilla.org` (repository restricted to the `org.mozilla.geckoview`
group). Requires **compileSdk 37.2** (AAR metadata); AGP auto-installed SDK
Platform 37.2. POM also pulls `play-services-fido`, media3/ExoPlayer and
snakeyaml.

Mechanism: a **built-in WebExtension** (`assets/shield/`, MV2,
`webRequest` + `webRequestBlocking`, `incognito: spanning`) cancels blocked
requests in `onBeforeRequest` and reports each decision to the app by native
messaging. Installed with `WebExtensionController.ensureBuiltIn`; allowed in
private browsing with `setAllowedInPrivateBrowsing`. GeckoView has no
`shouldInterceptRequest` equivalent; navigation callbacks are observe-only here.

| Case (run id) | Result | Evidence |
| --- | --- | --- |
| Cold load: script, image, fetch, XHR, iframe, iframe-inner (`gkcold1`) | device PASS — 0 leaks, 7/7 allowed arrived | Preloader requests were also offered and blocked |
| **Subresource redirect allowed → blocked (`gkredir1`)** | **device PASS — 0 leaks** | The redirect hop was offered to `onBeforeRequest` and cancelled (WebView leaked here) |
| Main-frame redirect (`gkrnav1`) | device PASS — 0 leaks | Hop seen as `main_frame` and cancelled |
| **WebSocket `ws://` (`gkws1`)** | **device PASS — 0 leaks** | `type=websocket` offered and cancelled (WebView leaked here) |
| Media `<audio>` (`gkmedia1`) | device PASS — 0 leaks | `type=media` |
| Service-worker fetch (`gksw1`) | device PASS — 0 leaks | No separate hook needed |
| Popup, scripted (`gkpopup1`) | NOT RUN (inconclusive) | Gecko's popup blocker stopped the gesture-less `window.open` |
| Popup with test pref `dom.disable_open_during_load=false` (`gkpopup3`) | device PASS — 0 leaks | Extension applies runtime-wide; popup's blocked image cancelled |
| Private session: cold + WebSocket (`gkpriv1`, `gkprivws1`) | device PASS — 0 leaks | Requests reported `incognito=true` |
| **Startup race: load before Shield ready** (`gkracenone1-3`, `gkraceinstalled1-3`) | device PASS — 0 leaks in 6/6 | Load requested ~650–730 ms before the install callback; Gecko appears to hold requests until blocking `webRequest` listeners start (mechanism not verified in source) |
| `gkpopup2` | spike-tooling flake | Activity logged REJECT right after reinstall; not reproduced |

**Self-initiated traffic (measured, not assumed).** Method: Android per-UID
netstats (`tools\spike\Get-UidTraffic.ps1`, after `dumpsys netstats --poll`;
loopback fixture traffic is not counted — the WebView spike UID shows
**0 bytes** after 10+ runs) plus Gecko's own `MOZ_LOG` (`nsHostResolver`,
`nsHttp`, `sync`). GeckoView config: `ContentBlocking.SafeBrowsing.NONE`,
remote debugging off, and prefs off for captive portal, connectivity service,
telemetry, health report, add-on updates, DNS prefetch, predictor, push and
`browser.safebrowsing.*` v4 features.

| Measurement | Result |
| --- | --- |
| Fresh Gecko profile, 120 s idle on a fixture page (`gkfirst1`) | **27.6 MB received, 311 KB sent** |
| Existing profile, 45 s run (`gknet1`) | 0 B in the per-run delta; log shows only `localhost` (periodic sync interval not measured) |
| Cumulative after ~20 runs | 11.8 MB received / 178 KB sent before the fresh-profile run |

Hosts contacted on first run (from the HTTP log; paths summarised):

- `firefox.settings.services.mozilla.com` — Remote Settings changesets.
- `firefox-settings-attachments.cdn.mozilla.net` — Remote Settings attachments:
  Mozilla **tracking-protection lists** (ads, analytics, social, content,
  cryptomining, fingerprinting, email, consent-manager, anti-fraud) and
  **certificate revocation data** (`security-state-staging/cert-revocations`).
- `content-signature-2.cdn.mozilla.net` — signature chains verifying that data.
- `safebrowsing.googleapis.com` — **Safe Browsing v5** `hashLists:batchGet`
  (lists `se-4b`, `mw-4b`, `uwsa-4b`) **despite `SafeBrowsing.NONE`** and the
  v4 prefs being off.

None of these requests carried browsing URLs, but each discloses the device's
IP address and Gecko version to Mozilla/Google. Some are security-positive
(certificate revocation) or useful to Shield (tracking-protection lists).
Whether to keep, disable or proxy each one is an owner decision; turning off
revocation data weakens TLS checks.

**Size / memory (debug build, arm64 only, single sample):** spike APK
**198.5 MB** (native libraries stored uncompressed). After a cold load:
**~739 MB PSS across 7 processes** — main 229, GPU 168, crash helper 37,
four content/extension processes 71–81 each.

## 6. Engine comparison (Pixel 9a, Android 17, 2026-10-12)

| | Android System WebView 156 | GeckoView 158 |
| --- | --- | --- |
| Cold-load blocking (script/img/fetch/XHR/iframe) | ✅ 0 leaks | ✅ 0 leaks |
| Subresource redirect hop | ❌ leaks (API never offers the hop) | ✅ blocked |
| WebSocket | ❌ leaks (never offered) | ✅ blocked |
| Service worker | ✅ with process-wide SW client | ✅ no extra hook |
| Popups | ✅ client set before first navigation | ✅ runtime-wide extension |
| Private sessions | Multi-profile supported; isolation NOT RUN | ✅ blocking proven in private mode; isolation semantics NOT RUN |
| Startup race | Synchronous client; no race by construction | 0/6 leaks; product should still gate on "ready" |
| Filter-engine path | Native (e.g. a Rust/C++ engine via JNI) in `shouldInterceptRequest` | Extension JS/WASM engine in `webRequest` (license review: uBO is GPL-3; adblock-rust is MPL-2.0) |
| Cosmetic filtering | Document-start script (supported) | Extension content scripts |
| Self-initiated traffic (as configured) | **0 bytes** | **27.6 MB first run** to Mozilla + Google; more pref work needed |
| APK (debug, arm64) | 1.4 MB (engine from the OS) | 198.5 MB |
| Memory after cold load | ~206 MB PSS | ~739 MB PSS |
| Engine security updates | Google via Play, automatic | **This app must ship each Gecko release** (4-week cadence) |
| compileSdk | 37 | 37.2 |

## 7. Engine decision — GeckoView (owner, 2026-10-12)

**Chosen: GeckoView.** Reason: complete network-level blocking (redirect hops
and WebSockets, which WebView cannot offer to an app), proven in private mode
and across the startup race. Accepted costs: large APK, ~3.6× memory, compileSdk
37.2, and owning engine security updates (CLAUDE.md "Gecko bump routine",
`tools\gecko\Get-GeckoRelease.ps1`).

### 7.1 Engine self-traffic policy (owner)

| Traffic | Decision | Product requirement |
| --- | --- | --- |
| Certificate revocation — Remote Settings `security-state/cert-revocations`, `onecrl`, `intermediates` | **Keep** | Attributed in the Shield panel as engine security data, separate from Horizon Shield lists |
| Gecko tracker lists — `tracking-protection-lists`, `main/anti-tracking-url-decoration` | **Keep** | Attributed separately from Horizon Shield's own filter lists |
| Remote Settings sync — `monitor/changes`, content signatures | Keep (needed by the above) | — |
| Google Safe Browsing (v5 provider, malware/phishing/harmful-addon list updates, remote download checks) | **Off by default** | Visible opt-in with disclosure later |
| `blocklists/gfx` (GPU driver blocklist) | **Keep** (owner, item 1) | Stability |
| `main/url-parser-default-unknown-schemes-interventions`, `main/moz-essential-domain-fallbacks` (webcompat) | **Keep** (owner, item 1) | — |
| `main/addons-manager-settings` | **Off** — `extensions.remoteSettings.disabled = true` | Device-verified gone in `gkfirst3` |
| `main/password-recipes` | **Wanted off — not possible by pref; approved with note** | `signon.recipes.remoteRecipes.enabled = false` stops Gecko *using* recipes, but the sync continues: Remote Settings syncs any `main` collection that ships a built-in dump (`remote-settings.sys.mjs` `_client`, lines 199–210). Same Mozilla hosts as above (GAP-GK-5) |
| `blocklists/addons-bloomfilters` (add-on blocklist) | **Wanted off — not possible without losing the GPU blocklist; approved with note** | The only switch, `extensions.blocklist.enabled`, also disables `GfxBlocklistRS` (`Blocklist.sys.mjs` line 494). Same Mozilla hosts (GAP-GK-4) |

**Approved self-initiated hosts (complete list):**
`firefox.settings.services.mozilla.com`, `firefox-settings-attachments.cdn.mozilla.net`,
`content-signature-2.cdn.mozilla.net` (engine), and `easylist.to` (Horizon
Shield list updates, owner-approved 2026-10-14; see [`FILTER-UPDATES.md`](FILTER-UPDATES.md)).
Anything else is a regression.

Pref source of truth: `app/src/main/assets/gecko/engine-prefs.json` (each pref
names the Gecko file that defines it). `tools\gecko\check_gecko_prefs.py`
verified all 21 entries against `FIREFOX_158_0_BUILD2` on 2026-10-12.
`toolkit.telemetry.enabled` and `network.predictor.enabled` (used in the spike)
were dropped: not defined in current Gecko, so they had no effect.

**Verification `gkfirst3`** (fresh spike profile, fixture cold load, 120 s):
20.8 MB in / 236 KB out; external hosts = the approved three only; collections
synced: `monitor/changes`, `security-state/{cert-revocations,intermediates,onecrl}`,
`main/anti-tracking-url-decoration`, `blocklists/gfx`, `blocklists/addons-bloomfilters`,
`main/password-recipes`, both webcompat lists — **no `addons-manager-settings`**.
Shield built-in extension with add-on data sets off: READY before first load,
8 blocks, **0 leaks**, all allowed requests arrived.

Prefs that implement "Safe Browsing off" (verified in Gecko `all.js` /
`geckoview-prefs.js`, firefox main, 2026-10-12):

```text
ContentBlocking.SafeBrowsing.NONE                          (GeckoView API)
browser.safebrowsing.provider.google5.enabled        false (all.js default: true)
browser.safebrowsing.features.malware.update         false (geckoview-prefs.js: true)
browser.safebrowsing.features.phishing.update        false (geckoview-prefs.js: true)
browser.safebrowsing.features.harmfuladdon.update    false (geckoview-prefs.js: true)
browser.safebrowsing.downloads.remote.enabled        false (all.js default: true)
```

**Verification (`gkfirst2`, fresh spike profile, 120 s):** 20.8 MB received /
201 KB sent; hosts: `firefox-settings-attachments.cdn.mozilla.net`,
`content-signature-2.cdn.mozilla.net`, `firefox.settings.services.mozilla.com`
only — **0 Google hosts** (was `safebrowsing.googleapis.com` in `gkfirst1`).
Bulk is certificate-revocation data (82 attachment requests) and tracker lists
(24). Steady-state polling interval not yet measured.

