# Horizon Shield filter engine — options for the owner

Status: **Decided 2026-10-12 by the owner: A — Ghostery adblocker
(`@ghostery/adblocker`, MPL-2.0)** with bundled EasyList + EasyPrivacy, no
Ghostery CDN calls, our own updater (delivered 2026-10-14, Shield 0.5.0:
[`FILTER-UPDATES.md`](FILTER-UPDATES.md)). adblock-rust remains the documented
fallback.
Facts checked 2026-10-12 against npm, crates.io and the projects' READMEs.
This is an engineering comparison, **not legal advice**.

## Where the engine runs

Engine = GeckoView. Phase 0 proved that a **built-in WebExtension** using
`webRequest` + `webRequestBlocking` sees every request type we tested,
including redirect hops, WebSockets, service workers and private sessions
(`docs/ARCHITECTURE.md` §5.2). So the filter engine has to run **inside that
extension** (JavaScript or WebAssembly). Calling back into Kotlin for each
request (native messaging) would add an IPC round trip to every request and is
not proposed.

The engine must handle: network rules, exceptions, `$domain`/`$third-party`
options, cosmetic hiding (element hiding, generic and site-specific), and
ideally scriptlets — for EasyList / EasyPrivacy (Balanced) and supported
annoyance lists (Strict).

## Candidates

| | **Ghostery adblocker** (`@ghostery/adblocker` + `-webextension`) | **Brave adblock-rust** (crate `adblock`) | **uBlock Origin core** (`@gorhill/ubo-core`) | **AdGuard** (`@adguard/tsurlfilter` + `tswebextension`) |
| --- | --- | --- | --- | --- |
| Version / last release | 2.20.3 / 2026-10-28 (in use since 2026-12-01) | 0.13.3 / 2026-08-20 | 0.1.30 / **2024-10-07** (npm package stale; engine lives on in the uBO repo) | 6.0.3 / 2026-08-25; 6.0.0 / 2026-09-29 |
| Licence | **MPL-2.0** | **MPL-2.0** | **GPL-3.0-or-later** | **GPL-3.0-only** |
| Same licence family as GeckoView (MPL-2.0) | ✅ | ✅ | ❌ copyleft | ❌ copyleft |
| Language in the extension | TypeScript/JS, runs as-is | Rust → **WASM build we own** (JS bindings `adblock-rs` exist, maintainer status unclear) | JS (+ WASM parts) | TypeScript |
| Filter syntax | "99% of EasyList and uBlock Origin filters" (README) | EasyList + uBO syntax extensions, uBO-compatible scriptlet resources | uBO — the reference | AdGuard + uBO/EasyList |
| WebExtension integration | **Ready-made** (`enableBlockingInBrowser`), Firefox + Chrome | None — we write the webRequest + cosmetic glue | Partial (core only; uBO itself is the integration) | Ready-made (`tswebextension`), large |
| Cosmetic filtering / scriptlets | Yes (`adblocker-content`) | Yes (engine returns selectors/scriptlets; we inject) | Yes (in uBO, not in the core package) | Yes |
| Production use | Ghostery extensions (millions of users) | Brave browser's native blocker | uBlock Origin | AdGuard extensions |
| Runtime dependencies | 7 small (tldts, url-parser, smaz…) | none at runtime (WASM) | none | ~20 (zod, lodash-es, idb…) |
| Network calls built in | **Yes, must avoid:** `fromPrebuilt…()` downloads lists from Ghostery's CDN | No | No | Filter-update helpers; avoidable |

## What each choice means for VOID HORIZON

**Ghostery adblocker (MPL-2.0).** Lowest effort and risk: a maintained,
production engine already shaped like our extension. Licence compatible with
MPL-2.0 GeckoView; file-level copyleft only (modified MPL files stay MPL).
Conditions: never call the `fromPrebuilt…` helpers (they fetch from Ghostery's
CDN); we build the engine from **our own bundled lists** and serialize it at
build time; list updates go through our own reviewed, size-bounded HTTPS
updater. Needs a small JS build step (bundler) for the extension.

