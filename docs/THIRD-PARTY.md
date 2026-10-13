# Third-party components and licences — VOID HORIZON for Android

Engineering record of what ships in the app and under which licence, checked
2026-10-12 from each package's own metadata. Not legal advice. An in-app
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
