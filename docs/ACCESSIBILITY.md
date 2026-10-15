# Accessibility and responsive controls

This Phase 3 slice improves browser controls at narrow widths, large text and
short window/keyboard heights. It is not a full TalkBack certification.

## Behavior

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
