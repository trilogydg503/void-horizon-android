# Accessibility and responsive controls

This Phase 3 slice improves browser controls at narrow widths, large text and
short window/keyboard heights. It is not a full TalkBack certification.

## Behavior

2026-10-23, owner request: the collapsed layout below now applies in **every
orientation and window size**, not only short wide windows. Portrait starts with
the address row plus one row: Shield status (tap for details) and **Tools ▾**.
Tools expands Shield details, Search, ☆/Bookmarks, History, Permissions, Find and
Downloads; **Hide tools ▴** or Back collapses them. The expanded/collapsed choice is
kept across rotation. A Shield failure reason may use up to three lines. The
"narrow portrait windows keep their expanded controls" sentence below is superseded.
Patch `tools/patches/portrait-tools-menu.py`; phone test `PortraitToolsTest`.

2026-10-18, BUG-056: when the available window is at least 480dp wide, wider than
it is tall and under 480dp high, secondary tool rows start collapsed. Narrow
windows retain their expanded controls during keyboard/inset transitions. The navigation/address row stays
in place; the next row shows the actual Shield status (tap for details) and
**Tools ▾**. Expanding exposes the existing labeled controls; **Hide tools ▴** or
Back collapses them. Find/fullscreen retain priority for Back. Startup permission
failures/retry, Shield failures/explicit bypass, connection warnings and download
notices remain available. Narrow portrait windows keep their expanded controls. The
engine view/session is not moved into either branch. No system bars or phone
rotation settings are changed. The 65% cap below still bounds expanded controls
and unusually large text; ordinary collapsed landscape aims to leave at least
65% of usable height for the page.

- At less than 360dp available toolbar width, or above 1.3x text, address and
  tabs occupy the first row; Back/Forward/Reload or Stop move to the second.
  `ui/ResponsiveToolbar` measures the same five composed children, preserving
  address text/focus during reflow. Normal wider layouts use one row.
- Search, bookmarks, History, Permissions, Find and Downloads wrap onto further
  lines when necessary. Buttons retain their labels and normal text scaling.
- Browser controls occupy at most 65% of height available after insets/IME.
  Scroll that area vertically to reach controls/notices in short windows;
  the page retains at least 35%. The start page also scrolls its explanation
  and version within its page area. Fullscreen still hides all browser chrome.
- Find has a full-width query field followed by wrapping count/actions. Its
  group is brought into view as the IME changes. The count keeps its polite
  live region; case selection and labeled previous/next/close remain available.
- Glyph buttons avoid inset padding that squeezes their content, keep a 48dp
  width/minimum height, and allow their height to grow with text.
- Tab-switcher rows expose standard selected/unselected state with `Role.Tab`;
  its panel title is an accessibility heading. The Close action remains separate.

Only UI layout/semantics changed. Engine/tab ownership, navigation, Shield,
network policy, profiles, permissions, artwork and media architecture are unchanged.
No dependency, endpoint or service is added.

## Verification

