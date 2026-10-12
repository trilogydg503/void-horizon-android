# Bug Tracker â€” VOID HORIZON for Android

**Next free ID:** `BUG-005`

## Open bugs

None open. BUG-001 â€¦ BUG-004 are Verified/Closed (entries kept below).

### BUG-004 â€” Outside touch mode, focus returns to the address bar after Go
- Severity:     low (accessibility: hardware keyboard, D-pad, switch access)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Shield 0.2.0, uncommitted)
- Repro:        1. Leave touch mode (any hardware key event, e.g. `adb shell input keyevent 66`;
                `dumpsys window` shows `mInTouchMode=false`). 2. Type an address, press Go/Enter.
- Expected:     Keyboard focus moves to the page.
- Actual:       Focus is cleared, Android re-assigns it to the first focusable view â€” the address bar.
                `AddressBarTest.goSubmitsReleasesFocusAndShowsTypedAddress` fails (it passed in touch mode).
- Evidence:     instrumented run 2026-10-12 (7/8, this test failing), `mInTouchMode=false`.
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   BUG-003's fix only cleared focus; outside touch mode Android immediately gives focus to the
                first focusable view instead of leaving it unassigned.
- Patch script: `tools\patches\BUG-004-focus-page-after-go.py`
- Fix:          A successful Go asks the tab's GeckoView to take focus (after it is composed).
- Verification: device PASS â€” instrumented suite 8/8 with `mInTouchMode=false` verified before and after
                the run (the same test failed in that mode before the fix); also 8/8 in touch mode.
- Commits:      `57c1957`

### BUG-003 â€” Address bar stays focused and empty after submitting
- Severity:     low (UX; keyboard covers the page, address not shown while loading)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Phase 1 slice 1, uncommitted)
- Repro:        1. Tap the address bar. 2. Type `localhost:8711/cold.html?run=x`. 3. Press Enter (adb `input keyevent 66`).
- Expected:     Keyboard closes; the bar shows the requested address while it loads, then the committed address.
- Actual:       Page loads, but the bar stays focused, empty (hint shown), keyboard up.
- Evidence:     `logs\vh_shot_shell3_loaded.png` (local).
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   After submit, focus was not cleared; the focus handler re-entered edit mode and copied
                the not-yet-committed (empty) address into the field.