**adblock-rust (MPL-2.0).** The strongest engine on paper (Brave's), same
licence family. Cost: we own a Rust → WASM toolchain, the bindings, and all of
the webRequest/cosmetic/scriptlet glue. Good fallback if Ghostery's coverage
or performance fails our fixtures; a bigger project.

**uBlock Origin core (GPL-3.0+).** Reference-quality filtering, but GPL
copyleft would apply to the extension that includes it and possibly raises
questions for the app as distributed together — an owner/legal decision. The
packaged library has not been published since 2024; we would be vendoring
from the uBO repository.

**AdGuard (GPL-3.0-only).** Complete and maintained, but GPL-only and the
heaviest integration. Same copyleft question as uBO.

## Filter lists (separate from the engine)

EasyList and EasyPrivacy are **dual-licensed GPL-3.0+ or CC BY-SA 3.0+**;
attribution: "The EasyList authors (https://easylist.to/)". Bundling them as
data under CC BY-SA with attribution in the app's licence notices is the
usual route. Strict-mode annoyance lists need their own licence check before
they are added.

## Recommendation

**Ghostery adblocker (`@ghostery/adblocker-webextension`), MPL-2.0**, with
bundled EasyList + EasyPrivacy, no Ghostery CDN calls, and our own updater.
Keep adblock-rust as the documented fallback.

## Implementation (2026-10-12)

`tools/shield/` (Node; `npm ci && npm run build && npm test`) parses the bundled
lists (`tools/shield/lists/`, provenance in `SOURCES.json`, refresh with
`update-lists.ps1`) with Ghostery's `FiltersEngine.parse`, serializes the
engine to `app/src/main/assets/shield/engine.bin` (release: EasyList +
EasyPrivacy, 110,181 network + 24,397 cosmetic filters, 5.4 MB) and
`app/src/debug/assets/shield/engine.bin` (plus `lists/debug-fixture-test.txt`),
and bundles `src/background.js` / `src/content.js` with esbuild. Output is
deterministic and committed, so Gradle needs no Node. Our own
`onBeforeRequest` listener (registered synchronously) delegates to
`WebExtensionBlocker.onBeforeRequest`; cosmetics go through Ghostery's
content script → `onRuntimeMessage` → `tabs.insertCSS`. Not loaded: CSP
filters, HTML filtering. (Scriptlets and `$redirect` resources were added in
Shield 0.4.0; see "Scriptlets and YouTube" below.)
`enableBlockingInBrowser` and the `fromPrebuilt…`/`fromLists` helpers are
never called (they would add listeners or download lists).

Later Phase 1 slice on 2026-10-12: Shield 0.3.3 adds a native panel, bounded
request-ID counts, persistent normal-site Off/On, PSL/private-hosting scope,
validated read-only GeckoSession binding and same-origin SPA URL updates.
Decisions wait for both the bundled engine and validated local exceptions.
Normal exceptions do not affect private sessions or Gecko's own protections.
No new runtime downloads; list/engine data remain unchanged. Device/server
evidence and limitations: [`SHIELD-PANEL.md`](SHIELD-PANEL.md).

### Scriptlets and YouTube (Shield 0.4.0, BUG-005, 2026-10-12)

Owner decision: option A — uBlock Origin parts under GPL-3.0 are acceptable.

- **Inputs:** `tools/shield/update-ubo.ps1` fetches `resources.json` (uBO
  scriptlets/redirects in Ghostery's format) from `github.com/ghostery/adblocker`
  at the **v2.20.3 release commit**, the same version as the engine, and, since
  2026-10-31 (owner decision), the uBlock filter files directly from
  `github.com/uBlockOrigin/uAssets` at a pinned commit (`-FiltersCommit`; default
  the current master, printed). Size-bounded, into `tools/shield/lists/ubo/` with
  `SOURCES.json` hashes and both commits. Build time only; the app never
  downloads them.
- **Selection:** `tools/shield/youtube-subset.mjs` resolves uBO `!#if` for
  this app (env_firefox, env_mobile; not mv3/chromium/ubol/html-filtering) and
  keeps only rules whose positive domain or request host is YouTube, with
  shared domain lists narrowed to YouTube. Currently 49 rules; review copy
  `lists/ubo/youtube-subset.txt`. `replace=` and `##^` HTML-filter rules are
  left out (HTML filtering is off here; the engine would store them unused).
  uBO "trusted" scriptlets are included; Ghostery does not gate them, so only
  the bundled first-party uBO lists may supply them.
- **Argument conversion:** uAssets writes scriptlet arguments in uBO syntax
  (quotes, `\,`). Ghostery parses them differently and then runs
  `decodeURIComponent` on each, so `ubo-scriptlets.mjs` splits them exactly like
  uBO's `ArglistParser` and writes each with `encodeURIComponent` — the form
  Ghostery's own mirror uses. Checked on 2026-10-31: of 8,403 uAssets scriptlet
  rules, 8,125 came out byte-identical to the mirror and the rest differed only
  in content uAssets had changed since (no encoding difference). `npm run build`
  refuses a subset that calls a scriptlet `resources.json` lacks, and
  `ubo-scriptlets.test.mjs` checks that every scriptlet injected on a YouTube
  host compiles.
- **Execution:** Ghostery's Firefox path (content script → background →
  `blob:` script) is disabled. YouTube's CSP (allowlist without `blob:`, nonce +
  `strict-dynamic`, Trusted Types) would refuse it, and inline player data would
  win the race. Instead the background asks the engine for each host in
  `engine-info.json` `scriptletHosts` and registers the code with MV2
  `contentScripts.register({ world: "MAIN", runAt: "document_start" })`
  (schema verified in Gecko `FIREFOX_158_0_BUILD2`). Normal browsing uses
  `cookieStoreId: firefox-default` with `excludeMatches` for Off sites; private
  browsing uses `firefox-private` without exclusions. MODE changes re-register
  before replying. A registration failure keeps the previous set and is shown
  as "scriptlets unavailable" in the list label.
