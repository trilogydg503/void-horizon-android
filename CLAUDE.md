# CLAUDE.md — VOID HORIZON for Android

**VOID HORIZON** is Jass3n1337's clear-web browser with built-in ad and tracker
blocking (**Horizon Shield**). This repository is the **Android edition**.
Tagline: **Own your horizon.**

**`AGENTS.md` (repository root) is the shared Codex ↔ Claude Code contract and
wins on conflicts with this file** (adopted 2026-10-12). The text below is kept
as Claude-specific context and historical notes; where it differs from
AGENTS.md — e.g. `adb reverse --remove tcp:<port>` instead of `--remove-all`,
PID-scoped logs instead of `logcat -c`, the extra **FAIL** result label —
follow AGENTS.md. The **desktop** VOID HORIZON `AGENTS.md` is the reference for Horizon
Shield philosophy, truthfulness rules, and security posture. Apply its
platform-neutral rules here; do not copy its Electron specifics.

Separate projects, separate everything: do not reuse code, package names,
profiles, proxy settings, or signing keys from the I2P-only **Void Browser
(Android)**, MyVibesRadio, or the desktop edition without review. `.i2p` and
`.onion` addresses get an explicit "needs a separate network/browser" message
and are never sent to a clear-web search engine.

## Project state

Live state lives in **`HANDOFF.md`** (repository root). When this file was
written (2026-10-10) the project had **not started**. Phase 0 began on
2026-10-12 — read HANDOFF for where it stands.

Confirmed by the owner on 2026-10-12: application ID **`com.voidhorizon.browser`**
(debug builds: `com.voidhorizon.browser.debug`), **minSdk 26**.

---

## Owner rules — mandatory

1. **NO HEREDOC.** No Bash heredocs (`<<EOF`), Bash here-strings (`<<<`), or
   PowerShell here-strings (`@" "@`, `@' '@`) in commands, scripts, docs, or
   examples. Create files with the Write tool. Commit messages use several
   `-m` flags or `git commit -F .git\VOID_COMMIT_MSG.txt` (written with Write;
   `.git` is never tracked). No sprawling `python -c` / one-liners.
2. **Windows 11 host.** Owner-facing commands are copy-paste PowerShell, no
   admin, no WSL. Quote paths with spaces. Gradle runs as `.\gradlew.bat`.
3. **Repository-local Git identity only.** Never touch `--global`:

   ```powershell
   git config --local user.name "jass3n1337"
   git config --local user.email "53981802+trilogydg503@users.noreply.github.com"
   git config --local --get user.name
   git config --local --get user.email
   ```

4. Track every product defect in **`Bug Tracker.md`** (format below).
5. Update **`README.md`** whenever behavior, setup, commands, controls,
   architecture, limitations, or verification changes.
6. **Local commits along the way**, after coherent, verified milestones.
7. Maintain **`HANDOFF.md`** at session end and after each milestone.
8. No paid API keys, hosted backend, account, telemetry, or cloud sync is
   required for browsing and blocking.
9. Protect the owner's files, edits, phone, and app data. No destructive Git
   operations, force pushes, data wipes, or unsolicited publishing.
10. **Audio is King.** Nothing may interrupt user-started audio/video or leave
    ghost playback — including tab switches, Shield/list updates, theme
    changes, screen-off, Doze, and backgrounding.
11. **The phone is the truth.** Every milestone is tested on the owner's real
    phone. Emulator or unit-test results alone never close a milestone.

## Patching — the PY script method (owner preference)

Bug fixes and changes to existing source files go through a Python patch
script, not ad-hoc in-place edits:

1. Write `tools\patches\<BUG-id or slug>.py` with the Write tool.
2. The script targets explicit relative paths, replaces exact anchor strings,
   **asserts each anchor's match count** (non-zero exit and no writes on any
   mismatch), is **idempotent**, keeps UTF-8 and the file's newline style, and
   writes via temp file + `os.replace()`. It prints a short summary.
3. Run `python "tools\patches\<name>.py"`, review `git diff`, then verify.
4. Commit the script together with the fix.

