# HTTP-only navigation: engine findings and decision

2026-10-15, GeckoView `158.0.20261007201254`; source reviewed at
`FIREFOX_158_0_BUILD2`. **No HTTP exception has been implemented or enabled.**
The current browser still refuses HTTPS-only failures and certificate failures.

## Finding

The queued HANDOFF scope is one exact failed origin/navigation, with no global
HTTPS-only change, no persistence and Shield attached first. The public engine
API reviewed does not implement that scope.

| API | Observed source behavior | Fit |
| --- | --- | --- |
| `GeckoSession.Loader` / `LoadFlags` | No HTTPS-only exemption flag exposed | Cannot request a one-navigation exception |
| Error document `document.reloadWithHttpsOnlyException()` | Registers `https-only-load-insecure` with `LOAD_INSECURE_ALLOW_SESSION` and `EXPIRE_SESSION`, then reloads over HTTP | Origin permission for the engine session, broader than one navigation |
| `ContentPermission` / `StorageController.setPermission` | HTTPS-only permission type is absent from public conversion; unknown types are filtered from permission enumeration | Cannot use our supported site-permission removal path to narrow it |
| Runtime `allowInsecureConnections` | Runtime-wide HTTPS-only control | Too broad; not proposed |
| `contextId` / `clearDataForSessionContext` | Separate session storage context, whole-context cleanup after closing all its sessions; cleanup has no completion result | Possible isolated-tab prototype, with different cookies and lifecycle work; not yet verified |

The permission is tested against the exact principal and its origin attributes,
not a particular GeckoSession/tab ID. Source therefore indicates other tabs in
the same storage/private context can benefit from it for that origin. Normal and
private separation, port boundaries, expiration, redirects and popup behavior
remain **NOT RUN** on the phone; these are not device-verified claims.

The HTTPS-only code also exempts subresources and WebSockets when their triggering
principal has an exception. Horizon Shield would still run, but this action could
not truthfully be labelled "allow just this request".

A second source finding: Gecko's HTTPS timeout helper can send an anonymous HTTP
probe to the origin root before any exception tap. The pinned pref
`dom.security.https_only_mode_send_http_background_request` defaults to true,
with a 2200 ms timer; the app does not override it. This is conditional source
behavior, **not a phone-observed request**. It omits the requested path and uses
anonymous/no-cache flags. To require zero HTTP before consent, disable that helper
explicitly and verify both the slow-HTTPS failure path and normal startup on the
phone. This can make HTTPS failure warnings take longer; no pref changed yet.

## Owner choice

Recommendation: use Gecko's supported **session-scoped origin exception**, with
wording such as **"Allow HTTP for this site until browser restart"**, only after
an explicit warning that the connection is unencrypted and the choice also
applies to that origin in other tabs of the same browsing context. The precise
expiry wording must be verified before shipping, especially for private tabs.
Never offer this action for certificate errors. Keep HTTPS-only globally on,
Shield attached first, and a visible insecure-connection indicator after loading.

This changes the recorded one-navigation scope, so the owner must choose before
dependent implementation. Alternatives: prototype a separate temporary HTTP tab
with isolated cookies and no normal restore/history, or defer the button.
The isolated-tab alternative must prove permission/storage isolation and cleanup;
it is not a verified workaround and cannot silently replace normal browsing.

The gate comes from HANDOFF §7's exact-navigation acceptance criteria and
AGENTS §8/§11's owner-approved scoped-policy requirement. Earlier approval of an
HTTP button remains valid; this decision concerns its broader engine lifetime.

## Verification before shipping either implementation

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

## Evidence and limits

**automated PASS:** existing debug lint/unit/build baseline (unchanged inputs);
release checker pinned = latest. **Source findings:** API/scope audit above.
**device PASS (agent-observed, read-only):** authorized USB Pixel 9a, Android 17 /
SDK 37, USB 80%. **NOT RUN:** exception implementation/device fixtures. No app,
profile, dependency, engine preference, network policy or artwork changed.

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
- [StaticPrefList.yaml](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_158_0_BUILD2/modules/libpref/init/StaticPrefList.yaml)
  — background-probe default and timer at 5060–5070; conditional anonymous probe
  creation in `nsHTTPSOnlyUtils.cpp`, around 1186–1283.

Current [NavigationDelegate documentation](https://mozilla.github.io/geckoview/javadoc/mozilla-central/org/mozilla/geckoview/GeckoSession.NavigationDelegate.html#onLoadError(org.mozilla.geckoview.GeckoSession,java.lang.String,org.mozilla.geckoview.WebRequestError))
also describes the error-document method; it is the development branch, so the
pinned source above controls this finding. No undocumented numeric load flags,
reflection, engine fork, cookie copying or temporary global disable is proposed.