- **Proof:** fixture `/scriptlet.html` sends YouTube's three CSPs and reads its
  inline ad fields in the same script; `ScriptletTest` + `verify_scriptlets.py`
  (On, Off, private, back On). Real YouTube: see Bug Tracker BUG-005.
- **Maintenance:** YouTube changes ad delivery often. The in-app updater
  refreshes only EasyList/EasyPrivacy; the uBO subset ships with each build, so
  refresh it with `update-ubo.ps1` (keep the commit at the engine's
  release) and rerun the fixture and real-site checks. `node ubo-freshness.mjs`
  shows the age of the pinned inputs and what a newer Ghostery release would
  change for YouTube.
- **Setting (2026-10-31, YouTube Y2):** "Remove YouTube video ads", on by
  default, decides whether these scriptlets are registered at all. Off leaves
  network and cosmetic rules in place. See [`YOUTUBE-VIDEO-ADS.md`](YOUTUBE-VIDEO-ADS.md).

## Acceptance results (Pixel 9a, Android 17, GeckoView 158, 2026-10-12)

| # | Criterion | Result |
| --- | --- | --- |
| 1 | Phase 0 fixture cases through the real app: cold, subresource redirect, main-frame redirect, WebSocket, service worker, media (`Invoke-AppCase.ps1`, runs `appeng3`–`appeng8`) | device PASS — 0 LEAKs, every allowed request arrived |
| 2 | Real list syntax: ad/analytics URLs blocked, normal resources allowed, `@@` exception wins, WebSocket type (`npm test`, 11 tests) | automated PASS; on device the `@@` exception request arrived (`appeng2`) |
| 3 | Cosmetic hiding of the fixture `.ad-banner` | device PASS — page self-reported `state=hidden` (`appeng2`) |
| 4 | Engine self-traffic: zero new hosts (`Watch-UidSockets.ps1`, fresh launch 60 s) | device PASS — only `content-signature-2.cdn.mozilla.net` (approved) |
| 5 | Cold start → Shield READY; memory | measured — activity 0.60–0.66 s; READY 1.35–1.42 s after process start (3 runs); ~906 MB PSS across 7 app processes with the cold page loaded (vs ~739 MB in the engine-less Gecko spike) |
| 6 | Licence notices | `docs/THIRD-PARTY.md` (in-app screen: Phase 4) |

Finding: with real lists, EasyPrivacy's generic `/pixel.gif?` rule correctly
blocked the fixture's *allowed* control image `/ok/pixel.gif?…`; the control
was renamed `/ok/photo.gif` (`tools/patches/fixture_allowed_image_name.py`).

## Acceptance before it can replace the spike rules (original criteria)

1. All Phase 0 fixture cases still 0 LEAKs, allowed requests arrive
   (cold, iframe, redirect hops, WebSocket, SW, popup, private, startup race).
2. Real EasyList/EasyPrivacy rules block real-world-shaped fixture URLs;
   exceptions (`@@`) and `$third-party`/`$domain` behave.
3. Cosmetic hiding works on the fixture `.ad-banner` element.
4. Engine self-traffic: **zero** new hosts (netstats + MOZ_LOG).
5. Cold-start cost: time from runtime start to Shield READY, and memory, are
   measured on the Pixel 9a and recorded.
6. Licence notices for the engine and lists added.
