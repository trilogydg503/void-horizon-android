# Check for engine update

2026-10-23, owner request ("check … update … in the void browser menu"). VOID HORIZON
for Android has no Electron; its engine is GeckoView, bundled inside the APK. The app
therefore cannot update the engine in place. It can tell you when Mozilla has published a
newer one, so you know a new VOID HORIZON build is needed.

## Behavior

On the New Tab page (the app's "about" area, under **Licences & notices**):

- **Engine: GeckoView 160.0.20261116130455** (Firefox 160.0.1, debug since 2026-11-19), the version built into this app
  (`BuildConfig.GECKOVIEW_VERSION`, from the version catalog).
- **Check for engine update**: only when tapped, one request for Mozilla's public list
  `https://maven.mozilla.org/maven2/org/mozilla/geckoview/geckoview-arm64-v8a/maven-metadata.xml`.
- Result: **up to date**, **Newer engine available: GeckoView X** (then a link to Mozilla's
  security advisories, opened in this tab only if you tap it), or **could not check**.
  The status is a polite live region for TalkBack.
- Nothing is downloaded, installed or changed. To update: build a new VOID HORIZON with the
  newer engine (the Gecko bump routine in AGENTS.md §10A) and install it over this one.

## Privacy and bounds

- Never automatic: not on startup, idle, a timer, or Shield/list updates.
- Sent through Gecko's own network stack (`GeckoWebExecutor`): anonymous (no cookies),
  no redirects, not cached, `Accept: application/xml`. Mozilla sees your IP address and
  the request; no browsing data, tabs or identifiers are sent.
- Response: HTTP 200 from exactly that URL, at most 256 KiB, read off the main thread
  with a 15 s read timeout; the whole check fails after 20 s. A late answer is ignored.
- Parsing is strict: the document must name `org.mozilla.geckoview` /
  `geckoview-arm64-v8a`; DOCTYPE/ENTITY is refused; only `major.minor.<14-digit build>`
  versions count, compared numerically (Mozilla's list is lexicographic).
- Owner decision recorded in AGENTS.md/CLAUDE.md: `maven.mozilla.org` is user-initiated
  only. It is deliberately **not** in `Watch-UidSockets.ps1`'s default approved list, so
  an untapped request would still show as UNAPPROVED in self-traffic checks.

## Files

`engine/EngineUpdateCheck.kt` (parsing, state, timeout), `engine/BrowserEngine.kt`
(bounded anonymous fetch; debug-only test hook), `ui/EngineUpdateSection.kt`,
`ui/BrowserScreen.kt`, strings, `app/build.gradle.kts` (BuildConfig field). Patches:
`tools/patches/engine-update-check.py`, `-lint.py` (GeckoView's `@FetchFlags` IntDef lacks
`flag = true` although the flags are bits), `-restore.py` (test hook restore).

## Verification (2026-10-23, Pixel 9a / Android 17)

- **automated PASS:** `EngineVersionsTest` 4/4 (numeric ordering, same-major newer build,
  fail-closed documents, version shape); lint 0 errors; debug + test APKs.
- **device PASS (agent-observed):** `EngineUpdateCheckTest` **5/5** with
  `vhRealSites=true`: no request before a tap; up to date; newer + advisories link without
  navigation; null/HTML/garbage → failure; timeout → failure and late answer ignored; one
  real anonymous request to Mozilla parsed. Layout screenshot reviewed (synthetic version).
  Four debug-profile hashes unchanged.
- **device PASS (self-traffic during the real tap):** `Watch-UidSockets.ps1` for the
  debug UID, 200 s, approved list = defaults + `maven.mozilla.org` (passed as a real
  PowerShell array; with `powershell -File`, `-ApprovedHosts a,b` arrives as one string
  and approves nothing, which produced a false alarm on the first attempt):
  `maven.mozilla.org` (CloudFront) and `content-signature-2.cdn.mozilla.net` (Gecko's usual
  check), **0 unapproved**.
- **NOT RUN:** the personal release APK was not rebuilt or re-signed; it gets the feature
  with the next personal build (install over).