Write is fine for new files; Edit is acceptable for small doc updates
(README, Bug Tracker, HANDOFF).

---

## Every session, before editing

1. Read this file, then `README.md`, `Bug Tracker.md`, `HANDOFF.md`,
   `docs/ARCHITECTURE.md` (whichever exist).
2. Git: `git status`, `git branch --show-current`, `git log --oneline -15`,
   and verify the local identity.
3. Toolchain: `java -version`, `.\gradlew.bat --version`, `adb version`.
   If `adb` isn't on PATH, use
   `& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"`.
4. **Run the Device Check (below). Every session. No exceptions.**
5. Establish the baseline (lint / unit tests / build) before changing anything.

Inspection-only request → no edits, no commits, no installs. Implementation
authorized → inspect, then proceed without a redundant permission question.

## 📱 Device Check — always

Run at session start, **and again immediately before every install or device
test** (cables get bumped; phones lock).

```powershell
adb devices -l
```

| `adb devices` shows | Meaning | Action |
| --- | --- | --- |
| one line ending in `device` | Ready | Continue; record model + Android version |
| `unauthorized` | RSA prompt not accepted | 🛑 Human gate: unlock phone, tap **Allow** on the USB debugging prompt |
| `offline` | Stale connection | Run `adb kill-server` then `adb start-server`, re-check once; still offline → 🛑 Human gate: replug the cable |
| nothing listed | Not plugged in / debugging off | 🛑 Human gate: plug in the phone, unlock it, confirm USB debugging is on |
| more than one device | Normal: both Pixels may be plugged in | Choose by model: `$env:ANDROID_SERIAL = python tools\device\phone.py --test` (or `--phone "Pixel 10"`); see AGENTS.md §6. Debug and canary work stays on the test phone |

When ready, capture and report:

```powershell
adb shell getprop ro.product.model
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.sdk
adb shell dumpsys battery
```

From `dumpsys battery`, confirm **USB powered: true** (it really is plugged in)
and note the battery level. Below 20% and not charging → mention it before a
long instrumented run.

Record **model and Android version** in HANDOFF. Do not commit device serial
numbers; keep them in the local `ANDROID_SERIAL` environment variable.

If the phone isn't available, keep doing work that doesn't need it (code,
unit tests, docs), but mark every device check **BLOCKED — phone not
connected** and do not close the milestone.

## Testing on the phone

```powershell
.\gradlew.bat lintDebug
.\gradlew.bat testDebugUnitTest
.\gradlew.bat assembleDebug
.\gradlew.bat installDebug
.\gradlew.bat connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true"
```

- **Never run connected tests without `leaveApksInstalledAfterRun=true`** —
  AGP otherwise uninstalls the app after the run and wipes the profile.
- **Install over, never wipe.** `installDebug` / `adb install -r` keep app data.
  `adb uninstall`, `pm clear`, and clearing app data destroy the owner's
  profile → 🛑 human gate first.
