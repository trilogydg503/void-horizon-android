# HTTP-only navigation: engine findings and decision

2026-10-15, GeckoView `158.0.20261007201254`; source reviewed at
`FIREFOX_158_0_BUILD2`. Owner approved the session-scoped action after the API
audit. The implemented action is available in **normal tabs only**. Private HTTP
exceptions are unavailable because this engine deliberately shares the permission
across private/container contexts (BUG-050); an independent transport guard keeps
private requests protected. Certificate errors still have no bypass.

## Current behavior

- An HTTPS-only failure opens a self-contained trusted error document with the
  exact HTTP origin, unencrypted-connection warning, lifetime/scope explanation,
  and **Allow HTTP until browser restart (normal tabs)**. The action is not offered
  for bad certificates, other load errors, malformed/separate-network addresses,
  private mode or an inactive Shield. Nothing is fetched over HTTP by this UI.
- Gecko's supported `document.reloadWithHttpsOnlyException()` runs only after a
  real touch on that document's button. It grants the origin permission and reloads;
  no native bridge, reflection, invented load flags or arbitrary page scripts.
  CSP permits only the fixed hashed script/style; the page includes no remote asset,
  path, query, fragment or credential. Callback state preserves the failed address
  and does not record the warning as a successful History visit (BUG-051).
- A normal tab displays **Not secure · HTTP connection is not encrypted** only
  for a committed HTTP document. Consent applies to that origin in other normal
  tabs/reloads until the browser process restarts. Closing a tab or backgrounding
  the app is not a process restart. Other origins/ports do not inherit consent.
- **Private transport boundary:** the built-in blocking extension redirects every
  ordinary private `http://` request (all types) to `https://` and cancels `ws://`
  and unparsable URLs, before rule readiness and site-Off handling. That is
  HTTPS-only behaviour without exceptions, also for an origin a normal tab allowed.
  Native navigation lets private `http://` top-level/frame loads reach that guard
  only while Shield is active, and denies them otherwise. BUG-052 (2026-10-15): the
  first version denied all private `http://` natively, so links to sites that do
  support HTTPS stopped opening in private tabs; fixed in Shield 0.5.1. The tab keeps
  the upgraded host/port until a web page commits, so a failed HTTPS attempt shows
  the private HTTP notice rather than a certificate error. Secure HTTPS/WSS and
  existing loopback fixtures are unaffected. Transport redirects/denials are not
  counted as ad-filter matches and private request details are not logged.
- `dom.security.https_only_mode_send_http_background_request=false` disables the
  anonymous HTTP timeout helper; normal HTTPS-only remains enabled. Slow failures
  can take longer. Release manifest cleartext remains false; Gecko has its own
  stack and its explicit normal-origin exception is the approved scoped policy.

No filter input, dependency, approved update host, signing key, artwork or normal
cookie/profile format changed. The attempted private container workaround was
removed after it failed: this permission forcibly strips both privateBrowsingId
and userContextId. Private browsing still uses its existing native private mode.

## Local-network devices (BUG-110, 2026-11-30)

A second, separate HTTP path exists for routers and other local devices, ported from
desktop BUG-136. It does **not** use the HTTPS-only exception above: Gecko already
leaves private IP addresses un-upgraded (`dom.security.https_only_mode.upgrade_local`
default false), so `http://192.168.88.1/` loads as typed.

- A typed bare address still opens as HTTPS. When a top-level `https:` load to a local
  host fails with refused, reset, timeout, interrupt or `ERROR_SECURITY_SSL`, the
  failure notice shows **Open over HTTP** (`LocalNetwork.httpFallback`). The tab loads
  its own stored address; nothing goes out in plaintext before that tap. Certificate
  errors, public hosts, `http:` failures and private tabs get no offer.
- A local name that Gecko does upgrade (for example `router.lan`) can still end in the
  HTTPS-only warning document above.
- Android 17 additionally blocks the app's local-network sockets until the user grants
  `ACCESS_LOCAL_NETWORK` (Nearby devices). Gecko then reports
  `ERROR_LOCAL_NETWORK_ACCESS_DENIED` (195); the notice offers **Allow**, which opens
  Android's prompt. This is a system permission for the whole app, not a per-origin
  browsing exception. Gecko's own LNA prompt for pages reaching local devices
  (`PERMISSION_LOCAL_NETWORK_ACCESS`) is still answered with deny.

## Fixture commands

Run the existing Shield (8711/8712), panel (8713), updates (8714) and permission
(8715) servers as documented for the full suite. The HTTP fixture reserves
8716/8718 (HTTP-only) and 8717 (untrusted TLS); 8719 remains unused. Bind loopback
only. Generate a short-lived self-signed **fixture** TLS certificate under ignored
logs (never trust/install it), then in a separate PowerShell window:

