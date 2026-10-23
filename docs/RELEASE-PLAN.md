# Release preflight and rollback plan

2026-10-18. Engineering preparation only. No release key was created or used;
no release APK/AAB was generated, installed or published. AGENTS.md §8 reserves
those actions to the owner. Debug tests do not establish release acceptance.

Audit evidence: lint (0 errors, 7 baseline warnings, 2 hints), 64 JVM tests,
debug/test APKs, 17 Shield engine checks + 30 Node tests, merged release metadata
audit and seven negative policy tests PASS. Pixel 9a / Android 17 SDK 37:
130/130 unfiltered phone tests, all 15 server audits, separate HTTP restart 1/1
and expiry audit PASS. Four owner JSON profile hashes unchanged. BUG-054/055
closed. Release/R8 runtime, OEM backup/transfer and new owner sensory checks NOT RUN.

## Current candidate and metadata audit

Application `com.voidhorizon.browser`, debug suffix `.debug`, minSdk 26,
targetSdk 37, compileSdk 37.2, arm64-v8a only. Current versionCode is 1 and
versionName 0.1.0; assign a monotonically increasing code to each distributed
candidate. Toolchain: AGP 9.4.1, Gradle 9.6.1, Kotlin 2.4.21, Compose BOM
2026.09.00, JBR 25.0.3; GeckoView 158.0.20261007201254. The Gecko release checker
reports current on 2026-10-18, and all 24 engine prefs exist at
`FIREFOX_158_0_BUILD2`. Recheck before every release.

Safe preparation commands, from the project root in PowerShell:

```powershell
.\tools\gecko\Get-GeckoRelease.ps1
.\gradlew.bat lintDebug testDebugUnitTest assembleDebug
.\gradlew.bat :app:processReleaseManifest :app:mergeReleaseResources :app:mergeReleaseAssets
python tools\release\audit_release.py
python -m unittest discover -s tools\release -p "test_*.py"
.\gradlew.bat :app:dependencies --configuration releaseRuntimeClasspath --console=plain | Set-Content -Encoding utf8 logs\release-deps.txt
python tools\licenses\list_runtime_licenses.py logs\release-deps.txt
python tools\licenses\make_notices.py logs\release-deps.txt --gecko-tag FIREFOX_158_0_BUILD2 --check
```

Check `$LASTEXITCODE` after each command; stop dependent work on failure. The
dependency pipeline must also be checked before trusting its report. These tasks
merge metadata/resources/assets and build debug; they do not run release R8 or
package a release APK. The auditor fails on a changed permission/export/initializer
set, debug/cleartext/backup overrides, changed backup resource selection or leaked
fixture inputs. It checks the merged release Shield binary against its declared
hash and the approved live update sources. It is not an APK or network audit.

Release manifest findings:

- Backup disabled; both backup formats referenced; cleartext flag false;
  debuggable/testOnly absent (false); no network-security trust override.
- Ten reviewed Android permissions plus the package's signature-protected
  dynamic-receiver permission. No broad storage permission, VPN or boot receiver.
- `MainActivity` exported for launcher, HTTP(S) VIEW and text/plain SEND.
  **Also exported:** AndroidX `ProfileInstallReceiver`, restricted by the
  platform's privileged `android.permission.DUMP`. This corrects the older
  architecture statement that only the Activity was exported. It is not an
  unguarded browser command interface.
- Media and Gecko services, Gecko's clipboard provider, GoogleApiActivity and AndroidX Startup provider are
  not exported. Startup initializers: EmojiCompat, ProcessLifecycle, ProfileInstaller.
  EmojiCompat's possible Play-services-UID font traffic remains unverified;
  observing another app's UID requires the existing owner gate.
- Merged release assets contain the live Shield rules, offline notices and engine
  prefs; no debug extra rules or fixture update channel. Native HTTP fixture host
  overrides also require both instrumentation injection and Android's debug flag.

Gecko owns its network stack. The Android cleartext manifest flag is not evidence
that Gecko can never send HTTP. Global Gecko HTTPS-only and the disabled timeout
probe, deliberate normal-session HTTP consent, private HTTP upgrade/WS denial,
and Shield controls must all be tested in the release engine. No CA installation,
trust bypass or blanket cleartext exception is allowed.

## Backup coverage and privacy

