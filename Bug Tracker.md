# Bug Tracker — VOID HORIZON for Android

**Next free ID:** `BUG-002`

## Open bugs

None open. BUG-001 (test tooling) is Verified/Closed.

## Upstream / engine gaps

Engine and platform limits, kept separate from app defects. Evidence and runs:
`docs/ARCHITECTURE.md` §5.

- **GAP-WV-1 — WebView: subresource redirect hops bypass `shouldInterceptRequest`.**
  Allowed URL → 302 → blocked URL is fetched (run `wvredir1`, Pixel 9a,
  WebView 156.0.8078.25). No network-level mitigation in the WebView API.
- **GAP-WV-2 — WebView: WebSocket handshakes bypass `shouldInterceptRequest`**
  (run `wvws1`). Only a page-level document-start shim is possible.
- **GAP-WV-3 — WebView: service-worker fetches need the process-wide
  `ServiceWorkerController` client** (control run `wvswoff1` leaked; `wvswon1` blocked).
- **GAP-GK-1 — GeckoView: self-initiated traffic on first run** — 27.6 MB from
  Mozilla Remote Settings (tracking-protection lists, certificate revocation
  data, signatures) with the services that GeckoView settings expose turned off
  (run `gkfirst1`, GeckoView 158).
- **GAP-GK-2 — GeckoView: Safe Browsing v5 list update to
  `safebrowsing.googleapis.com` despite `ContentBlocking.SafeBrowsing.NONE`**
  and the v4 `browser.safebrowsing.*` prefs off (run `gkfirst1`).
  **Worked around** in the spike by also disabling
  `browser.safebrowsing.provider.google5.enabled`,
  `features.{malware,phishing,harmfuladdon}.update` and
  `downloads.remote.enabled` (`tools\patches\spike_gecko_safebrowsing_off.py`);
  device-verified 0 Google hosts in run `gkfirst2`. Must be re-checked on every
  Gecko bump (pref names can change).
- **GAP-GK-3 — GeckoView: scripted popups need a user gesture** (popup
  blocker); default browser behaviour, noted for popup tests (`gkpopup1`).
- **GAP-GK-4 — GeckoView: add-on blocklist cannot be turned off alone.**
  Owner wanted `blocklists/addons-bloomfilters` off, but
  `extensions.blocklist.enabled=false` also disables the GPU blocklist the
  owner keeps (`Blocklist.sys.mjs` `GfxBlocklistRS._ensureInitialized`).
  Approved with note: stays on; hosts are the already-approved Mozilla Remote
  Settings hosts (run `gkfirst3`).
- **GAP-GK-5 — GeckoView: password-recipes sync cannot be turned off by pref.**
  `signon.recipes.remoteRecipes.enabled=false` only stops Gecko from using the
  recipes; Remote Settings still syncs `main/password-recipes` because Gecko
  ships a dump for it (`remote-settings.sys.mjs` `_client`). Approved with
  note: same Mozilla hosts (run `gkfirst3`).

---

## Entry format

IDs are never reused; closed entries are kept. Statuses: **Open**,
**Investigating**, **Fixed — awaiting verification**, **Verified/Closed**,
**Blocked**. Close a product bug only with device evidence.

```text
### BUG-00N — <title>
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

### BUG-001 — Instrumented tests crash on Android 17 (Espresso 3.5.0 reflection)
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
- Verification: device PASS — `connectedDebugAndroidTest` on Pixel 9a / Android 17: 3 tests, 0 failures.
- Commits:      `22f26df` (fix landed together with the scaffold it was found in)