```powershell
python tools\fixtures\http_exception_server.py --cert logs\http-fixture-cert.pem --key logs\http-fixture-key.pem
```

The test listener enables exact `.invalid` host mappings via
`vhHttpFixtures=true` before runtime creation. The runtime includes these mappings
only when both the test flag and Android's debuggable bit are true; normal startup
and release builds do not enable them. No LNA/address-space override remains:
the initial pixel-named control matched a genuine filter, so the fixture uses the
existing allowed `photo.gif` resource instead. No phone DNS/hosts/proxy setting changes.
Use the selected target for all eight reverse mappings, remove only those mappings
afterward, and always preserve the installed APK/profile:

```powershell
adb devices -l
$env:ANDROID_SERIAL = '<selected authorized USB phone>'
8711..8718 | ForEach-Object { adb -s $env:ANDROID_SERIAL reverse "tcp:$_" "tcp:$_" }
Get-Date -Format o | Set-Content -Encoding utf8 logs\http-full-start.txt
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.vhHttpFixtures=true"
python tools\fixtures\verify_http_exceptions.py --since-file logs\http-full-start.txt
```

Run the other 13 audits against the same start time. A focused restart check uses
`class=com.voidhorizon.browser.HttpExceptionTest#restartScope` and
`vhHttpRestartStage=verify` in a fresh instrumentation process, then the HTTP
auditor's `--restart-verify` option. It must see another warning and no HTTP document.
No corrupt/fresh profile shortcut or app data wipe is used.

## Initial API finding and subsequent device correction

The queued HANDOFF scope is one exact failed origin/navigation, with no global
HTTPS-only change, no persistence and Shield attached first. The public engine
API reviewed does not implement that scope.

| API | Observed source behavior | Fit |
| --- | --- | --- |
| `GeckoSession.Loader` / `LoadFlags` | No HTTPS-only exemption flag exposed | Cannot request a one-navigation exception |
| Error document `document.reloadWithHttpsOnlyException()` | Registers `https-only-load-insecure` with `LOAD_INSECURE_ALLOW_SESSION` and `EXPIRE_SESSION`, then reloads over HTTP | Origin permission for the engine session, broader than one navigation |
| `ContentPermission` / `StorageController.setPermission` | HTTPS-only permission type is absent from public conversion; unknown types are filtered from permission enumeration | Cannot use our supported site-permission removal path to narrow it |
| Runtime `allowInsecureConnections` | Runtime-wide HTTPS-only control | Too broad; not proposed |
| `contextId` / `clearDataForSessionContext` | Separate storage context, but this permission force-strips private and container IDs | Does not isolate HTTP consent; failed device workaround removed |

The permission is tested against an exact principal, with private/container IDs
force-stripped by PermissionManager's `kStripOAPermissions`. The original API audit
had not examined that normalization and only predicted same-context sharing.
The phone found broader sharing (BUG-050); the final private transport guard above
is necessary. No isolated-context claim is made for the engine permission.

The HTTPS-only code also exempts subresources and WebSockets when their triggering
principal has an exception. Horizon Shield would still run, but this action could
not truthfully be labelled "allow just this request".

A second source finding: Gecko's HTTPS timeout helper can send an anonymous HTTP
probe to the origin root before any exception tap. The pinned pref
`dom.security.https_only_mode_send_http_background_request` defaults to true,
with a 2200 ms timer; the pre-feature app did not override it. This is conditional source
behavior in the original audit, **not a phone-observed request then**. It omits the requested path and uses
anonymous/no-cache flags. To require zero HTTP before consent, disable that helper
explicitly and verify both the slow-HTTPS failure path and normal startup on the
phone. The implementation now pins the helper off; this can make failure warnings take longer.

## Owner decision

Owner approved Gecko's supported **session-scoped origin exception**, with
wording such as **"Allow HTTP for this site until browser restart"**, only after
an explicit warning that the connection is unencrypted and the choice also
applies to that origin in other tabs of the same browsing context. The precise
expiry wording must be verified before shipping, especially for private tabs.
Never offer this action for certificate errors. Keep HTTPS-only globally on,
Shield attached first, and a visible insecure-connection indicator after loading.

This supersedes the earlier one-navigation scope. The phone exposed the additional
private-sharing limitation, so the final action is normal-only with a separate
private transport boundary, rather than pretending private consent is isolated.
Private HTTP support would require a different, reviewed mechanism and is not shipped.

The gate comes from HANDOFF §7's exact-navigation acceptance criteria and
AGENTS §8/§11's owner-approved scoped-policy requirement. Earlier approval of an
HTTP button remains valid; this decision concerns its broader engine lifetime.