- **Launch:** `adb shell monkey -p <applicationId> -c android.intent.category.LAUNCHER 1`
- **Logs (bounded):** clear with `adb logcat -c`, reproduce, then

  ```powershell
  New-Item -ItemType Directory -Force "logs" | Out-Null
  $appPid = adb shell pidof <applicationId>
  adb logcat -d --pid=$appPid -t 2000 | Set-Content -Encoding utf8 "logs\device-run.txt"
  ```

  (`Set-Content -Encoding utf8` avoids Windows PowerShell's UTF-16 `>` output.)
  `logs\` is git-ignored. Redact URLs with query strings, tokens, and cookies
  before quoting logs in Bug Tracker or HANDOFF.
- **Screenshots:** PowerShell `>` redirection corrupts binary output, so never
  use `adb exec-out screencap -p > file.png`. Instead:

  ```powershell
  adb shell screencap -p /data/local/tmp/vh_shot.png
  adb pull /data/local/tmp/vh_shot.png "logs\vh_shot.png"
  adb shell rm /data/local/tmp/vh_shot.png
  ```

  Then Read the PNG to inspect it.
- **Local fixtures on the phone:** run the multi-origin fixture servers on the
  PC and map them with `adb reverse tcp:<port> tcp:<port>` so the phone's
  `localhost` reaches them over USB. Cleartext for `localhost` is allowed only
  through a **debug-only** network security config; release builds never get
  it. Remove mappings afterward with `adb reverse --remove-all`.
- Never change phone settings (developer options, default browser, battery
  optimization, DNS), touch other apps, or write outside the app's own
  storage and `/data/local/tmp` without a human gate.

**Result labels:** automated PASS · device PASS (Claude-observed via adb /
screenshot) · **owner-confirmed PASS** (human gate) · NOT RUN · BLOCKED.
Never fabricate or upgrade a result.

## 🛑 Human gates

Stop and hand control to the owner when a step needs **hands, eyes, ears, or a
decision that's his to make**.

**Physical / sensory**
- Plugging in, unlocking, accepting the USB debugging prompt.
- Confirming audio is actually audible, continues with the screen off, and
  stops when it should (Audio is King checks).
- Visual checks Claude can't judge from a screenshot: launcher icon on the
  home screen, themed (monochrome) icon, animations, real-world site rendering.
- System dialogs that must be answered on the phone (runtime permissions,
  "set as default browser", install-from-USB prompts on some vendors).

**Decisions / irreversible**
- Engine choice (WebView vs GeckoView — see Phase 0) and application ID.
- Creating or using a **release signing key**; building a release APK/AAB.
- Uninstalling, clearing app data, or any action that loses the profile.
- Adding a dependency or feature that makes network requests on its own.
- Changing phone settings or interacting with other apps.
- Any request outside the agreed scope.

**Gate format** — post it, then stop and wait:

```text
🛑 HUMAN GATE — <short title>
Why:        <what Claude can't do or decide>
Do this:    1. ...  2. ...
Then reply: "go" (or the answer to the question)
Next:       <what Claude will do after>
```

If the owner isn't around (unattended run), record the gate in HANDOFF under
**Blocked on owner**, mark affected checks BLOCKED, and continue only with work
that doesn't depend on it.

---

## Architecture: prove the engine first

Default UI stack: **Kotlin + Jetpack Compose + Material 3**, single-activity,
proposed **minSdk 26**. Verify current stable versions of AGP, Kotlin, Compose
BOM, and androidx.webkit from upstream before adding them — Claude's version
knowledge is stale. Pin them in the version catalog.

The browser engine is the decision that shapes everything. Phase 0 is a spike
comparing the two maintained options, with real evidence on the phone:

| Question | Android System WebView | GeckoView |
| --- | --- | --- |
| First-request network blocking | `shouldInterceptRequest` — verify coverage of subframes, XHR/fetch, media, service workers (`ServiceWorkerController`), WebSockets | Built-in WebExtension or request-filter APIs — verify |
| Cosmetic filtering | Must be injected; audit carefully | Via engine/extension — verify |
| Private sessions | `CookieManager` is process-global; check androidx.webkit **multi-profile** support at runtime | Native private browsing sessions — verify |
| Updates & size | Updated by Play / OS | Bundled; app grows; we own engine updates |
| Licensing | Platform component | MPL-2.0; check any bundled filter engine/extension license (e.g. GPL) with the owner |

Record actual capabilities, gaps, APK size, and memory use in
`docs/ARCHITECTURE.md`, then 🛑 **human gate: owner picks the engine.** Do not
start a Chromium fork.

**Decided 2026-10-12 by the owner: GeckoView** (spike evidence:
`docs/ARCHITECTURE.md` §5–7). Engine self-traffic policy:

- **Keep** certificate revocation (`security-state/*`) and Gecko's tracker
  lists (tracking-protection lists, URL-decoration stripping). The Shield panel
  attributes them **separately** from Horizon Shield's own filter lists.
- **Safe Browsing off by default**; later a visible opt-in with disclosure
  (Google contact, what is sent). `ContentBlocking.SafeBrowsing.NONE` alone is
  **not enough** — also set `browser.safebrowsing.provider.google5.enabled`,
  `browser.safebrowsing.features.{malware,phishing,harmfuladdon}.update` and
  `browser.safebrowsing.downloads.remote.enabled` to `false` (verified: 0
  Google hosts, run `gkfirst2`).
- Add-on settings sync off (`extensions.remoteSettings.disabled`); GPU
  blocklist and both webcompat lists kept. Add-on blocklist and password
  recipes cannot be turned off by pref → approved with note (GAP-GK-4/5).
- Approved self-initiated hosts: `firefox.settings.services.mozilla.com`,
  `firefox-settings-attachments.cdn.mozilla.net`,
  `content-signature-2.cdn.mozilla.net`; plus `easylist.to` for Horizon
  Shield's EasyList/EasyPrivacy updates (owner decision 2026-10-14: automatic
  while the app is open + Check now, switchable), and `ublockorigin.github.io` for
  uBlock filters (owner decision 2026-12-01, same rules). User-initiated only: `maven.mozilla.org`
  for the New Tab "Check for engine update" tap (owner decision 2026-10-23); never on
  startup/idle, so not in the self-traffic tool's default approved list. Any other host or
  collection needs owner approval before it ships.

## 🦎 Gecko bump routine — every GeckoView release

Also in AGENTS.md §10A (shared with Codex) — keep both copies in sync.
The app ships its own engine, so engine security updates are **our** job.
GeckoView stable follows Firefox's 4-week cadence plus out-of-band security
("dot") releases.

1. **Check** at every session start and before any release build:

   ```powershell
   .\tools\gecko\Get-GeckoRelease.ps1
   ```

   Exit 2 = newer release. Open <https://www.mozilla.org/security/advisories/>;
   if the release fixes critical/high issues, tell the owner at once and do
   the bump before other work.
2. **Read the delta:** GeckoView changelog (API breaks/deprecations) and the
   new POM's dependency list. A new transitive dependency or engine feature
   that makes its own network requests → 🛑 owner gate.
3. **Update** with a patch script `tools\patches\gecko-bump-<version>.py`
   (version catalog `geckoview = "…"`; compileSdk only if AAR metadata
   demands it). Never hand-edit.
4. **Re-verify our prefs still exist** — a renamed pref fails silently:

   ```powershell
   python tools\gecko\check_gecko_prefs.py
   ```

   It checks every entry of `app\src\main\assets\gecko\engine-prefs.json`
   (Safe Browsing, add-on settings `extensions.remoteSettings.disabled`,
   password recipes `signon.recipes.remoteRecipes.enabled`, the intentionally
   unset `extensions.blocklist.enabled`, and the rest) against the release
   tag. Any `MISSING` blocks the bump until the replacement pref is found and
   device-verified. For a dot release, map the POM's SCM revision to its tag and
   pass `--ref <tag>`; without it the check refuses to guess (BUG-103).
5. **Build:** `lintDebug`, `testDebugUnitTest`, `assembleDebug`, and `npm test` in
   `tools\shield` (includes the offline YouTube regression check). Regenerate the offline
   notices (the generator refuses a GeckoView version that differs from the catalog):
   save `releaseRuntimeClasspath` to `logs\release-deps.txt`, then
   `python tools\licenses\make_notices.py logs\release-deps.txt --gecko-tag <FIREFOX_…_BUILDn>`;
   a new licence or module in the output is reviewed like any new dependency.
6. **Device test** (Device Check first; install over, never wipe):
   - Shield fixture suite: every case 0 LEAKs, every `/ok/` request arrives
     (`tools\spike\Invoke-SpikeCase.ps1` until the app has its own suite),
     including private mode and the startup race.
   - Self-traffic: `.\tools\spike\Watch-UidSockets.ps1 -Package <pkg> -Launch`
     must report 0 unapproved endpoints (primary check; per-UID sockets
     matched to the approved hosts), with `Get-UidTraffic.ps1` bytes recorded;
     repeat from a fresh test profile. `MOZ_LOG` is supplementary only.
   - Smoke: launch, page load, back/forward, media play/stop; Audio is King
     checks are owner-confirmed when media code or Gecko media changed.
   - YouTube canary: `.\tools\canary\Invoke-YouTubeCanary.ps1` (muted, throwaway
     canary profile; `docs\YOUTUBE-CANARY.md`). An overall FAIL that survives its
     automatic list-refresh rerun is triaged in Bug Tracker before the bump ships.
   - Record APK size and memory next to the previous release.
7. **Commit** `chore: bump GeckoView to <version>` with the patch script;
   update `docs/ARCHITECTURE.md` toolchain table and HANDOFF. A regression is
   logged in Bug Tracker and rolled back with `git revert` (rollback is a
   phase); never stay on a known-vulnerable engine silently — if the bump is
   blocked, say so in HANDOFF under **Blocked on owner**.

Keep clear boundaries: browser activity/UI (trusted) · tab & session manager ·
Horizon Shield (filter engine, policy, scoped exceptions, explainable events) ·
profile storage (versioned, migrations) · diagnostics (bounded, local,
redacted). Untrusted page content never reaches app internals.

### Security and privacy baseline

- No `addJavascriptInterface` on web content. If page↔app messaging is ever
  needed, use origin-restricted `WebMessageListener` with explicit allowed
  origins (or the GeckoView equivalent) and validate every message.
- WebView: `allowFileAccess`/`allowContentAccess` off, mixed content never
  allowed, **never** call `proceed()` in `onReceivedSslError`. Keep JavaScript
  on (it's a browser) but treat everything the page sends as hostile.
- `intent://` and external schemes: parse strictly, strip component/selector,
  require `CATEGORY_BROWSABLE`, ask before leaving the app. Never auto-launch.
- Export only the components a browser needs (launcher, `VIEW` http/https
  intents). Release builds: `usesCleartextTraffic` off.
- Backups: exclude profiles, cookies, history, and private data via
  `dataExtractionRules` / `fullBackupContent`.
- Private tabs live in an isolated session; nothing persists after the last
  private tab closes. Prove it on the phone, not from a hidden history list.
- Permissions (camera, mic, location, notifications) default deny, per
  origin, revocable. Downloads go through user-visible system paths; never
  auto-open APKs or executables.
- Address-bar suggestions default off; typed text never leaves before submit
  without explicit opt-in. Search provider is configurable.
- Don't advertise anonymity, fingerprint resistance, phishing protection, or
  encrypted DNS without implemented, verified mechanisms. Google Safe
  Browsing sends data to Google — off by default, disclose it and make it a
  visible opt-in setting (owner decision 2026-10-12).

## Horizon Shield on Android

Same rules as desktop: **Balanced** (EasyList/EasyPrivacy-class lists),
**Strict** (supported annoyance lists), **Off for this site** (explicit,
visible, reversible). Mature filter engine, not hostname regexes. Shield
attaches **before the first navigation** of every tab, restored tab, popup,
and private session. A licensed bundled baseline works offline on first run.
Updates are HTTPS, size-bounded, validated off the UI thread, swapped
atomically, with last-known-good rollback. A failed update never silently
turns protection off. No acceptable-ads program, no invented counters or
threat scores, no auto-clicking consent buttons, no promise that every ad on
every service is blocked.

### YouTube ad regression checks

`docs/YOUTUBE-CANARY.md`. **Layer 1** (`tools/shield/youtube-regression.mjs`, in
`npm test`) asks the engine about sourced YouTube cases against the bundled engine and
the cached current lists; a list update that drops coverage fails and names the case.
**Layer 2** (`tools\canary\Invoke-YouTubeCanary.ps1`, on demand) plays the
owner-approved videos muted in the `canary` build type
(`com.voidhorizon.browser.canary`, own data, cleared before/after). Run it before a
release, after filter-list updates (`update-lists.ps1`, `update-ubo.ps1`) and after each
Gecko bump. PASS means "no ad seen in N plays". The probe exists only in `src/canary`;
prove release is clean with `tools\canary\check_release_clean.py`. On FAIL: lists are
refreshed and failures rerun once automatically; a persisting FAIL is a Bug Tracker
filter-gap/upstream entry. Never weaken Shield or add a broad exception to pass it.
Video list changes need the owner. Since 2026-10-31 (`docs/YOUTUBE-VIDEO-ADS.md`, shared
with AGENTS.md §10B): a YouTube ad-blocker refusal is a canary **FAIL "REFUSED"**; the uBO
scriptlets follow **Remove YouTube video ads** (on by default; YouTube hosts only); run
`node tools\shield\ubo-freshness.mjs` with the Gecko check (exit 2 = uAssets master moved or a
newer Ghostery release, plus the YouTube rule diff). Since 2026-10-31 the uBO filter files come
directly from uBlockOrigin/uAssets (owner decision); resources stay Ghostery's at the engine
release.

## Audio is King — Android checks

Background playback through a proper media session/foreground service when
needed; correct audio-focus behavior; playback survives tab switches, screen
off, and app backgrounding; stop actually stops; no ghost playback after tab
close; no auto-play after process death or restart. These are
**owner-confirmed** checks.

## VOID design

Obsidian surfaces, emerald/cyan accents, restrained chrome, readable contrast,
system font scaling, TalkBack labels, edge-to-edge with correct insets,
predictive back, respect reduced motion. No fake scanlines or dramatic
security claims. The visible name is **VOID HORIZON**; the feature is
**Horizon Shield**.

## Launcher icon — same as desktop

Generated from the **identical** artwork as the desktop `void-horizon.ico` by
`tools\make_android_icons.py`:

| Output | Path |
| --- | --- |
| Adaptive icon XML (background + foreground + monochrome) | `app\src\main\res\mipmap-anydpi-v26\ic_launcher.xml`, `ic_launcher_round.xml` |
| Adaptive layers, 108 dp | `mipmap-<density>\ic_launcher_background.png`, `_foreground.png`, `_monochrome.png` |
| Legacy icons, 48 dp | `mipmap-<density>\ic_launcher.png`, `ic_launcher_round.png` |
| Store / sideload listing, 512 px | `app\src\main\ic_launcher-playstore.png` |

Manifest uses `android:icon="@mipmap/ic_launcher"` and
`android:roundIcon="@mipmap/ic_launcher_round"`. Don't hand-edit or replace
the icons; change the generator and regenerate only with owner approval.
Verifying the icon on the home screen and as a themed icon is a human gate.

## Implementation phases

| Phase | Deliverable and exit evidence |
| --- | --- |
| 0 — Foundation | Repo, local identity, docs, icons, `.gitignore`; device check passes; engine spike with first-request blocking proven **on the phone** against `adb reverse` fixtures; owner picks engine |
| 1 — First usable build | Tabs, address bar, back/forward/reload/stop, Shield panel, scoped exceptions, basic downloads, launcher icon verified on home screen |
| 2 — Privacy & persistence | Private tabs, permission controls, bookmarks/history/session restore, safe filter updates + rollback |
| 3 — Daily-driver polish | Media/background audio, fullscreen video, find in page, downloads manager, share/`VIEW` intents, accessibility, measured performance |
| 4 — Release readiness | Signed release (human gate), R8/shrinking verified on device, license notices, documented gaps, update/rollback strategy |

One coherent slice at a time. Each milestone: working behavior on the phone,
honest verification, updated docs, a commit, a handoff. Don't call a
prototype a Brave replacement.

## Verification that matters

- A blocked request on a cold load **never reaches the fixture server** (check
  the server's own log); allowed content loads. Repeat for new/restored tabs,
  popups, redirects, iframes, and private tabs.
- Cosmetics hide matching elements; exceptions stay scoped to their site.
- Failed / oversized / malformed list updates and corrupt caches keep usable
  rules; a fresh offline install blocks with the bundled baseline.
- Pages cannot reach app internals, local files, or other tabs.
- Private storage is gone after the last private tab closes.
- Tab churn leaks nothing (watch memory across repeated open/close).
- Process death and restore: `adb shell am kill <applicationId>` while
  backgrounded, then reopen — state restores, nothing auto-plays.
- Rotation, split screen, and dark/light system theme don't reload pages or
  stop media.

## Bug Tracker.md contract

IDs `BUG-001`, `BUG-002`, … never reused; keep the next free ID at the top with
a compact open-bug summary. Each entry: title, severity, status, date found,
**device model + Android version + build**, repro steps, expected/actual,
evidence (redacted logcat / screenshot path), affected files, root cause, fix,
verification, fixing commit(s). Statuses: **Open**, **Investigating**,
**Fixed — awaiting verification**, **Verified/Closed**, **Blocked**. Close only
with device evidence. Separate engine/upstream limits from app bugs. No private
browsing data or credentials in entries.

## Git habits

- `git status` and `git diff` before every commit. Stage named files only.
- Focused commits: `feat: …`, `fix: BUG-00N …`, `docs: …`, `chore: …`.
- Never commit: `local.properties`, keystores/`*.jks`/`*.keystore`, signing
  passwords, `build\`, `.gradle\`, `logs\`, screenshots of real browsing,
  APK/AAB outputs.
- Push only `main`, to `origin`, after a verified milestone is merged (owner decision 2026-12-21; AGENTS.md §15
  has the full GitHub and personal-info rules). Never force-push, rebase, amend shared history, `reset --hard`,
  or `clean -fd` without explicit authorization.
- **The rollback is a phase.** Regressions are undone with `git revert` (a new
  commit), logged in Bug Tracker, and noted in HANDOFF.
- Record fixing hashes in the tracker in the *next* docs commit; never chase a
  commit's own hash inside itself.

## 🔁 HANDOFF.md contract

`HANDOFF.md` is the live state for the next session (Claude Code or Codex).
Update it at session end and after every milestone, then commit it in a docs
commit. Sections, in this order:

1. **Snapshot** — date, branch, latest implementation commit, working tree
   (clean / dirty with which files). The handoff's own commit is "the ensuing
   docs commit"; don't put its hash inside itself.
2. **Device** — model, Android version/SDK, connection state at session end,
   last successful install. No serial numbers.
3. **What changed** — behavior delivered, key files, decisions and why.
4. **Verification** — exact commands and results, labeled automated PASS /
   device PASS / owner-confirmed PASS / NOT RUN / BLOCKED.
5. **Bugs** — open IDs, next free ID, upstream/engine gaps.
6. **Blocked on owner** — pending human gates, with the exact ask.
7. **Next task** — one concrete task, acceptance criteria, how to reproduce.
8. **Safety notes** — profile/fixture/device cautions. No secrets, no private
   data.

Never imply a dirty tree is clean. Never describe owner-untested behavior as
verified. The next agent re-checks Git and the device at startup anyway.

## Claude approval gate

Nothing ships unless all of these hold:

- [ ] Device Check passed this session (or BLOCKED is stated plainly).
- [ ] Lint, unit tests, and build run; instrumented tests run on the phone.
- [ ] The changed behavior was exercised **on the phone**.
- [ ] Owner-confirmed checks either done or listed under Blocked on owner.
- [ ] `git diff` reviewed: no secrets, keystores, logs, or stray changes.
- [ ] Security posture unchanged or improved; Shield attached before navigation.
- [ ] Release builds: `npm test` (YouTube Layer 1) PASS, a YouTube canary run recorded in
      `docs\YOUTUBE-CANARY.md`, and `check_release_clean.py` CLEAN on the release APK.
- [ ] README, Bug Tracker, HANDOFF updated; focused local commit made.

End each session with a concise report: what works on the phone, validation
results, commits, open gates, remaining limits, and the next step.

## Upstream references — verify before relying on them

- Android WebView: <https://developer.android.com/develop/ui/views/layout/webapps>
- androidx.webkit releases: <https://developer.android.com/jetpack/androidx/releases/webkit>
- GeckoView: <https://mozilla.github.io/geckoview/>
- Adaptive icons: <https://developer.android.com/develop/ui/views/launch/icon_design_adaptive>
- adb: <https://developer.android.com/tools/adb>
- EasyList and licensing: <https://easylist.to/>
