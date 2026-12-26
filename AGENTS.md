# AGENTS.md — VOID HORIZON for Android

## 1. Shared contract and project identity

**VOID HORIZON** is Jass3n1337's clear-web browser. This is the **Android
edition**. Its built-in ad/tracker protection is **Horizon Shield**.
Tagline: **Own your horizon.** Brave is the owner's current clear-web browser
and the practical comparison baseline.

This file governs **Codex and Claude Code equally**. `HANDOFF.md` holds current
session state. `CLAUDE.md` supplies additional Claude-specific context; as its
existing text explicitly requests, this Android AGENTS.md wins on conflicts.
Preserve useful historical notes instead of silently deleting them. Once this
contract is adopted in the repository, update CLAUDE.md to reference it and keep
only genuinely Claude-specific instructions. Update HANDOFF's governing-docs
reference in the same documentation milestone.

Use the desktop contract's platform-neutral Shield, truthfulness, and security
principles. **Do not transplant Electron architecture into Android.**

Keep this project separate from I2P-only Void Browser (Android), MyVibesRadio,
and desktop VOID HORIZON. Do not share their application IDs, profiles, cookies,
signing keys, proxy defaults, or network policies. Reuse reviewed artwork and
explicitly approved code only. `.i2p`/`.onion` input gets a clear separate-network
message and must never be forwarded to a clear-web search provider.

## 2. Verified starting point — not implementation evidence

The supplied HANDOFF.md dated **2026-10-10** reports:

- No Git repository, Gradle project, source baseline, device run, or install yet.
- CLAUDE.md and HANDOFF.md are prepared for Phase 0.
- Android launcher assets are prepared from the desktop artwork, with
  `tools/make_android_icons.py` and two provenance patch scripts.
- Icon generator checks passed in the previous Linux session; launcher/themed
  icons have **not** been verified on the owner's phone.
- No logged open bugs; next free ID is **BUG-001**. Bug Tracker.md is not created.
- **WebView versus GeckoView is undecided** and requires a measured spike followed
  by the owner's engine choice.
- Proposed application ID: **`com.voidhorizon.browser`**; proposed minimum:
  **minSdk 26**. Both await owner confirmation. Do not present them as settled.

Reinspect the actual repository at startup. This snapshot may become stale;
HANDOFF, Git, and reproducible runtime evidence establish current state. Do not
claim uploaded documentation proves the icon assets or generator are present.
Locate them in the intended project before copying or generating anything.

## 3. Owner rules — mandatory

1. **NO HEREDOC.** No Bash heredocs, Bash here-strings, or PowerShell here-strings
   in commands, scripts, docs, or examples. Use a Write/patch tool or readable
   checked-in scripts. Avoid sprawling one-line Python programs.
2. **Windows 11 host.** Owner-facing commands are copy-paste PowerShell, without
   WSL or administrator requirements. Quote paths containing spaces. Use the
   checked-in wrapper: `.\gradlew.bat`.
3. **Repository-local Git identity only**; never change global configuration:

   ```powershell
   git config --local user.name "jass3n1337"
   git config --local user.email "53981802+trilogydg503@users.noreply.github.com"
   git config --local --get user.name
   git config --local --get user.email
   ```

4. Record every discovered product defect in **`Bug Tracker.md`**.
5. Update **`README.md`** with behavior, setup, commands, controls, architecture,
   limitations, and verification changes.
6. Make **focused local commits along the way**, after coherent verified work.
7. Update **`HANDOFF.md`** after each milestone and at session end.
8. No required paid API keys, accounts, hosted backend, telemetry, or cloud sync
   for core browsing/blocking.
9. Protect existing edits, phone data, profiles, and signing material. No
   destructive Git operations, unsolicited publishing, or silent data wipes.
10. **Audio is King.** No theme, Shield update, UI effect, tab lifecycle, or
    background transition may interrupt user-started playback or create ghosts.
11. **The phone is the truth.** Emulator/unit-test results alone do not establish
    a verified Android milestone. Exercise changed behavior on the owner's phone.
12. **Rollback is a phase.** Revert a regression with a reviewed new commit,
    record the bug/reason, rerun relevant verification, and update HANDOFF.

## 4. Python patch-script workflow

Preserve the workflow established in CLAUDE.md. Changes to existing application
source, build configuration, or generators use a committed Python patch script:

