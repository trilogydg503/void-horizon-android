# Site permissions — camera, microphone and location

Phase 2 permission controls: explicit camera/microphone consent (2026-10-14,
`57ecb10`) and location consent (2026-10-14, this slice). Site notifications,
screen/system-audio capture and other privileged content requests remain denied.
Notification delivery would need a push service and stays out of scope.

## Controls

Open **Permissions** below the search/bookmarks row. Camera, microphone and
location start **Blocked** on every document. **Ask for this page** enables native
prompts for the selected secure origin only. This does not grant anything by itself.
The setting lives in memory in that tab, including private tabs, and resets on
navigation, reload, recovery or process restart. It is not a domain-wide rule.

If Android has not authorized the requested device, the app first explains
**Enable camera/microphone for VOID HORIZON?**. **Continue to Android** opens the
system permission dialog, which the owner must answer. Gecko's Android-permission
callback has no requesting URI; this step authorizes an app capability only.
The later media callback validates the actual requesting origin and separately
asks **Allow camera/microphone? → Allow once** before granting its media sources.
Android's app permission can persist; website consent is not written to disk.

**Deny**, Back and dismiss reject the current request; **Block** suppresses further
requests until you enable Ask again. An unanswered native prompt expires
after 60 seconds. New requests while a prompt is pending are rejected. Native
prompts are rejected on tab switch, backgrounding, navigation, close, crash and
Activity destruction; a late system result cannot approve the old document.
BUG-034 rejects the engine callback immediately even while Android's own dialog
is outstanding; its 60-second deadline covers both stages.
Already authorized capture is not a promise of background capture support.

### Location

Gecko's order is the reverse of capture: the site request comes first, with the
top-level page address. With Ask enabled, the app asks **Allow location? → Allow
once** for that exact origin. Only after that does it open Android's location dialog,
if the app does not hold location yet. Android 12+ offers Precise or Approximate,
and either one is enough. Gecko then asks the app for `ACCESS_FINE_LOCATION`. The app
grants that step only once, for the same live document whose site consent was just
given, and only if Android holds either location permission. Requests from frames of
other origins, other tabs, closed or stale sessions, and the background are denied
without a prompt. A page that keeps watching (`watchPosition`) can continue until
it is left or until **Block and reload**.

