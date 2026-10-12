# HANDOFF — VOID HORIZON for Android

Live session state for the next agent (Claude Code or Codex). Governing rules:
`CLAUDE.md` (and an Android `AGENTS.md`, if one is ever added). Update this file
at session end and after every milestone; commit it in a docs commit.

## 1. Snapshot

- **Date:** 2026-10-10
- **Branch:** none — Git repository not initialized yet
- **Latest implementation commit:** none
- **Working tree:** not a repository. Files prepared outside Git, ready to be
  copied in at Phase 0:
  - `CLAUDE.md`
  - `HANDOFF.md` (this file)
  - `tools\make_android_icons.py`
  - `tools\patches\icons_crisp_monochrome.py`, `tools\patches\icons_mono_sparkle.py`
    (already applied to the generator; kept for provenance)
  - `app\src\main\res\mipmap-*\…` launcher icons and
    `app\src\main\ic_launcher-playstore.png`

## 2. Device

- **Model / Android version / SDK:** not yet recorded
- **Connection at session end:** NOT RUN — no device check performed yet
- **Last successful install:** none

## 3. What changed

- Wrote `CLAUDE.md`: owner rules, device check protocol, human gates, engine
  spike plan, Shield rules, phases, Bug Tracker / HANDOFF contracts, approval
  gate.
- Generated Android launcher icons from the **same artwork** as the desktop
  `void-horizon.ico` (adaptive background / foreground / monochrome layers,
  legacy square and round mipmaps, 512 px store icon).
- Themed (monochrome) layer reworked via two PY patch scripts: the first
  version tinted into a grey haze; it is now a solid horizon arc with a
  four-point sparkle at the crest.
- **Decision:** engine (WebView vs GeckoView) is deliberately *not* chosen. It
  is decided by the owner after the Phase 0 spike.

## 4. Verification

| Check | Result |
| --- | --- |
| Icon generator runs and writes all 28 files | automated PASS (Linux, Python 3 + Pillow + numpy) |
| Legacy mdpi icon vs desktop `.ico` 48 px frame | automated PASS — max pixel difference 0.0 |
| Adaptive background + foreground under circle / squircle / square masks | visual preview reviewed by Claude — matches desktop art |
| Themed icon (monochrome, tinted, circle mask) | visual preview reviewed by Claude — crisp arc + sparkle |
| Patch scripts idempotent (second run is a no-op) | automated PASS |
| Icons on the phone's home screen / themed icon | NOT RUN — needs a build and owner eyes |
| Gradle build, lint, tests | NOT RUN — no project yet |
| Device check | NOT RUN |

## 5. Bugs

- **Open:** none
- **Next free ID:** `BUG-001` (`Bug Tracker.md` not created yet)
- **Upstream / engine gaps:** to be recorded by the Phase 0 spike

## 6. Blocked on owner

- Confirm the **application ID**. Proposed: `com.voidhorizon.browser`.
- Confirm **minSdk 26** (Android 8.0) or name another minimum.
- Phone plugged in, unlocked, USB debugging authorized for the first device
  check.
- After the spike: **pick the engine** (WebView or GeckoView).

## 7. Next task — Phase 0, Foundation

1. Create the project folder; `git init`; set and verify the local identity.
2. Add `.gitignore` (`build\`, `.gradle\`, `local.properties`, `logs\`,
   keystores, APK/AAB outputs), `README.md`, `Bug Tracker.md`
   (next free ID `BUG-001`), `docs\ARCHITECTURE.md`. Copy in `CLAUDE.md`,
   this file, the icon generator, and the generated icons.
3. Scaffold a Kotlin + Compose + Material 3 single-activity app with the
   verified-current toolchain; manifest points at `@mipmap/ic_launcher` and
   `@mipmap/ic_launcher_round`.
4. Device check → `installDebug` → launch → owner confirms the icon on the
   home screen (and the themed icon on Android 13+).
5. Engine spike: two minimal tab prototypes (WebView, GeckoView). Serve
   multi-origin fixtures on the PC, map with `adb reverse`, and prove on the
   phone that a blocked request on a cold load never reaches the fixture
   server, for top-level, iframe, popup, and private-session cases.
6. Write findings (coverage, gaps, APK size, memory) to
   `docs\ARCHITECTURE.md`; human gate for the engine decision.

**Acceptance:** the app installs and launches on the phone with the VOID
HORIZON icon; the spike evidence is recorded with honest PASS / NOT RUN /
BLOCKED labels; docs are current; local commits made.

## 8. Safety notes

- Never uninstall or clear app data on the phone without a human gate.
- Debug-only network security config for `localhost` fixtures; never in
  release.
- Don't commit device serials, keystores, signing passwords, or logs with
  browsing data.