1. Write `tools/patches/<BUG-id-or-descriptive-slug>.py` using a file-writing tool.
2. Target explicit project-relative paths. Before writing **any** file, preflight
   every target, assert exact anchor match counts, and validate the intended
   after-state. A mismatch exits nonzero and leaves all targets unchanged.
3. Support a verified already-applied state as an idempotent no-op. Do not report
   an ambiguous/missing anchor as success. Refuse unexpected or mixed states.
4. Preserve UTF-8, existing newline style, and intentional formatting. Write
   staged content through temporary files and `os.replace()` per target; atomic
   replacement of one file is not a multi-file transaction. Report write failures.
5. Print a short useful summary, run the script, inspect the diff, then verify.
6. Commit the patch script with the implementation and relevant regression test.

New files may be created directly. Small documentation updates may use Edit or
apply_patch. Do not silently bypass this rule because an agent prefers another
editing tool. Never put secrets or device serials in a patch script.

## 5. Every project session — inspect before editing

Read AGENTS.md completely, then CLAUDE.md, README.md, Bug Tracker.md, HANDOFF.md,
`docs/ARCHITECTURE.md`, and applicable nested instructions. Missing files are
created during authorized foundation work, not treated as proof of a working app.

Inspect `git status`, branch, recent commits, current source and generated assets.
Verify local identity. Inspect `java -version`, `adb version`, and
`.\gradlew.bat --version` once the wrapper exists. Check the JDK/Gradle/AGP/Kotlin/
Compose compatibility matrix from primary documentation; pin a coherent stable
toolchain and lock/catalog versions. Do not guess current version numbers.

Run the device check below. Establish available lint/test/build baselines before
source edits. Record absent baselines honestly in a greenfield project.

An inspection-only request means no edits, commits, installs, or tests that
modify the device. Authorized implementation means inspect and proceed without
asking permission again for routine reversible work. Continue independent work
when physical access or a reserved owner decision is pending.

## 6. Device check and target selection

Check at the start of every implementation session **and immediately before
every install or device-test batch**:

```powershell
adb devices -l
```

If adb is absent from PATH, resolve the actual SDK path; the common fallback is
`& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"`. Use one consistent
resolved executable in scripts. Do not assume the SDK exists at that path.

| Observed transport state | Action |
| --- | --- |
| One authorized `device` | Continue; select it explicitly for device commands |
| `unauthorized` | Owner unlocks the phone and accepts its USB debugging prompt |
| `offline` | Recheck once; owner reconnects if still offline; avoid disrupting other ADB users |
| No device | Owner connects/unlocks the phone and enables USB debugging |
| Multiple devices | Normal: both of the owner's phones may be plugged in. Choose by model with `tools\device\phone.py` (below) |

ADB state is the second field in its output; additional model/transport details
may follow it. Do not parse readiness by assuming the line ends in `device`.
Use a session-local `$env:ANDROID_SERIAL` or `adb -s` for every command after
target selection, including reverse mappings, screenshots and log capture.
Keep serials out of committed documents, scripts and test output.

`python tools\device\phone.py` picks the phone by model name (BUG-122). Debug, canary and spike tools
always use the test phone (`TEST_PHONE` in that file) and refuse any other. Tools for the daily app need
a choice when several phones are ready. Gradle's install, uninstall and connected-test tasks refuse to
run until `ANDROID_SERIAL` is set, because Gradle otherwise uses every connected phone:

```powershell
python tools\device\phone.py --list
$env:ANDROID_SERIAL = python tools\device\phone.py --test
$env:ANDROID_SERIAL = python tools\device\phone.py --phone "Pixel 10"
Remove-Item Env:ANDROID_SERIAL
```

When ready, capture model, Android release, SDK, and power state:

```powershell
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.sdk
adb shell dumpsys battery
```

Record model/Android/SDK in HANDOFF. Inspect USB power and battery level; a ready
wireless transport is not proof of USB connection. For the requested USB loop,
confirm the selected device is USB-connected. Do not change power or system
settings to force a test. Mention low, noncharging battery before a long run.

If unavailable, mark device checks **BLOCKED — device unavailable** and continue
code, local tests, docs, and builds. Do not close a device-dependent milestone.

## 7. Build → install → launch → capture → fix → repeat

Provide/run the applicable commands from the Android project root:

```powershell
.\gradlew.bat lintDebug
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
.\gradlew.bat installDebug
.\gradlew.bat connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
```

**Always pass `leaveApksInstalledAfterRun=true` to connected tests.** Without
it, AGP uninstalls the app after the run, which wipes the owner's profile
(found 2026-10-12; owner-approved wording).

