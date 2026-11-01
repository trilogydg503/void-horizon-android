# Page text and zoom — Slice 12

Tools → **Page text & zoom** controls web-page text and pinch zoom. The scrollable
dialog exposes **Follow Android font size** (default), fixed **75%, 100%, 125%,
150%, 175%, 200%**, an off-by-default **Allow zoom on pages that disable it**
switch, and Reset. Reset follows Android again and turns force zoom off.

One local preference applies to all normal and private tabs. It stores no site
identifier, URL or private browsing data. Browser controls continue to use Android
font scaling. These are browser preferences, not changes to phone settings.

Changing a preference never reloads a page, replaces a session or starts/stops
media. Reload an existing page deliberately if needed to apply the new text size.
This can lose form edits, so the settings panel does not perform that action.
Pinch zoom is page magnification; the percentage choices change text sizing.
PDF layout is controlled by the bundled PDF viewer rather than these HTML text
percentages. This slice does not claim to reflow every site or PDF.

## Native integration

`engine/PageDisplaySettings` configures the single runtime before its first
navigation, then applies later choices through public Gecko APIs. Fixed text
factors disable automatic font following before setting the factor; Follow
Android enables Gecko's system-font listener. Force zoom uses the engine's
`forceUserScalableEnabled` setting. No injected page CSS, privileged content
bridge, custom renderer, dependency, permission or network source is added.

Firefox 159 routes its font-size factor through the OS zoom policy, whose default
is full-page zoom. The source-verified `browser.display.os-zoom-behavior=2` selects
text-only zoom (BUG-099); its definition is in
[StaticPrefList.yaml](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_159_0_RELEASE/modules/libpref/init/StaticPrefList.yaml). The phone
checks include a nontext pixel control as well as text geometry.

The APIs were checked in the pinned GeckoView 159 AAR and its
[Firefox 159 source](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_159_0_RELEASE/mobile/android/geckoview/src/main/java/org/mozilla/geckoview/GeckoRuntimeSettings.java).
The source documents that text-size changes may require a session reload.
Compilation and phone behavior establish this slice's evidence; the latest
central Javadoc alone is not pinned-version verification.

## Verification

- Starting checkout: clean `main`, `30587c5`. Local baseline lint/JVM/debug build PASS.
- Host audit regressions: 190/190 PASS (after using an accessible temporary
  directory and process permissions; the sandbox-limited attempt is not a PASS).
- Automated PASS: lint, 146 JVM tests, debug/test APK build, Shield 17 + 91 tests.
- Focused **device PASS (agent-observed)**: preference recovery 3/3 (`slice12-guard`),
  display actions **4/4 + server audit PASS** (`slice12-focused-final`), protected
  profile unchanged. Text fixture reports 20px → 30px at 150%, 40px at 200% in both
  browsing modes; the nontext marker's pixel height is unchanged. Actual pinch zoom
  exceeds 1.2x then resets to 1x. Panel and normal text screenshots inspected.
- Final local lint/JVM/debug build and merged-release input audit PASS; all 26
  engine prefs verified against Firefox 159.
- Final **device PASS (agent-observed)** at `15556e9` (app implementation `e77904c`):
  `python tools/release/run_phone_suite.py --output logs/slice12-final`, **258/258
  tests, 30/30 server audits, restart 1/1 + audit PASS**; zero failures/errors/skips.
  Four protected profile files are byte-identical; page-display preference values/key
  presence restored and recovery copies removed. Project reverse mappings removed.
  BUG-098–102 Verified/Closed. Debug install-over only; personal release 0.1.6 unchanged.
- First full gate (`slice12-full`): **256/258**, profile unchanged. Two existing
  accessibility cases exposed readiness/live-geometry races (BUG-101/102); audits
  and restart correctly NOT RUN. Test-only fixes retain the width/size thresholds
  and include the new button in reachability. Focused accessibility **8/8 + server
  audit PASS** (`slice12-accessibility`), including regular/bold text and delayed resume.
- Initial display batch: 1/4, profile unchanged. Playback passed; the other cases
  exposed BUG-098's temporary-title assertions and BUG-099's native zoom policy.
  This run is not accepted as verification. Preference guard: 3/3 device PASS.
- Intermediate text-only run 3/4 exposed BUG-100's nested UI test helper; corrected
  before the final focused PASS. Failed runs remain separate from accepted evidence.
- The fixture reports acknowledged text geometry and actual visual-viewport
  scale. The audit requires exact navigation counts, text scaling in normal and
  private tabs, a locked/enabled/reset zoom sequence and playing media reports.
- Owner preferences are isolated before engine startup, with a hash-verified,
  atomically installed recovery copy in `no_backup`. Original key presence and
  values are restored; interrupted runs reuse the verified original copy.
  Synthetic guard tests cover missing keys, interrupted runs and corrupt copies.
- Owner visual preference, TalkBack and audible continuity remain manual checks.
  No signed release/R8 runtime claim; personal release 0.1.6 unchanged.

```powershell
python tools\release\run_phone_suite.py --output logs\phone-display-new --class-name com.voidhorizon.browser.PageDisplayTest
python tools\fixtures\verify_page_display.py --since-file logs\phone-display-new\start.txt
```

The complete runner includes this audit. Fixture servers use the existing
project-owned loopback ports and remove only their own reverse mappings.