## Verification scope

- Deterministic HTTP-only fixtures with ordinary test hostnames; loopback hosts
  are normally exempt from Gecko's upgrade, so a localhost-only success proves
  nothing about the warning/exception. Record origin/site distinctions.
- Server logs: no requested HTTP document before the explicit action; Shield's
  blocked URLs never arrive afterward, and all allowed controls do arrive.
  Inspect engine timeout probes separately from document navigation; do not
  assume HTTPS-only implies zero HTTP packets.
- Real HTTPS-only error plus unrelated certificate error; no certificate bypass.
- Normal/private tabs, same-origin second tab, other origin, port, redirects,
  frames, popup, reload/Back, dismissal, tab close, crash and process restart.
  Prove and disclose actual permission scope and expiry. No owner profile wipe.
- Preserve truthful visible address, active media, current normal session and
  permissions. Lint/unit/build and phone suites with server audits; inspect merged
  release cleartext policy without creating a gated release APK.

## Evidence and limits (source-audit history)

**automated PASS:** existing debug lint/unit/build baseline (unchanged inputs);
release checker pinned = latest. **Source findings:** API/scope audit above.
**device PASS (agent-observed, read-only audit):** authorized USB Pixel 9a, Android 17 /
SDK 37, USB 80%. At the initial audit, implementation/device fixtures were NOT RUN.
Current implementation verification is recorded in HANDOFF and Bug Tracker.

**2026-10-15 implementation — device PASS (agent-observed):** Pixel 9a / Android 17
SDK 37, USB 80%, debug APK 211,310,640 bytes. Focused HTTP class 4/4; final full
suite 122/122 and all 14 server audits PASS. A separate fresh-process restart check
passed 1/1 with no HTTP document arrival. Same-origin normal tabs/reload reuse the
grant; other origin/port and redirected target do not. Private HTTP/WS navigation,
frames, images, scripts, fetch and WebSockets have zero arrivals. Untrusted TLS has
no action. Slow TLS fixtures produce zero anonymous root probes. Warning state and
previous History title regressions PASS (BUG-051). The normal synthetic warning
capture was visually inspected; it is retained only under ignored logs.

**automated PASS:** lint (0 errors, 7 warnings, 2 hints), 62 JVM tests, debug build,
17 Shield fixtures plus 29 Node tests, all 24 engine prefs against the pinned tag,
and replay of all 14 patch scripts reproduces the 10 existing source/config files
byte-for-byte. Merged release manifest keeps cleartext false, no debug network
config; no release APK was generated. Phone profile guards preserved saved tabs,
bookmarks and downloads. No owner-confirmed sensory result is implied. Browser
crash, Back/popup HTTP-specific races and release/R8 HTTP behavior are additional
coverage, not established by the scoped tests above.

Pinned primary sources (downloaded as text only to ignored `logs/https-api/`):

- [GeckoSession.java](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/mobile/android/geckoview/src/main/java/org/mozilla/geckoview/GeckoSession.java)
  — LoadFlags/Loader around lines 2031–2430; error-page API around 4908–4917;
  permission conversion around 7448–7510.
- [WindowGlobalParent.cpp](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/dom/ipc/WindowGlobalParent.cpp)
  — `RecvReloadWithHttpsOnlyException`, lines 1749–1822; session permission
  registration at 1792–1795.
- [nsHTTPSOnlyUtils.cpp](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/dom/security/nsHTTPSOnlyUtils.cpp)
  — subresource/WebSocket triggering-principal handling around 171–178/249–253;
  exact permission check and session allow values at 692–712.
- [StorageController.java](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/mobile/android/geckoview/src/main/java/org/mozilla/geckoview/StorageController.java)
  — context cleanup around 148–171; typed permission API around 270–325.
- [PermissionManager.cpp](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/extensions/permissions/PermissionManager.cpp)
  — `kStripOAPermissions` around 160–180 and `MaybeStripOriginAttributes` around
  4375–4388: this permission bypasses both normal isolation switches.
- [StaticPrefList.yaml](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/modules/libpref/init/StaticPrefList.yaml)
  — background-probe default and timer at 5060–5070; conditional anonymous probe
  creation in `nsHTTPSOnlyUtils.cpp`, around 1186–1283.

Current [NavigationDelegate documentation](https://mozilla.github.io/geckoview/javadoc/mozilla-central/org/mozilla/geckoview/GeckoSession.NavigationDelegate.html#onLoadError(org.mozilla.geckoview.GeckoSession,java.lang.String,org.mozilla.geckoview.WebRequestError))
also describes the error-document method; it is the development branch, so the
pinned source above controls this finding. No undocumented numeric load flags,
reflection, engine fork, cookie copying or temporary global disable is proposed.