Check exit status after each step; stop dependent steps on failure. Ensure Gradle
targets only the selected device, or install the built APK with targeted
`adb install -r`. Never install onto every attached device by accident.
Use the actual confirmed application ID/debug suffix for launch and PID queries.

- **Install over; never wipe.** Preserve data and the existing debug-signing
  identity. A signature mismatch/downgrade is a blocker to investigate, not
  permission to uninstall. Never clear cookies/profile storage to hide a bug.
- Launch the app through its verified launcher activity or a package-scoped
  launcher command. Observe activity startup, crashes and screenshot evidence.
- Exercise the changed behavior. Capture bounded app logs and screenshots.
  For a failure: allocate a bug ID → write/run the Python patch → verify →
  reinstall → repeat the relevant device scenario → commit.
- Avoid endless reinstall loops. Persistent failures go into Bug Tracker with
  evidence, attempted fixes, and the next concrete investigation.
- Do not clear global logcat by default. Prefer PID-scoped bounded captures;
  verify a PID exists and refresh it after process restart. For startup crashes,
  use bounded package/crash evidence and redact unrelated/private information.
- `logs/` is ignored. Use PowerShell `Set-Content -Encoding utf8` for text.
  Never redirect binary screenshot output through Windows PowerShell `>`.

Screenshot pattern, on the selected device:

```powershell
New-Item -ItemType Directory -Force "logs" | Out-Null
adb shell screencap -p /data/local/tmp/vh_shot.png
adb pull /data/local/tmp/vh_shot.png "logs\vh_shot.png"
adb shell rm /data/local/tmp/vh_shot.png
```

Inspect the pulled image. Use only project-owned temporary paths. Screenshots of
real browsing remain local and untracked. Sanitize URLs, tokens, cookies, query
strings, personal content and serials before quoting evidence in shared docs.

For fixture testing, bind multi-origin PC servers to loopback and map the chosen
ports through targeted `adb reverse tcp:<port> tcp:<port>`. Reserve and record
the ports used. Remove **only mappings this project created**, using
`adb reverse --remove tcp:<port>`; never use global remove-all cleanup that could
disrupt another project. Debug-only network configuration may allow localhost
HTTP fixtures. Test the merged release manifest/config separately; no fixture
cleartext exception or debug trust override may leak into release.

## 8. Human gates — honor the supplied project agreement

The supplied CLAUDE.md reserves these decisions/actions to the owner. Existing
authorization persists; do not repeatedly ask once a specific action is approved.

- Physical access: cable connection, unlock, USB debugging authorization.
- Application ID/minSdk confirmation and **engine choice after the spike**.
- Audible playback, screen-off continuity, stop behavior, launcher/themed-icon
  appearance and other sensory checks that automation cannot establish.
- System prompts requiring owner participation: permissions/default-browser
  selection/vendor USB installation prompts.
- Release signing-key creation/use and release APK/AAB generation.
- Uninstall, clearing app data, deleting a profile or other data-losing changes.
- New dependencies/features that initiate their own network traffic, beyond
  previously approved sources/behavior. Research/inspection can continue.
- Phone settings changes, other-app interactions, or work outside agreed scope.
- Artwork/generator redesign or regeneration, as reserved by CLAUDE.md.

Before a decision gate, complete all authorized preparation and present evidence
plus a recommendation: engine findings for engine selection, traffic/endpoint
details for a new network feature, and the concrete release plan for signing.
Stop only dependent work, record **Blocked on owner** in HANDOFF, and continue
independent tasks. Do not simulate a tap or infer approval from elapsed time.

Keep the gate brief: title, why it is needed, exact action/choice, and next step.
Name the project instruction requiring it. A gate is not permission to abandon
the rest of the authorized task or keep re-asking about settled decisions.

## 9. Phase 0 engine spike — measure, recommend, then owner chooses

UI default: **Kotlin + Jetpack Compose + Material 3**, single activity.
Application ID/minSdk remain proposed until confirmed. Build two bounded engine
prototypes, not two full browsers. Pin current stable compatible versions and
record provider/engine versions on the test phone.