The merger selects the unqualified project `backup_rules.xml` and
`data_extraction_rules.xml`. Android ≤11 backup and Android ≥12 cloud/transfer
rules exclude `root`, `file`, `database`, `sharedpref`, `external`, each at `.`.

| State | Storage / coverage |
| --- | --- |
| Normal saved tabs, bookmarks, history, download ledger and damaged copies | `files/profile/`, file/root exclusions |
| Gecko profile, cookies, storage and extension state | App credential-protected files/root, including Gecko's default profile; excluded |
| Generated engine config | `files/gecko/`, excluded |
| Search, Shield site exceptions and update settings | shared preferences, excluded |
| Recovery copies and temporary screenshots | cache, excluded by Android independently; never distributed |
| API 26–28 app-specific downloaded files | app external directory, external exclusion |
| User-saved MediaStore Downloads | Shared user files outside app backup domains; persist independently of private tabs and may be copied by the owner/other tools |

No app source calls `createDeviceProtectedStorageContext`, and the app is not
direct-boot aware. The present rules do not explicitly exclude `device_*` domains;
adding device-protected storage requires reviewing/adding those exclusions first.
`allowBackup=false` alone is insufficient evidence for every manufacturer's D2D
implementation, hence the explicit transfer rules. Actual OEM backup/restore and
D2D execution are **NOT RUN**; no backup/restore test touches the owner's profile.
Private tabs/history are not serialized by the app. Release testing must check
private URLs do not appear in logs, notifications, saved state or restored media.

## R8 and resources

Release already enables `isMinifyEnabled` and `isShrinkResources`, using
`proguard-android-optimize.txt` plus the intentionally minimal app rules file.
The exact pinned Gecko AAR's `proguard.txt` was inspected: it keeps GeckoView's
public API, JNI objects/annotations (`JNITarget`, `WrapForJNI`, WebRTC), reflection
targets, Parcelable creators and native methods. It includes SnakeYAML JavaBeans
warning suppressions. These are consumer rules, merged by AGP into the app's R8
configuration; inspecting their presence does not prove the final shrink succeeded.

App JSON is manually parsed; the source audit found no app reflection-based class
loading or field-name serialization requiring additional blanket keep rules.
Manifest classes are AGP entry points. Do not preemptively keep the whole app or
suppress all warnings. After approval, inspect R8's actual merged configuration,
mapping, removed-code and missing-rule reports under `app/build/outputs/mapping/release/`.
Exercise Gecko callbacks, extension messaging, YAML prefs, offline licence loading,
media service and lifecycle on the phone. Save the mapping with each exact APK.

## Owner decisions before the first release package

**2026-10-23 scope update:** owner requested release work and an installable APK
for personal use across own devices. This authorizes the local signing/build/test
workflow in `PERSONAL-APK.md`. Existing Play-services support is retained. Public
distribution is outside this scope; the older unanswered distribution questions
below are historical preparation notes, not a blocker for this personal candidate.

AGENTS.md §8 requires approval to create/use a release signing key and generate
release APK/AABs. Proposed first candidate: local, signed arm64 release APK,
installed next to debug as `com.voidhorizon.browser`; a separate initially empty
profile, with no debug-profile migration or wipe. Publishing remains separate.

Before proceeding, settle the existing `THIRD-PARTY.md` decisions: retain Gecko's
four proprietary Play services client libraries for passkeys, or separately
implement/test their exclusion; decide distribution terms and exact source offer
for GPL uBO inputs. Recommendation: prepare an archive of the exact committed
source inputs/build scripts alongside the candidate, and resolve terms before
distribution. This is a pending distribution decision, not a legal conclusion.

Local preparation is now implemented by [`SOURCE-BUNDLE.md`](SOURCE-BUNDLE.md):
a deterministic committed-input bundle with an offline Shield rebuild and explicit
missing-source index. It is not a complete source offer; original upstream/Maven
sources and the owner's distribution choices remain pending.

Further preparation: [`RELEASE-PREPARATION.md`](RELEASE-PREPARATION.md) records the
exact npm/Maven/Gecko source-acquisition inventory and the read-only candidate APK
preflight. Run that against the approved APK/hash/certificate and matching R8
outputs before the release phone acceptance below. A preflight pass does not
establish runtime behavior or approve signing/distribution. The release-specific
fixture/performance harness now exists ([RELEASE-ACCEPTANCE.md](RELEASE-ACCEPTANCE.md),
dry mode device-verified 2026-10-19); existing debug tools still cannot certify release.