- Patch script: `tools\patches\BUG-003-address-bar-after-submit.py`
- Fix:          A user-typed submission shows its URL immediately (page-initiated loads still wait for the
                engine's committed location, to avoid address spoofing); focus is cleared with `force = true`.
- Verification: device PASS â€” instrumented `AddressBarTest.goSubmitsReleasesFocusAndShowsTypedAddress`
                on the Pixel 9a (IME Go â†’ field not focused, typed address shown). Screenshot
                `logs\vh_shot_shell4.png` shows the typed URL during load.
                Note: `adb shell input keyevent 66` is a hardware-key event that leaves touch mode; Android
                then moves focus back to the first focusable view (the address bar, URL selected). Physical
                keyboards behave the same; on-screen Go does not. Owner hand-check with the on-screen Go
                key is still welcome.
- Commits:      `3566580` (fixed before the slice's first commit; patch script included)

### BUG-002 â€” Address bar shows and pre-fills `about:blank`
- Severity:     low (UX; no security impact â€” the app refused to open it)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Phase 1 slice 1, uncommitted)
- Repro:        1. Launch the app (new tab). 2. Observe the address bar. 3. Tap it and press Enter.
- Expected:     Empty field with the "Enter a web address" hint; focusing it lets the user type a new address.
- Actual:       Field shows `about:blank` (the fresh GeckoSession's initial location); focusing pre-fills it,
                so Enter submits `about:blank` â†’ "only http and https addresses" notice.
- Evidence:     `logs\vh_shot_shell1.png`, `logs\vh_shot_shell2.png` (local).
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   `onLocationChange` copied every location, including the initial `about:blank`, into the visible address.
- Patch script: `tools\patches\BUG-002-address-bar-about-blank.py`
- Fix:          `about:blank` is shown as an empty address; focusing the field selects all text so typing replaces it.
                The first version of the patch script was not idempotent (second run aborted, nothing written);
                fixed before commit â€” both runs now report "already applied".
- Verification: device PASS â€” after the fix the new tab shows the hint, typed text replaces it and the
                fixture loads (`logs\vh_shot_shell3_typed.png`, run `app2`: 7 requests, 0 LEAKs).
- Commits:      `3566580` (fixed before the slice's first commit; patch script included)

## Upstream / engine gaps

Engine and platform limits, kept separate from app defects. Evidence and runs:
`docs/ARCHITECTURE.md` Â§5.

- **GAP-WV-1 â€” WebView: subresource redirect hops bypass `shouldInterceptRequest`.**
  Allowed URL â†’ 302 â†’ blocked URL is fetched (run `wvredir1`, Pixel 9a,
  WebView 156.0.8078.25). No network-level mitigation in the WebView API.
- **GAP-WV-2 â€” WebView: WebSocket handshakes bypass `shouldInterceptRequest`**
  (run `wvws1`). Only a page-level document-start shim is possible.
- **GAP-WV-3 â€” WebView: service-worker fetches need the process-wide
  `ServiceWorkerController` client** (control run `wvswoff1` leaked; `wvswon1` blocked).
- **GAP-GK-1 â€” GeckoView: self-initiated traffic on first run** â€” 27.6 MB from
  Mozilla Remote Settings (tracking-protection lists, certificate revocation
  data, signatures) with the services that GeckoView settings expose turned off
  (run `gkfirst1`, GeckoView 158).
- **GAP-GK-2 â€” GeckoView: Safe Browsing v5 list update to
  `safebrowsing.googleapis.com` despite `ContentBlocking.SafeBrowsing.NONE`**
  and the v4 `browser.safebrowsing.*` prefs off (run `gkfirst1`).
  **Worked around** in the spike by also disabling
  `browser.safebrowsing.provider.google5.enabled`,
  `features.{malware,phishing,harmfuladdon}.update` and
  `downloads.remote.enabled` (`tools\patches\spike_gecko_safebrowsing_off.py`);
  device-verified 0 Google hosts in run `gkfirst2`. Must be re-checked on every
  Gecko bump (pref names can change).
- **GAP-GK-3 â€” GeckoView: scripted popups need a user gesture** (popup
  blocker); default browser behaviour, noted for popup tests (`gkpopup1`).
- **GAP-GK-4 â€” GeckoView: add-on blocklist cannot be turned off alone.**
  Owner wanted `blocklists/addons-bloomfilters` off, but
  `extensions.blocklist.enabled=false` also disables the GPU blocklist the
  owner keeps (`Blocklist.sys.mjs` `GfxBlocklistRS._ensureInitialized`).
  Approved with note: stays on; hosts are the already-approved Mozilla Remote
  Settings hosts (run `gkfirst3`).
- **GAP-GK-5 â€” GeckoView: password-recipes sync cannot be turned off by pref.**
  `signon.recipes.remoteRecipes.enabled=false` only stops Gecko from using the
  recipes; Remote Settings still syncs `main/password-recipes` because Gecko
  ships a dump for it (`remote-settings.sys.mjs` `_client`). Approved with
  note: same Mozilla hosts (run `gkfirst3`).
- **GAP-GK-6 â€” GeckoView: in-process DNS queries (HTTPS records).** With
  `network.dns.native_https_query=true` (Gecko default), a fresh profile sent
  UDP/53 from the app's own socket to the phone's configured resolver
  (fresh-profile app run, 2026-10-12; Private DNS was off). Not a third party,
  but it may **bypass Android Private DNS** when that is on â€” untested (needs a
  phone-settings change â†’ owner gate). Turning the pref off would route lookups
  through the system resolver but lose HTTPS-record features (e.g. ECH hints).
  Owner decision pending.

---

## Entry format

IDs are never reused; closed entries are kept. Statuses: **Open**,
**Investigating**, **Fixed â€” awaiting verification**, **Verified/Closed**,
**Blocked**. Close a product bug only with device evidence.

```text
### BUG-00N â€” <title>
- Severity:     critical / high / medium / low
- Status:       Open
- Found:        YYYY-MM-DD
- Device:       <model>, Android <release> (SDK <n>), engine <name/version>, build <versionName / commit>
- Repro:        1. ... 2. ...
- Expected:     ...
- Actual:       ...
- Evidence:     logs\... / screenshot path (redacted; no URLs with queries, tokens, cookies)
- Files:        ...
- Root cause:   ...
- Patch script: tools\patches\BUG-00N-....py
- Fix:          ...
- Verification: <commands + labelled results>
- Commits:      <hash(es), recorded in the next docs commit>
```

## Closed bugs

### BUG-001 â€” Instrumented tests crash on Android 17 (Espresso 3.5.0 reflection)
- Severity:     low (test tooling only; no user-facing effect)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37, build DP11.260918.006), no engine, build 0.1.0-debug (uncommitted scaffold)
- Repro:        1. `.\gradlew.bat connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true` on the phone.
- Expected:     `FoundationLaunchTest` runs its 3 tests.
- Actual:       All 3 fail before any assertion:
                `NoSuchMethodException: android.hardware.input.InputManager.getInstance []`
                at `androidx.test.espresso.Espresso.onIdle`, via Compose `EspressoLink.runUntilIdle`.
- Evidence:     `logs\connected-tests.txt` (local, ignored); stack trace from
                `app\build\outputs\androidTest-results\connected\...`.
- Files:        `gradle\libs.versions.toml`, `app\build.gradle.kts`
- Root cause:   Compose `ui-test-junit4` 1.12.1 resolves `espresso-core` 3.5.0 transitively.
                3.5.0 reflectively calls the hidden `InputManager.getInstance()`, removed on API 37.
                Upstream fixed it in espresso-core 3.7.0 ("Use getSystemService instead of
                reflective InputManager.getInstance").
- Patch script: `tools\patches\BUG-001-espresso-api37.py`
- Fix:          Pin `androidx.test.espresso:espresso-core:3.7.0` on the androidTest classpath
                (dependency report: `3.5.0 -> 3.7.0`).
- Verification: device PASS â€” `connectedDebugAndroidTest` on Pixel 9a / Android 17: 3 tests, 0 failures.
- Commits:      `22f26df` (fix landed together with the scaffold it was found in)