| Area | Android System WebView spike | GeckoView spike |
| --- | --- | --- |
| Network blocking | Request interception plus separately evaluated service-worker support; measure actual paths/gaps | Verify the current supported filtering/WebExtension APIs and engine lifecycle |
| Cosmetics/scriptlets | Audit safe rule injection, timing, frames, SPAs and supported syntax | Verify bundled extension/engine support and isolation |
| Private browsing | Check runtime multi-profile support and isolation; separate WebViews alone are insufficient | Verify native private-session semantics and cleanup |
| Maintenance | Record actual WebView provider/version and update dependency | Bundled engine updates are this app's responsibility |
| Packaging | Measure APK size, ABI/device support, startup and memory | Measure equivalent metrics, engine/extension licenses and redistribution requirements |

For WebView, `shouldInterceptRequest` is not a universal network firewall: the
documented callback does not cover every scheme, and redirected resource hops
are not all delivered to it. Verify workers, frames, XHR/fetch, media and
WebSockets separately. Do not proxy/re-fetch every resource to imitate complete
coverage; that can change cookies, TLS, caching, POST bodies and authentication.

Test two genuine origins, not just two ports and assume every cross-site policy
is exercised. Use controlled hosts and record origin/site distinctions. Test
first-navigation protection and popup/private-session attachment races with
server-observed evidence.

Write `docs/ARCHITECTURE.md`: API/toolchain versions, supported features, failed
cases, engine gaps, licenses, APK/memory measurements, device evidence and a
recommendation for this ad-blocking-focused browser. Ask the owner to choose
after presenting findings. No Chromium fork or full-browser implementation
before this foundation decision. Failed capabilities are findings, not fake PASS.

## 10. Horizon Shield requirements

- **Balanced**: reviewed ad/tracker lists such as EasyList/EasyPrivacy.
  **Strict**: supported optional annoyance lists. **Off for this site**: visible,
  scoped, reversible user override; never an automatic breakage workaround.
- Use a mature licensed filter engine/parser. A few hostname regexes do not
  satisfy the requirement. Distinguish prevented requests from cosmetic hiding.
- Attach Shield before the first navigation of every new/restored tab, popup and
  private session. Ship a licensed baseline that works offline on first run.
- Engine/scriptlet integration never exposes app internals or executes arbitrary
  filter-update content as Kotlin/native code. Document unsupported rule syntax.
- Use proper URL/site matching, with public-suffix handling. Exceptions must not
  match lookalike hosts or accidentally exempt unrelated tabs/private sessions.
- HTTPS updates are size/time bounded, source-reviewed, parsed off the UI thread,
  validated and atomically activated. Keep last-known-good rules and recover from
  corrupt caches. Never silently replace functioning protection with empty rules.
- If no baseline/cache initializes, display the error and require explicit user
  choice before unprotected browsing. Do not hang startup indefinitely.
- Use appropriate Android scheduled-work APIs for eventual updates; no permanent
  foreground service, hot polling, or unbounded wake lock for list maintenance.
- The Shield panel shows actual state, site mode, list/update status and observed
  counts. Define navigation versus session counts and prevent duplicate events.
  Keep inspectors bounded, local, redacted and ephemeral for private sessions.
- No acceptable-ads program, hidden advertising exception, fabricated threat
  score/savings, or claim every ad on every site is blocked. Track service-specific
  anti-blocking/DRM limitations honestly. No auto-clicking cookie acceptance.

## 10A. Engine: GeckoView — self-traffic policy and Gecko bump routine

Owner decision 2026-10-12: **GeckoView** (evidence: `docs/ARCHITECTURE.md`
§5–7). Copied from CLAUDE.md at the owner's request so Codex and Claude Code
follow the same routine; keep both copies in sync.

Engine self-traffic policy:

- **Keep** certificate revocation (`security-state/*`) and Gecko's tracker
  lists (tracking-protection lists, URL-decoration stripping), attributed in
  the Shield panel **separately** from Horizon Shield's own filter lists.
- **Safe Browsing off by default**; later a visible opt-in with disclosure.
  `ContentBlocking.SafeBrowsing.NONE` alone is not enough — the engine prefs
  file also disables the v5 provider and list updates.
- Add-on settings sync off; GPU blocklist and both webcompat lists kept.
  Add-on blocklist and password recipes cannot be turned off by pref →
  approved with note (GAP-GK-4/5).
