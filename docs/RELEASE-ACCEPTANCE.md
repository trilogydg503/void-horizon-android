# Release-candidate phone acceptance harness

**2026-11-05 (BUG-077):** `release_ui_smoke.py` no longer assumes a New Tab. It opens and closes only
its own tab, selecting the original tab again first; steps and rules are in
`tools/release/ui_smoke_flow.py`. Use `--no-fixture-tab` when no acceptance run came first. It closes
the fixture tab only, so the fixture visit stays in History. The output path must be new.

**2026-10-23:** production signed R8 candidate exercised on Pixel 9a / Android 17.
Three startup samples, server-observed release-rule controls, PSS and self-traffic
PASS; see `PERSONAL-APK.md` for the APK identity and exact scope. BUG-062 now refuses
missing measurements/nonzero socket sampler exits; BUG-067 parses both Android
component-name forms. Audio audibility/live-site behavior retain their limits.
`release_ui_smoke.py --adb <resolved-adb> --output logs/ui-new.json` subsequently
closed the harness-owned fixture tab and verified the production offline licence
panel and MPL text using only this app's accessible nodes on the Pixel 9a.

2026-10-19. Implements the "release-specific harness" that [RELEASE-PLAN.md](RELEASE-PLAN.md)
listed as pending. It does **not** create a key or build a release APK; those stay owner gates.
The debug suite cannot certify release: release has no fixture rules, no `run-as`, no
instrumentation and no debug channels, so this harness uses only what a release app allows.

## Pieces

| File | Role |
| --- | --- |
| `tools/release/release_acceptance.py` | Orchestrator, `--mode dry` or `--mode release` |
| `tools/release/release_fixture_server.py` | Loopback fixtures: page `http://localhost:8721/release.html`, third party `http://127.0.0.1:8722`; JSONL log in `logs/release-fixtures/` |
| `tools/release/release_shield_controls.mjs` | Checks every control against a given `engine.bin` with the pinned engine in `tools/shield/node_modules` |
| `tools/spike/Watch-UidSockets.ps1` | Reused unchanged (already release-compatible); gets the selected serial |

**Controls from the real release rules.** Release ships only EasyList/EasyPrivacy/uBO, so
the "blocked" controls use generic EasyPrivacy paths that block everywhere: `/beacon.js`
(script, first- and third-party), `/fbevents.js` (image, WebSocket), `/matomo.js` (fetch,
iframe). Four `/ok/` controls must arrive. Before any phone step the harness extracts
`assets/shield/engine.bin` **from the installed APK** and requires 10/10 agreement, so the
expectations are proven for that exact candidate's bundled baseline. A later in-app list
update could change the live ruleset; the report records the engine hash checked.

**Not testable on loopback:** EasyList contains `@@://127.0.0.1$generichide` and
`@@://localhost/$generichide`, so generic cosmetic hiding never applies to these fixtures
(the release engine returns no generic cosmetic rules for them). Release cosmetics stay an
owner real-site check. Port 8719 stays unused (BUG-061); 8721/8722 are new and refused if busy.

## Modes

**Dry** (`com.voidhorizon.browser.debug`) never launches, navigates, sends input or writes
app data. It checks device selection (exactly one, or `ANDROID_SERIAL`), USB power, own
media not playing, package identity and installed APK signer (pulled into the output and
deleted after hashing), records what release mode would refuse, runs the engine/control
check, starts fixtures plus targeted `adb reverse`, proves the phone → reverse → server
path with a phone-shell `nc` request (no app involved), samples the app's UID sockets only
if the app is not running (the owner's browsing is never inspected), and hashes the four
saved-profile files read-only before and after. Any change fails the run.

**Release** (`com.voidhorizon.browser`) refuses before any ADB call unless given
`--preflight <candidate_preflight.py report>` and `--release-profile-is-test-profile`. On
the phone it requires the installed APK's SHA-256 and signer to equal the preflighted
candidate (non-debug certificate) and a non-debuggable package. It then runs cold starts
(`am start -W` first frame + the app's "Fully drawn" readiness), opens the fixture with a
`VIEW` intent (a new normal tab, as Open with does), audits the server log (one document,
completion marker, every allowed control, **zero** blocked arrivals, no unattributed
requests), samples PSS, and runs the UID-socket check with a relaunch (only approved
Mozilla hosts and easylist.to). The release profile gains fixture tabs/History, hence the
acknowledgement. It never installs: install the approved candidate with `adb install -r`.

Both modes write `acceptance.json` in a new folder under `logs/`, remove only their own
mappings and stop only their own server. Results are agent-observed; the report lists the
owner sensory checks (audio, private media, lock screen/fullscreen, real-site rendering and
cosmetics, TalkBack, icon) as not run. Private-tab, permission, process-death and
offline-licence release scenarios from the plan still need their own steps.

## Commands

```powershell
python tools\release\release_acceptance.py --mode dry --output logs\release-acceptance\dry-NEW
python tools\release\release_acceptance.py --mode release --preflight logs\release-candidate\preflight-NEW.json --release-profile-is-test-profile --output logs\release-acceptance\release-NEW
python -m unittest discover -s tools\release -p "test*.py"
```

Defaults: ADB from PATH or the SDK, `build-tools\36.0.0` apksigner, Android Studio JBR,
`node` on PATH (`--adb`, `--sdk-tools`, `--java`, `--node` override). `--cold-runs`
(default 5) and `--socket-seconds` (default 30) tune the release samples.

## Verification (2026-10-19)

- **automated PASS:** 14 new tests (`test_release_acceptance.py`: device selection,
  serial targeting, package/split/media parsing, debug-only hashing, certificate and
  preflight binding, server-log audit, manifest coverage, refusals before ADB, mapping
  preservation); 112/112 release tooling tests. Controls 10/10 against both the committed
  release and debug `engine.bin`.
- **device PASS (agent-observed, dry):** Pixel 9a / Android 17, debug `0.1.0-debug`
  (211,728,316-byte APK): `DRY_PASS`; would-refuse list = debuggable, Android Debug
  certificate, debug ID; controls 10/10 on the installed engine; phone path probe PASS;
  0 idle endpoints; four profile hashes identical; no mappings/listeners left. Two
  harness defects found on the phone and fixed before commit (toybox `nc` exits at stdin
  EOF; the socket sampler needs `ANDROID_SERIAL`).
- **device PASS (refusals):** release mode without candidate/acknowledgement refused
  before ADB; with them but no release package installed: FAIL "not installed".
- **NOT RUN:** release mode end to end (no approved candidate exists).
