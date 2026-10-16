# Third-party components and licences — VOID HORIZON for Android

Engineering record of what ships in the app and under which licence, checked
2026-10-12 from each package's own metadata; Maven runtime classpath re-checked
2026-10-15 (all 122 modules). Not legal advice. An in-app
licence screen is a Phase 4 (release readiness) item.

## Shipped in the app

| Component | Version | Licence | Where / notes |
| --- | --- | --- | --- |
| GeckoView (`org.mozilla.geckoview:geckoview-arm64-v8a`) | 158.0.20261007201254 | MPL-2.0 | Browser engine, unmodified binary from maven.mozilla.org |
| `@ghostery/adblocker` | 2.20.1 | MPL-2.0 | Horizon Shield filter engine, bundled into `assets/shield/background.js`, unmodified |
| `@ghostery/adblocker-webextension` | 2.20.1 | MPL-2.0 | same bundle |
| `@ghostery/adblocker-webextension-cosmetics` | 2.20.1 | MPL-2.0 | `assets/shield/content.js` |
| `@ghostery/adblocker-content`, `@ghostery/adblocker-extended-selectors` | 2.20.1 | MPL-2.0 | bundled |
| `@ghostery/url-parser` | 1.3.1 | MPL-2.0 | bundled |
| `@remusao/guess-url-type`, `small`, `smaz`, `smaz-compress`, `smaz-decompress`, `trie` | 2.1.0–2.2.0 | MPL-2.0 | bundled |
| `webextension-polyfill` | 0.12.0 | MPL-2.0 | bundled |
| `tldts-experimental`, `tldts-core` | 7.4.18 | MIT | bundled |
| EasyList, EasyPrivacy | version in `tools/shield/lists/SOURCES.json` | GPL-3.0-or-later **or** CC BY-SA 3.0-or-later (dual) | Data inside `assets/shield/engine.bin`. Attribution: "The EasyList authors (https://easylist.to/)" |
| uBlock Origin scriptlets and redirect resources (Ghostery's `resources.json` conversion) | `ghostery/adblocker` commit in `tools/shield/lists/ubo/SOURCES.json` (v2.20.1 release commit) | **GPL-3.0** | Inside `assets/shield/engine.bin`; registered as MAIN-world page scripts on YouTube hosts (BUG-005). Upstream source: https://github.com/gorhill/uBlock. Owner-approved 2026-10-12 |
| uBlock filters — YouTube subset (`filters*.txt`, `quick-fixes.txt`; 39 rules) | same commit | **GPL-3.0** | Generated subset `tools/shield/lists/ubo/youtube-subset.txt` inside `engine.bin`. Upstream: https://github.com/uBlockOrigin/uAssets. Owner-approved 2026-10-12 |
| AndroidX (core, activity, Compose, Material 3) | see `gradle/libs.versions.toml` | Apache-2.0 | |
| Kotlin standard library | 2.4.x | Apache-2.0 | |
| GeckoView's own dependencies (from its POM, not our build file): Media3 (`media3-exoplayer`, `-exoplayer-hls`, `-common`, `-datasource`, `-decoder`, `-extractor`, `-container`, `-database`) | 1.11.1 | Apache-2.0 | Gecko's HLS playback |
| `org.yaml:snakeyaml` | 2.2 | Apache-2.0 | Gecko reads its config YAML |
| Guava (`guava` 33.3.1-android, `failureaccess`, `listenablefuture`), `org.jspecify:jspecify` 1.0.0, `org.jetbrains:annotations`, kotlinx-coroutines | see report | Apache-2.0 | via Media3 / AndroidX |
| **Google Play services client libraries** `play-services-fido` 21.3.1 → `-base` 18.7.2, `-basement` 18.9.0, `-tasks` 18.3.2 | see left | **Android Software Development Kit License (proprietary)** | Pulled by GeckoView for WebAuthn/passkeys. Merged release manifest adds only a non-exported `GoogleApiActivity` and the `com.google.android.gms.version` meta-data: no provider/service/receiver that starts on its own. Calls go to the phone's Play services app over IPC when a page uses WebAuthn |

**Full runtime check (2026-10-15 night):** `releaseRuntimeClasspath` resolves **122** Maven
modules; every POM declares a licence — 116 Apache-2.0, 1 MPL-2.0 (GeckoView), 4 Android SDK
License (Play services above). Reproduce offline from the Gradle cache:

```powershell
.\gradlew.bat :app:dependencies --configuration releaseRuntimeClasspath --console=plain | Set-Content -Encoding utf8 logs\release-deps.txt
python tools\licenses\list_runtime_licenses.py logs\release-deps.txt
```

(Exit 1 lists any module whose POM chain declares no licence. The Compose BOM row is a version
platform, not shipped code.) Startup initializers merged from AndroidX: `EmojiCompatInitializer`,
`ProcessLifecycleInitializer`, `ProfileInstallerInitializer`; whether EmojiCompat asks Play
services for a downloadable emoji font on this phone is **not yet verified** (it would be the
Play services app's traffic, not this app's UID).

## Build-time only (not shipped)

| Component | Version | Licence |
| --- | --- | --- |
| esbuild (+ `@esbuild/win32-x64`) | 0.28.2 | MIT |
| Gradle, Android Gradle Plugin | 9.6.1, 9.4.1 | Apache-2.0 |

## Obligations to carry into Phase 4

- **MPL-2.0** (GeckoView, Ghostery, polyfill): file-level copyleft. We ship
  these files unmodified; the notice must state the MPL-2.0 and where the
  source is available (Mozilla / npm / GitHub). If we ever modify an MPL file,
  that file's source must be offered under MPL-2.0.
- **MIT / Apache-2.0**: include copyright and licence texts in the licence screen.
- **Play services client libraries (proprietary, since GeckoView 158 POM):** redistribution is
  under Google's Android SDK License terms, not an open-source licence. Phase 4 owner questions:
  (1) keep them (WebAuthn/passkeys work through Play services) or try excluding
  `play-services-fido` (WebAuthn would have to be shown as unsupported and the exclusion
  device-tested so no page can crash the app); (2) how this combines with the GPL-3.0 uBO data
  question below. Not legal advice.
- **EasyList / EasyPrivacy**: use under CC BY-SA 3.0 with the attribution
  above; the generated `engine.bin` is a derivative of the lists.
- **GPL-3.0 (since 2026-10-12, owner decision for BUG-005):** uBlock Origin's
  scriptlet/redirect resources and the YouTube subset of uBlock filters ship
  as data in `engine.bin` and run as page scripts. The filter engine itself is
  still Ghostery (MPL-2.0); uBlock Origin core and AdGuard remain unused.
  Carry into Phase 4: the licence screen must name GPL-3.0 for these parts,
  include the GPL-3.0 text, and offer their corresponding source. The exact
  inputs are committed under `tools/shield/lists/ubo/`, and upstream is
  gorhill/uBlock and uBlockOrigin/uAssets. Whether GPL-3.0 data inside the
  extension affects how the whole app is distributed is a release-time
  (Phase 4) question for the owner. This is not legal advice.
