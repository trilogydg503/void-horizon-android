# Bug Tracker — VOID HORIZON for Android

**Next free ID:** `BUG-002`

## Open bugs

None open. BUG-001 (test tooling) is Verified/Closed.

## Upstream / engine gaps

To be recorded by the Phase 0 engine spike (WebView vs GeckoView). Engine and
platform limits are listed here separately from app defects.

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