- Approved self-initiated hosts: `firefox.settings.services.mozilla.com`,
  `firefox-settings-attachments.cdn.mozilla.net`,
  `content-signature-2.cdn.mozilla.net`; and, for Horizon Shield's own list
  updates (owner decision 2026-10-14: automatic while the app is open + Check
  now, switchable), `easylist.to` (EasyList/EasyPrivacy, HTTPS, no cookies) and,
  by owner decision 2026-12-01, `ublockorigin.github.io` (uBlock filters only, same rules).
  User-initiated only (owner decision 2026-10-23): `maven.mozilla.org` for the
  New Tab "Check for engine update" tap (one anonymous GET of GeckoView's
  `maven-metadata.xml`). It is never contacted on startup or idle, so it stays
  out of the self-traffic tool's default approved list.
  Any other host or Remote Settings collection needs owner approval before it
  ships.
- Engine prefs live only in `app/src/main/assets/gecko/engine-prefs.json`;
  every entry names the Gecko file that defines it.

**Gecko bump routine — every GeckoView release.** The app ships its own
engine, so engine security updates are this project's job. GeckoView stable
follows Firefox's 4-week cadence plus out-of-band security releases.

1. **Check** at every session start and before any release build:
   `.\tools\gecko\Get-GeckoRelease.ps1` (exit 2 = newer release). Read
   <https://www.mozilla.org/security/advisories/>; for critical/high fixes,
   tell the owner at once and bump before other work.
2. **Read the delta:** GeckoView changelog (API breaks/deprecations) and the
   new POM's dependency list. A new transitive dependency or engine feature
   that makes its own network requests → owner gate.
3. **Update** with a patch script `tools/patches/gecko-bump-<version>.py`
   (version catalog `geckoview`; compileSdk only if AAR metadata demands it).
4. **Re-verify our prefs still exist:** `python tools\gecko\check_gecko_prefs.py`
   checks every entry of `engine-prefs.json` — including
   `extensions.remoteSettings.disabled`, `signon.recipes.remoteRecipes.enabled`,
   the Safe Browsing prefs and the intentionally unset
   `extensions.blocklist.enabled` — against the release tag. Any `MISSING`
   blocks the bump until the replacement pref is found and device-verified.
   For a dot release, map the POM's SCM revision to its tag and pass
   `--ref <tag>`; without it the check refuses to guess (BUG-103).
5. **Build:** `lintDebug`, `testDebugUnitTest`, `assembleDebug`, and `npm test` in
   `tools/shield` (includes the offline YouTube regression check). Regenerate the offline
   notices (the generator refuses a GeckoView version that differs from the catalog):
   save `releaseRuntimeClasspath` to `logs\release-deps.txt`, then
   `python tools\licenses\make_notices.py logs\release-deps.txt --gecko-tag <FIREFOX_…_BUILDn>`;
   a new licence or module in the output is reviewed like any new dependency.
6. **Device test** (device check first; install over, never wipe):
   Shield fixture suite with 0 LEAKs and every `/ok/` request arriving
   (including private mode and the startup race); self-traffic:
   `tools\spike\Watch-UidSockets.ps1 -Package <pkg> -Launch` must report 0
   unapproved endpoints, also from a fresh test profile (bytes via
   `Get-UidTraffic.ps1`; `MOZ_LOG` supplementary only); smoke test (launch, load, back/forward, media
   play/stop — Audio is King checks owner-confirmed when media changed);
   YouTube canary `tools\canary\Invoke-YouTubeCanary.ps1` (§10B); record APK
   size and memory against the previous release.
7. **Commit** `chore: bump GeckoView to <version>` with the patch script;
   update the ARCHITECTURE toolchain table and HANDOFF. Regressions go to Bug
   Tracker and are rolled back with `git revert`. Never stay on a
   known-vulnerable engine silently — a blocked bump goes in HANDOFF under
   **Blocked on owner**.

## 10B. YouTube ad regression checks (owner request 2026-10-27)

Details: `docs/YOUTUBE-CANARY.md`.

- **Layer 1, every `npm test`:** `tools/shield/youtube-regression.mjs` asks the Shield engine
  about the cases in `tools/shield/youtube-cases.json` (each names its list and exact rule;
  do not invent endpoints) against the bundled engine and the cached current lists. Lost
  coverage fails and names the case; the uBO scriptlets are executed offline against a
  sanitized player-response fixture.
- **Layer 2, on demand:** `tools\canary\Invoke-YouTubeCanary.ps1` before a release, after
  filter-list updates and after each Gecko bump. It uses only the `canary` build type
  (`com.voidhorizon.browser.canary`, own data cleared before/after; owner-approved
  2026-10-27), plays each owner-approved video in `tools/canary/youtube-videos.txt` once,
  muted, for about 60 s, and refuses to run over other media. PASS = played, no ad seen in
  this run; FAIL says how the ad was detected; INCONCLUSIVE is never a PASS.