2026-10-31 BUG-092: geometry fixtures use `createFontFamilyResolver` with an
app-only Configuration to pin font weight (0 by default, plus explicit 300 in
the new regular/bold case), alongside their existing density/font-scale override.
This follows the [Compose font-resolver API](https://developer.android.com/develop/ui/compose/text/fonts).
No system text/accessibility setting changes. The selected-tab test scrolls the
lazy list to each row before asserting its state. The historical narrow-width
failure was not reproduced in the unchanged tests with system Bold text enabled;
its original trigger remains unattributed. These are test changes, with no app
layout change. Focused Pixel 9a checks: 8/8 plus resize/rotation server audit PASS.
The per-test private-tab cleanup has a contained failing-JUnit regression (1/1 PASS).
Final full gate `logs/codex-bug092-final`: **227/227**, all **25 server audits**,
separate restart **1/1 + audit**, protected profile unchanged. Actual system Bold
text 300 / font scale 1.15 stayed unchanged throughout; app-only geometry cases
cover regular and bold resolvers at 2x. BUG-092/093 Verified/Closed for test tooling;
no application-layout cause was established for the historical width failure.

BUG-056 adds `LandscapeLayoutTest` (five scenarios) and the loopback-only
`tools/fixtures/landscape_server.py` on port **8720** (BUG-061 moved it off 8719,
which stays never-listened for LoadErrorTest/HistoryTest). It checks actual Activity
landscape geometry, reachable labeled tools/Back, scrolling observed by the fixture,
retained GeckoView/session and address edits through rotation, and user-started
quiet-tone fixture media state/stop (the established media fixture on 8711/8712).
Media state proves callbacks/lifecycle only. On 2026-10-18 the owner separately
confirmed audible playback continues through portrait → landscape → portrait
on `6436554`: **owner-confirmed PASS** for that rotation scenario. This does not
confirm private playback, screen-off, interruptions or headphones. Large text is
app-local at 2x.
The test listener preserves saved tabs/downloads and removes only fixture visits;
four protected profile files are hashed before/after. Final **device PASS
(agent-observed): 20/20** (Landscape 5, accessibility 6, fullscreen 1, Find 4,
address bar 4). Both resize/rotation server audits PASS: one document each, all
allowed controls arrived, zero blocked arrivals. Lint, 64 app JVM tests and debug
build PASS. Four profile hashes unchanged. Final screenshots reviewed; fixture
processes and this session's three mappings removed. HANDOFF §4 records commands
and evidence; the earlier runs below are historical.

Related test safety, BUG-057: FullscreenTest now dismisses the app's IME and waits
for Activity focus and the painted fixture, then refreshes/validates target bounds
before native input. Android rejected the earlier off-window event. The corrected
phone scenario passes **1/1**; this fixes test readiness, not fullscreen app logic.

For this focused suite, start this fixture and the existing Shield/media fixture
server (8711/8712), map only those targeted ports, then run:

```powershell
python tools\fixtures\landscape_server.py
# In another PowerShell: python tools\fixtures\shield_fixture_server.py
# In a second PowerShell with the selected ANDROID_SERIAL:
adb -s $env:ANDROID_SERIAL reverse tcp:8711 tcp:8711
adb -s $env:ANDROID_SERIAL reverse tcp:8712 tcp:8712
adb -s $env:ANDROID_SERIAL reverse tcp:8720 tcp:8720
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.LandscapeLayoutTest" "-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true"
adb -s $env:ANDROID_SERIAL reverse --remove tcp:8720
adb -s $env:ANDROID_SERIAL reverse --remove tcp:8711
adb -s $env:ANDROID_SERIAL reverse --remove tcp:8712
```

Check each exit status and inspect the XML count (expected five). Stop only this
fixture process after the run; do not remove other projects' mappings.

Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254.
Toolchain: JBR 25.0.3, Gradle 9.6.1, AGP 9.4.1, Kotlin/Compose compiler 2.4.21,
Compose BOM 2026.09.00. Baseline lint, 57 units and debug build passed; final
results are recorded in HANDOFF §4.

`AccessibilityLayoutTest` uses app-composition size/font overrides; it never
changes Android display, text size, accessibility or rotation settings. Its
landscape case temporarily requests orientation for this Activity only and
restores its previous configuration/policy (BUG-044).

- Before-fix phone regressions: **FAIL 3/3**. At 280dp / 2x text the address
  field was 79.6dp wide, Find had 0dp visible width, and Selected semantics
  was absent (BUG-042/043).
- Corrected first run: **5/6 PASS**, with all product regressions passing;
  landscape cleanup timed out (BUG-044). Corrected second run: **5/6 PASS**;
  first cold test saw no semantics root after setContent (BUG-045).
- A bounded root-readiness check now precedes geometry assertions. BUG-045's
  underlying timing cause remains unconfirmed. The corrected focused run passed
  **6/6**, with both server scenarios PASS.
- First full suite: **113/114**; all 13 server audits PASS. The remaining failure
  was the new touch-size assertion reading clipped `boundsInRoot` (BUG-046).
  The corrected isolated check passes using measured `size`, a separate visible
  assertion, and explicit dismissal of leftover IME insets for geometry fixtures.
  Final full suite: **device PASS (agent-observed), 114/114**, all **13 server
  audits PASS**. Saved normal-session and download-journal SHA-256 values
  unchanged. Final debug APK: 211,514,407 bytes. Evidence stays local in
  `logs/a11y-final/`; BUG-045 remains Investigating with its mitigation passing.
- Tests cover address/Find widths, reachable 48dp tool targets, short-window
  page space, start-page scrolling, selected state, real Activity landscape,
  and address-edit/GeckoSession/GeckoView retention through reflow. The fixture
  auditor requires one document, allowed controls present, and zero blocked
  arrivals for resize/rotation cases.

With fixture servers and targeted ports 8711–8715 active, and one authorized
target explicitly selected in `ANDROID_SERIAL`:

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\a11y-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.AccessibilityLayoutTest"
python tools\fixtures\verify_accessibility.py --since-file logs\a11y-start.txt
```

Check each exit status before continuing. Tests preserve the owner's saved tabs
and download journal with the existing run guards. Screenshots/logs remain local.

**Owner checks still pending:** actual TalkBack speech/traversal (including the
scrolling controls, selected tabs and separate Close action), switch access, real
split screen, and system large-text variations. AGENTS §8 reserves those system
setting/other-app interactions to the owner; no automation toggled them. Existing
audio sensory checks are not upgraded by layout or media-state assertions.

Primary references:
[Compose accessibility defaults](https://developer.android.com/develop/ui/compose/accessibility/api-defaults),
[semantics](https://developer.android.com/develop/ui/compose/accessibility/semantics),
[custom measurement](https://developer.android.com/develop/ui/compose/layouts/custom),
[flow layouts](https://developer.android.com/develop/ui/compose/layouts/flow).
The distinction between measured size and clipped bounds was checked in the
[AndroidX SemanticsNode source](https://raw.githubusercontent.com/androidx/androidx/androidx-main/compose/ui/ui/src/commonMain/kotlin/androidx/compose/ui/semantics/SemanticsNode.kt).