After explicit approval, select an owner-controlled key location outside the
repo, offline encrypted recovery copies, alias, validity and secure password
entry. Never commit a key/password, put a password in command history, or reuse
another project's identity. Add reviewed local signing configuration through a
Python patch script; obtain credentials from an ignored local file or secure
environment input. Do not silently sign release with the debug key. Verify the
certificate fingerprint with the SDK `apksigner`, and record only its public
fingerprint. The expected APK path is `app/build/outputs/apk/release/`; confirm
the actual filename from `output-metadata.json` after the approved build.

## Release phone acceptance (pending approval/build)

1. Refresh device selection with `adb devices -l`, select exactly one authorized
   USB target, record model/Android/SDK/power, and check active media before installing.
   Use targeted `adb -s $env:ANDROID_SERIAL install -r <candidate-apk>` only.
   Signature mismatch/downgrade blocks; never uninstall, clear or add `-d`.
2. Verify final APK application ID, version, signing certificate, ABIs, merged
   manifest/resources, release assets, licence inventory and absence of debug hooks.
3. On the isolated release profile: first launch/offline Shield, all allowed fixture
   controls arrive and zero blocked arrivals; navigation, redirect/worker/WebSocket,
   popup/restored/private attachment, cosmetics/exceptions and corrupt/update recovery.
   Ordinary release has no fixture rules/hosts: prepare a separate reviewed release
   harness against actual release rules and controlled hosts. The debug harness's
   hardcoded package and debug fixture channels cannot certify release behavior.
4. Run permission default-deny/revocation, BUG-054 startup failure/retry, hostile
   VIEW/SEND, downloads/cancellation, private storage/restore, rotation/resize,
   engine/process death, and offline licence UI in the shrunk candidate. No real
   owner account or capability grant is needed for synthetic regressions.
5. Observe self-traffic from a clean release profile with the UID socket tool;
   record bytes and allow only the approved Mozilla hosts and easylist.to. Private
   browsing must not create detailed URL logs. No other-app UID inspection without
   owner approval. Distinguish DNS findings in GAP-GK-6 from a VPN/DNS protection claim.
6. Measure APK bytes, cold/hot readiness, full process PSS, idle CPU and tab churn
   against `PERFORMANCE.md` on the same device; keep debug/release samples separate.
   The current performance harness assumes debug/run-as: adapt safely before use;
   do not enable release debugging to obtain numbers. Battery acceptance is still open.
7. Owner confirms audible play/background/screen-off/Stop, private media closure,
   lock-screen controls, fullscreen, real sites and accessibility. Agent-observed
   player state cannot replace audible evidence. Retest no ghost playback after restart.

Until these pass, Phase 4 remains open. Running the debug connected suite must
always include `-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true`.

## Update and rollback

Keep the candidate's Git commit, dependency/catalog/list provenance, APK SHA-256,
public signing fingerprint, versionCode, R8 mapping and acceptance record together
in local ignored evidence plus owner-approved artifact storage. Keys stay separate.
Check Gecko security advisories at each session and before release; critical/high
engine fixes take priority and cannot be silently deferred.

A product regression gets a new bug ID and a reviewed `git revert` commit, relevant
debug/release checks and updated HANDOFF. For installed users, build the corrected
code with the **same signing key and a higher versionCode**, then install over.
An older APK may be rejected and an older engine/schema may not safely read a newer
profile. Avoid engine/profile downgrades; keep security fixes and repair forward.
Never use uninstall or profile deletion as rollback. Any necessary data-losing
recovery is an explicit owner gate with a concrete reviewed plan.

Filter-list rollback is separate: preserve last-known-good/current/previous cache
semantics, reject corrupt updates, and retain the bundled offline baseline. It does
not change the application signing identity or roll back a vulnerable engine.

## Primary references checked 2026-10-18

- [AGP 9.4 compatibility](https://developer.android.com/build/releases/agp-9-4-0-release-notes)
- [Compose compiler plugin](https://developer.android.com/develop/ui/compose/compiler)
- [Android backup formats and manufacturer caveat](https://developer.android.com/identity/data/autobackup)
- [Enable R8 and resource shrinking](https://developer.android.com/topic/performance/app-optimization/enable-app-optimization)
- [App signing and update identity](https://developer.android.com/studio/publish/app-signing)
- [Mozilla advisories](https://www.mozilla.org/en-US/security/advisories/)