Where location comes from: GeckoView 158 creates only `AndroidLocationProvider`,
which reads Android's `LocationManager` (`toolkit/components/geolocation/
GeolocationService.cpp`; `GeckoAppShell.updateLocationListeners`). Gecko's network
geolocation provider is used only if `geo.provider.use_mls` or `geo.provider.testing`
is true. Both are pinned false in `engine-prefs.json`, and Android builds do not
define the network URL. The app adds **no self-initiated location host**. Android's
own location services (for example Google's network location, a phone setting)
belong to the OS, not to this app's network traffic.

### Nothing is remembered for a site (BUG-036)

GeckoView stores every content-permission answer with
`Services.perms.addFromPrincipal(…, EXPIRE_NEVER)` (normal mode; private principals
are session-only and dropped when the last private context ends). Gecko then answers
later requests itself, in any tab and after restart, without asking the app. The
app therefore removes the records of every type it answers (location, notifications,
persistent storage, XR, local device/network access):

- **At startup, before the first navigation:** a cleanup attempt is bounded at
  5 s. BUG-054 (2026-10-18) fixes the old timeout/error path that incorrectly
  marked cleanup successful. A query error, null result, synchronous failure or
  timeout now leaves navigation blocked and shows **Retry permission check**.
  Retry uses the real engine query; only success releases pending pages. A late
  result from a timed-out attempt is ignored. The Shield bypass does not bypass
  this separate gate. No permission or origin is added to diagnostics.
- **After each answer:** Gecko writes its record asynchronously; the app looks again
  at 30 ms … 4 s and removes it.
- **When a page commits:** records reported for the new page are removed.

GeckoView's documented `setPermission(…, VALUE_PROMPT)` stores a new "prompt" record
for the origin. The app passes `UNKNOWN_ACTION` (0) instead, which
`PermissionManager::AddInternal` treats as removal from memory and the database.
This relies on Gecko internals; `LocationPermissionsTest` catches a change at every
Gecko bump. Autoplay, DRM, tracking-protection and storage-access records (Gecko's
own policy and login heuristics) are left alone.

**Block** revokes eligibility. After a capture or location has been authorized, it
becomes **Block and reload (stops this page's media and location)**: an explicit
reload ends that document's streams and position watch. It never reloads unrelated tabs. Switching the control on or
opening the panel does not reload a page or stop user-started playback.

## Boundary

- PermissionDelegate is attached before opening each normal/private/popup/restored
  GeckoSession and reattached on crash recovery.
- Only the live selected tab, foreground Activity and committed exact origin are
  eligible. HTTP is accepted only for literal loopback secure-context fixtures.
  Scheme, host and effective port must match; lookalikes, credentials, unsafe
  schemes, trailing-dot hosts and separate-network addresses are refused.
- Cross-origin frames, background tabs, stale engine sessions and screen/audio-
  capture sources are denied. Only engine-provided camera/microphone sources are
  passed back; device names are not displayed or persisted.
- Both site consent and Android CAMERA/RECORD_AUDIO authorization must hold at
  completion. No app bridge is exposed to page scripts and no new network service
  or third-party dependency is added.
- Gecko's existing autoplay and DRM policy is preserved; unknown privileged
  content permissions default to deny. `ACCESS_COARSE_LOCATION` and
  `ACCESS_FINE_LOCATION` are declared and requested together, only after site
  consent; no notification permission is added, and the existing push-disabled
  engine policy stays unchanged.
- `CapturePermissions.kt` owns per-document consent; `CaptureRuntime.kt` owns one
  app-system-dialog callback; MainActivity owns the ActivityResult launcher.
  BUG-032 rejects consent synchronously before trusted UI navigation queues Gecko
  work, as well as at engine PageStart.

## Verification

Local fixture port **8715** is reserved. It runs on PC loopback and serves two
distinct origins/sites (`localhost` and `127.0.0.1`). It acquires local media only
after approval, reports synthetic event names, and never records/uploads media.

```powershell
python tools\fixtures\capture_permission_server.py
```

In a second PowerShell window, select the authorized phone first:

```powershell
$env:ANDROID_SERIAL = "<selected target from adb devices -l>"
$adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe"
& $adb devices -l
& $adb reverse tcp:8715 tcp:8715
Get-Date -Format o | Set-Content -Encoding utf8 "logs\capture-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.CapturePermissionsTest"
python tools\fixtures\verify_capture_permissions.py --since-file logs\capture-start.txt
& $adb reverse --remove tcp:8715
```

Check each exit status; the full suite also requires fixture ports 8711–8714.
The existing run listener preserves saved normal tabs and removes test History.
Tests never approve Android permission dialogs. Synthetic callbacks test pending
consent races; real page APIs test default capture/location/notification denial.

Location: `kind=location` makes the first button **Request location**
(`watchPosition`); the page reports only `location-granted` / `location-denied-N`,
never coordinates. Automated check, same server and mapping:

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\location-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.LocationPermissionsTest"
python tools\fixtures\verify_location_permissions.py --since-file logs\location-start.txt
```

Location grant/revocation status (2026-10-14, 17:49–17:51, build `656aebc`, Pixel 9a /
Android 17): **owner-confirmed PASS**, normal and private tab. The owner chose Precise in
Android's dialog (both location permissions now granted to the app). After each Block and
reload, the indicator disappeared and later requests were denied. Device evidence
(agent-observed): fixture `location-granted` at 17:49:31 and 17:50:30, `location-denied-1`
before and after each. Android's fused-provider log shows registrations for this app at
17:49:32 → 17:49:44 and 17:50:31 → 17:50:43, one fix each, and nothing after. The owner
used the one-shot button on the `kind=both` page. Revoking a continuous `watchPosition`
(`kind=location`) has automated coverage only for the denial path.

For an owner-assisted grant check, open `localhost:8715/?run=ownercapture&kind=both`,
tap Permissions → Ask for this page, then Request capture. Follow the native app
explanation, answer Android's camera/microphone prompts, and approve the final
site prompt. The title should report `granted` and Android should show capture
indicators. Block and reload must remove those indicators; another request must
be denied until Ask is enabled again. Check normal/private modes, reload and tab
close. Do not claim successful grant/revocation until those checks are observed.

Grant/revocation status (2026-10-14, 17:08–17:10, build `57ecb10`, Pixel 9a /
Android 17): **owner-confirmed PASS**. The owner answered Android's camera and
microphone prompts (both now granted to the app) and approved the site prompt,
once in a normal tab and once in a private tab. In both cases the capture
indicator disappeared after Block and reload. Device evidence (agent-observed):
the fixture logged `granted` twice. Android's camera service logged CONNECT then
DISCONNECT for this app, 17:08:48 → 17:09:27 and 17:10:19 → 17:10:42, and appops
logged camera/microphone access of matching length (≈39 s and ≈23 s). All 33
later requests were `denied-NotAllowedError` with no further grant, and camera
and microphone were closed afterwards. A page whose document is reloaded cannot
report `ended`, so the camera service log is the release evidence.