- The probe and its hook live only in `app/src/canary`; prove a release APK clean with
  `tools\canary\check_release_clean.py`. On FAIL: refresh lists, rerun once (automatic),
  then a Bug Tracker filter-gap/upstream entry. Never weaken Shield or add broad exceptions
  to pass. Video-list changes and an owner-watched confirmation run are owner gates.
- Since 2026-10-31 (`docs/YOUTUBE-VIDEO-ADS.md`): YouTube's ad-blocker refusal is a canary
  **FAIL "REFUSED"**. The uBO scriptlets follow the Shield setting **Remove YouTube video ads**
  (on by default; its scriptlet hosts must stay YouTube's only). Run
  `node tools\shield\ubo-freshness.mjs` with the Gecko check at session start and before
  release builds. Exit 2 = uAssets master moved (the uBO filter files come directly from
  uBlockOrigin/uAssets since 2026-10-31, owner decision) or a newer Ghostery release; it prints
  the YouTube rule diff. A uAssets refresh (`update-ubo.ps1`) is a rule change: phone suite and
  YouTube canary before it ships.

## 11. Android trust boundaries and privacy

Separate trusted UI, tab/engine lifecycle, Shield, profile storage, permissions,
downloads and diagnostics. Page content is untrusted; it cannot control other
tabs or invoke privileged native functionality. Do not create a giant Activity.

- No `addJavascriptInterface` on arbitrary web content. If communication is
  essential, use a verified origin-restricted messaging facility with schema,
  frame, sender and lifecycle validation. Never wildcard privileged origin rules.
- WebView file/content access stays disabled; mixed content is denied; SSL
  errors are never bypassed. Apply equivalent transport/isolation policies to
  the chosen engine. Do not patch security away for one broken site.
- Use explicit scheme and navigation policies across address input, links,
  redirects, popups and incoming intents. Preserve a truthful visible address.
  Treat titles/favicons/page-provided text as hostile, not trusted UI markup.
- HTTP(S) browsing only by default; HTTPS first. Release cleartext remains off
  per the supplied contract. Document that HTTP-only sites are unsupported
  unless the owner approves a deliberate scoped-policy change.
- Parse external intents strictly, reject unsafe component/selector/extras and
  schemes, and require deliberate user action before leaving the app. Validate
  incoming share/VIEW intents as hostile input. Export the minimum components.
- Default-deny supported origin permissions; consent must also satisfy Android
  runtime permission requirements. Tie requests to the current origin/tab, handle
  navigation while a prompt is open, and allow revocation.
- Private browsing requires real cookie/storage/permission isolation. Never
  globally delete normal cookies as a private-tab cleanup mechanism. If the
  selected provider lacks isolation, disable/label the feature rather than fake
  it. Do not persist private history, tabs, detailed logs or crash exports.
- Exclude sensitive browser/private state from cloud backup and device transfer
  using the applicable versioned Android backup rules. Verify actual exclusions.
- Search provider is configurable; suggestions default off. Typed text stays
  local until submission unless the user explicitly enables suggestions.
- Verify/disclose engine Safe Browsing and other third-party security/update
  traffic, with controls where the selected engine supports them. No undisclosed
  telemetry SDK, remote start-page asset, account requirement or browsing upload.
- Do not advertise anonymity, fingerprint resistance, VPN/DNS protection or
  verified phishing protection without an implemented mechanism and evidence.
- Downloads and file chooser use appropriate Android user-visible storage/URI
  APIs and minimal permissions. Validate names/MIME/URLs; preserve authenticated
  download semantics without leaking cookies to another origin. No auto-open APK.
- Local data uses app-private storage, versioned schemas and recoverable migration.
  No plaintext credential store. Keep secrets, profiles and logs out of Git.
- No certificate installation, system VPN/proxy/DNS changes, battery-optimization
  changes or silent default-browser changes to make a test pass.

## 12. Audio is King — prove the complete lifecycle

Engine web playback and native media playback are different architectures.
Prove background behavior for the chosen engine; a foreground notification alone
does not guarantee a WebView keeps playing. Do not extract/replay site streams
through a second player to hide an engine limitation or bypass authentication.

Use engine-supported media behavior and, where justified, a correctly owned
media session/playback service. Follow current target-SDK foreground-service,
notification and audio-focus rules. Never use boot-started ghost playback or an
always-running service to keep the entire browser alive.

Verify user-started audio/video through tab switches, backgrounding, screen off,
Doze where reproducible, interruptions/headphones, fullscreen, rotate/split-screen,
Shield/theme/list updates and return to app. Stop/tab-close must stop the correct
stream, dismiss stale state and release resources. UI/media callbacks must refer
to the correct tab/navigation; stale callbacks cannot restart stopped playback.
No autoplay after process death/restart or restore of a private media tab.

Report device-observed playback state separately from **owner-confirmed audible
playback**. If background audio is not solved, log the limitation and keep the
milestone open; never request blanket battery exemptions as the default fix.

## 13. UI, lifecycle and prepared artwork

Use obsidian surfaces, emerald/cyan accents, restrained chrome, readable contrast
and useful controls. Respect font scaling, TalkBack, reduced motion, touch-target
sizes, edge-to-edge insets, keyboard/IME, predictive back and navigation modes.
No expensive full-screen effects, fake scanlines or autoplay UI sound.

Keep engine sessions alive across Compose recomposition; do not recreate/load a
tab in routine rendering. Distinguish navigation, Activity recreation, renderer
crash and process death. Restore normal tabs/settings without ghost media;
never restore private tabs. Preserve forms and expected back-stack behavior.

The existing artwork/generator is the source of truth for icons. Inspect and
preserve the adaptive foreground/background/monochrome layers, legacy square and
round density variants, and `app/src/main/ic_launcher-playstore.png`.
Manifest references `@mipmap/ic_launcher` and `@mipmap/ic_launcher_round`.
Do not regenerate/redesign without the existing owner gate being satisfied.
Retain `icons_crisp_monochrome.py` and `icons_mono_sparkle.py` provenance.
Verify launcher masks/themed icons on-device; do not convert a Windows `.ico`
directly into Android launcher resources as a shortcut.

## 14. Phases and verification gates

| Phase | Exit evidence |
| --- | --- |
| 0 — Foundation | Repo/local identity/docs/icons, Kotlin scaffold, phone install/launch, both engine-spike findings, owner engine choice |
| 1 — First usable | Tabs, address/navigation controls, Shield, site exceptions, basic downloads, owner-confirmed launcher icon |
| 2 — Privacy/persistence | Real private isolation, permissions, bookmarks/history/normal restore, filter-update recovery |
| 3 — Daily-driver polish | Audible background media, fullscreen, find, downloads manager, share/VIEW handling, accessibility and measured performance |
| 4 — Release readiness | Approved signing/release build, release/R8 behavior tested on phone, licenses, update/rollback plan and documented gaps |

Complete one coherent slice at a time. Use deterministic multi-origin fixtures
and inspect server logs to prove a blocked cold-load request **never reached the
server**, while allowed content did. Cover frames/popups/redirects/new-restored-
private tabs, cosmetics/exceptions, failed updates, corrupt caches and offline
baseline initialization. A Shield counter is not evidence of prevention.

Add meaningful tests for isolation, hostile intents/imports, migrations, lifecycle
and identified regressions. Exercise rotation/split screen, renderer death,
background process death, permission races, download cancellation and tab churn.
Process-death tests target this app only; distinguish `am kill` from force-stop
semantics. Never use profile wiping as a fresh-install shortcut on the owner's
real profile. Measure startup/memory/battery impact on a named device/build.

Result labels: **automated PASS**, **device PASS (agent-observed)**,
**owner-confirmed PASS**, **NOT RUN**, **BLOCKED**, **FAIL**. Record exact commands,
build/toolchain/engine/device versions and test outcomes. A Linux build or screen
recording is not owner-confirmed sound; no result may be upgraded without evidence.

Run relevant lint/unit/instrumented tests and build after code changes. Review
merged release settings and dependency/license status before release readiness.
If device verification is blocked, commit useful verified work and document the
blocker, but do not call the milestone shipped or a Brave replacement.

## 15. Bug Tracker.md, README.md and Git

Create `Bug Tracker.md` in Phase 0 with the confirmed highest existing ID plus a
next-free counter. Starting from the supplied state: **BUG-001**. Never reuse IDs;
retain closed entries. Put a concise open-bug summary/next ID at the top.

Each defect records title, severity, status, discovered date, device/Android/engine
version/build, reproduction, expected/actual, redacted evidence, affected files,
root cause when known, patch script, fix, verification and fixing commits.
Statuses: **Open**, **Investigating**, **Fixed — awaiting verification**,
**Verified/Closed**, **Blocked**. Log before/alongside fixing; close product bugs
only with relevant device evidence. Separate upstream gaps from feature requests.

README explains current implemented features versus plans; Windows setup,
wrapper/ADB commands, confirmed app ID/minSdk, install/launch workflow, controls,
Shield/list sources/update behavior, privacy/network behavior, media limitations,
icon generation/provenance, engine maintenance, troubleshooting and shared-doc
links. Document exact build outputs; never invent a successful device install.

Initialize Git only inside the intended project. Stage specific intended files
after inspecting `git status`/diffs. Include wrapper/catalog/config, curated
assets, Python patch scripts and tests. Ignore `local.properties`, `.gradle/`,
build outputs, APK/AABs, logs/screenshots, serials, signing keys/passwords and
local profiles.

**GitHub (owner decision 2026-12-21):** public repository
<https://github.com/trilogydg503/void-horizon-android>, GPL-3.0-or-later. Push `main` with `git push origin main`
after each verified milestone that is merged into `main`. Only `main` is pushed: the older local `claude/*` and
`archive/*` branches and `refs/codex/*` carry pre-publication history with personal details. Never use
`git push --all`, `--mirror` or `--tags`, never push from an older backup or clone, and never force-push or
rewrite history without the owner's explicit OK. Keep the real email, PC name, Windows account folder, phone
serials, router model and private screenshots out of every tracked file and commit message; the only identity
is `jass3n1337` with GitHub's no-reply address (section 3, rule 3).

**Public APK (owner decision 2026-12-25):** no Google developer verification, in any form; do not propose it again.
The first public release, on the owner's MyVibesRadio I2P site, is version **1.0**, with an install guide and a
SHA-256 for every download. Plan and open items: `docs/PUBLIC-RELEASE.md`. Building, signing and publishing it stay
human gates.

Use focused `feat:`, `fix: BUG-00N ...`, `docs:` and `chore:` commits after
verified milestones. Write multiline commit text to a temporary file in `.git`
or use multiple `-m` arguments; no heredoc. Record fixing hashes in the next docs
commit instead of chasing the current commit's own hash. Report hook/config
blockers honestly and preserve existing user edits.

## 16. Codex ↔ Claude Code handoff

Update HANDOFF after milestones and at session end, then commit it with current
docs. Use these sections, in order:

1. **Snapshot** — date, branch, latest implementation commit, actual clean/dirty
   tree and affected files. Its own hash belongs to the ensuing docs commit.
2. **Device** — model, Android/SDK, selected-target connection state, last
   successful build/install; no serials.
3. **What changed** — delivered behavior, key files, decisions and reasons.
4. **Verification** — exact commands/results with the defined honest labels.
5. **Bugs** — open IDs, next free ID, engine/upstream gaps.
6. **Blocked on owner** — pending gates and the exact concrete ask.
7. **Next task** — one actionable slice, acceptance criteria and reproduction.
8. **Safety notes** — profile/fixture/device cautions, outstanding project-owned
   mappings/temp files, preserved edits; no secrets or browsing details.

Both agents recheck source/Git/device before continuing. End the user-facing
session with delivered behavior, verification/commits, remaining gates and the
next step. Do not stop at a plan when authorized work can be completed.

## 17. Primary references — verify current APIs before implementation

- [Android WebView](https://developer.android.com/develop/ui/views/layout/webapps)
- [WebViewClient interception limits](https://developer.android.com/reference/android/webkit/WebViewClient)
- [AndroidX WebKit releases](https://developer.android.com/jetpack/androidx/releases/webkit)
- [WebView native bridge security](https://developer.android.com/privacy-and-security/risks/insecure-webview-native-bridges)
- [GeckoView](https://mozilla.github.io/geckoview/)
- [GeckoView WebExtensions](https://firefox-source-docs.mozilla.org/mobile/android/geckoview/consumer/web-extensions.html)
- [Foreground-service types](https://developer.android.com/develop/background-work/services/fgs/service-types)
- [Android Debug Bridge](https://developer.android.com/tools/adb)
- [Adaptive icons](https://developer.android.com/develop/ui/views/launch/icon_design_adaptive)
- [EasyList](https://easylist.to/)

These references do not certify an implementation. The shared docs must stay
aligned with the actual chosen engine, code and verified phone behavior.
