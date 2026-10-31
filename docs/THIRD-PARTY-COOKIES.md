# Third-party cookies (Slice 9)

Owner decisions, 2026-10-30:

- **Default: Gecko's cookie isolation.** Content embedded from another site gets a
  separate cookie jar for each top-level site you visit, so its cookies cannot follow you
  from site to site. GeckoView 159 already defaulted to this
  (`ContentBlocking.CookieBehavior.ACCEPT_FIRST_PARTY_AND_ISOLATE_OTHERS`, value 5). The app now
  sets it explicitly so a changed GeckoView default cannot silently weaken it.
- **Opt-in: Block all third-party cookies.** A switch in the Horizon Shield panel, off by
  default. When on, Gecko uses `ACCEPT_FIRST_PARTY` (value 1): embedded content from other sites
  gets no cookies and no site storage. Sites you open directly keep their own cookies.
- **One choice for normal and private tabs** (`cookieBehavior` and
  `cookieBehaviorPrivateMode` get the same value). Private tabs additionally use their
  temporary private jar, cleared when the last private tab closes.

The desktop edition has an opt-in "Block third-party cookies (experimental)" switch, off by
default. Its default is weaker: Chromium shares third-party cookies across sites.

## Behaviour

- The switch applies at once to pages loaded afterwards. An open page keeps the cookie rules
  it was loaded with until you reload it (Gecko fixes them per document). No restart.
- The choice is saved locally (`cookie-settings` shared preferences, excluded from backup
  with the rest of the browser state). It is applied when the engine is created, before the
  first navigation.
- It is engine-wide and independent of Horizon Shield's filter lists and of **Off for this
  site**. There are no per-site cookie exceptions.
- Storage-access requests from embedded content (`document.requestStorageAccess`) are still
  refused by the app's site-permission rules. Gecko's own login heuristics can still grant
  storage access in isolation mode. That behaviour is unchanged from before this slice.
- Blocking can break embedded sign-in buttons, comment widgets, captchas and some payment
  checks (for example bank 3-D Secure frames). The panel says so.
- No network request, dependency, permission or manifest change.

## Code

| Part | File |
| --- | --- |
| Policy, stored choice, live update | `app/src/main/java/com/voidhorizon/browser/engine/CookiePolicy.kt` |
| Runtime creation applies it | `BrowserEngine.create` (patch `tools/patches/slice9-third-party-cookies.py`) |
| Shield panel switch | `app/src/main/java/com/voidhorizon/browser/ui/ThirdPartyCookies.kt` |
| Fixture routes | `tools/fixtures/cookie_fixtures.py` (served by `shield_fixture_server.py`) |
| Server audit | `tools/fixtures/verify_third_party_cookies.py` (phone-suite audit `third_party_cookies`) |

## Verification

The fixture server is the evidence. A `localhost:8711` page embeds a frame from
`127.0.0.1:8712` (a different site). The frame response sets or clears a synthetic
`vh3p-<name>` cookie whose name is unique to each run. The server logs only whether that
cookie arrived (`tp_cookie`: empty / 1 / unexpected); it never logs other cookie content.

| Phase | Context | Cookie received |
| --- | --- | --- |
| isolation: set, again, direct, clear, gone | embedded, embedded, top-level, embedded, embedded | empty, **1**, **empty**, 1, empty |
| block: set, again | embedded | empty, **empty** |
| block: first-party set, again, embedded, clear | top-level, top-level, embedded, top-level | empty, **1**, **empty**, 1 |
| private + block: set, again | embedded | empty, empty |
| private + isolation: set, again | embedded | empty, 1 |

- `python tools\fixtures\verify_third_party_cookies.py --since-file <run>\start.txt`
- Host regression: `python -m unittest tools\release\test_third_party_cookies_audit.py`
- JVM: `CookiePolicyTest` (the two Gecko values).
- Phone: `ThirdPartyCookiesTest` (2 tests). It restores the owner's saved choice. Every
  cookie it stores is cleared again; private ones are cleared by closing the private tab.
