# Bug Tracker — VOID HORIZON for Android

**Next free ID:** `BUG-126`

**Open:** none. BUG-123, BUG-124 and BUG-125 Verified/Closed 2026-12-25. BUG-122 (device tooling) Verified/Closed 2026-12-25. BUG-120 (release tooling) and BUG-121 (test tooling) Verified/Closed 2026-12-21. BUG-119 (backup tooling) Verified/Closed 2026-12-16. BUG-118 (release tooling) Verified/Closed 2026-12-08. BUG-117 (test tooling) Verified/Closed
2026-12-05. BUG-114/115/116 Verified/Closed 2026-12-02
(owner). BUG-115's engine bug stays upstream: Mozilla Bug 2102464 (filed 2026-12-07). Engine/upstream
gaps remain separately documented.

### BUG-125 — A background track sometimes ends without the engine saying so
- Found 2026-12-25 (Claude Code, phone suite); medium (Audio is King: the next video could stall in the background).
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19-debug, GeckoView 162.0.20261218144139. Daily 0.1.19 has the same
  engine and media code.
- Status: **Verified/Closed** 2026-12-25. **Owner-confirmed PASS** (debug, real YouTube): "autoplay working" and "it stays
  paused". Not in daily 0.1.19. Fix commit `2980c2e`. Not caused by BUG-123, see the comparison below.
- Repro: run `YouTubeBackgroundChainTest` several times. About one class run in three fails, in a different test each time,
  always at "track ended → media no longer active" (5 s).
- Expected: when hidden page media ends, Gecko deactivates its media session and the app starts the BUG-105/106 wait for
  the next track.
- Actual: the sound stops, but the app gets only `onPause`; `onDeactivated`/`onStop` do not arrive within 5 s. The log has
  `PAUSED` updates and no `handoff: waiting for next media`; that the engine callback is missing is inferred from this. In passing runs the handoff starts about 25 ms after the
  sound stops.
- Effect: the page's session is not kept active, so its up-next countdown may be throttled (BUG-106). Whether a real
  YouTube playlist stalls is **NOT RUN**. No sound continues and nothing starts on its own.
- Evidence (local `logs/`): full suite `full-share` 296/297; three class reruns 1 failed (`chain-rerun-2`); app source
  without BUG-123 six runs 0 failed (`chain-base-*`); then alternating pairs (`ab-*`) — with BUG-123 **2 of 6** failed,
  without it **3 of 6**. Totals: 4 of 10 with, 3 of 12 without.
- Root cause (engine, read at `FIREFOX_162_0_2_RELEASE`): at a track's end the page process sends paused, silent, stopped.
  `GeckoViewMediaControl` sends the app "stopped" only if the third message has arrived when it handles the first;
  otherwise the app gets `onPause`, and the state does not change again. `onDeactivated` does not follow for a page using
  the Media Session API: `MediaStatusManager` re-checks the active session only on an audible change, and "silent" came
  before "stopped", so `ShouldDeactivateController` stays false. Gecko's fallback timer is 24 hours. That this order caused
  each random failure is inferred from the source and the logs; the forced case below behaves the same way.
- Not new in 162.0.2: the same end-of-track code is in 159.0.1.
- Fix (`tools/patches/BUG-125.py`, tests `BUG-125-tests.py`): a hidden page that pauses itself within 1 s of the known end
  of its media gets the BUG-105 wait. A pause the app asked for (media card, headphones, audio focus) never counts. Log
  line `handoff: end reported as a pause`. No permission, preference or dependency change.
- Limits: live streams and pages without a known position keep the old behavior. A hidden page that deliberately pauses in
  its last second loses its media card after at most 45 s.
- Files: `media/MediaPlayback.kt`, `media/MediaControls.kt`, `tools/fixtures/youtube_chain_fixtures.py`.
- Verification: automated PASS — JVM 194/194, lint, build, host 231/231. Device PASS (agent-observed, Pixel 9a debug) —
  the forced case failed before the fix (`logs/bug125-red`) and passes after; then **12 of 12** class runs, 9/9 each
  (`logs/bug125-fixed-1` to `-12`). In 3 of those runs the engine misreported a natural end (4 times) and the app caught
  every one. Full suite 300/300, 33/33 audits, restart 1/1 (`logs/bug125-full`).
- **Owner-confirmed PASS** 2026-12-25: real YouTube in the background, next video and Pause.

### BUG-124 — Date picker cuts off the last week when the phone is sideways
- Found 2026-12-25 (Claude Code, phone suite run with the Pixel 9a in landscape); low.
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19-debug, GeckoView 162.0.20261218144139.
- Status: **Verified/Closed** 2026-12-25 (device PASS). Not in daily 0.1.19. Older than BUG-123 and unrelated to it.
- Repro: turn the phone sideways, open a page with a date field, tap the field, look at a month with five or more weeks.
- Expected: every day can be tapped, by scrolling if needed.
- Actual: the last week (25–31 October in the test) is hidden behind **Clear / Cancel / OK**.
- Evidence: `PagePromptsTest#dateTimeAndColorPickersReturnExactInputValues` failed twice in landscape
  (`logs/green-prompts`, `logs/date-again`; screenshot `logs/date-picker.png`, local only) and passes upright.
  Text size ruled out.
- Affected: the date dialog in `ui/PagePromptDialog.kt`.
- Root cause: Material's date dialog limits its height to the window, and the calendar inside did not scroll, so in a short
  window its last rows were pushed under the buttons.
- Fix (`tools/patches/BUG-124.py`, tests `BUG-124-tests.py`): the calendar area scrolls; the buttons stay in place.
- Verification: device PASS (agent-observed, Pixel 9a debug) — the new test turns only the app sideways and opens every
  picker. Before the fix 29 October had no visible area (`logs/bug124-red`); after it the class passes 20/20 upright and
  sideways, and the server got the right dates (`logs/bug124-green`). Full suite 301/301,
  33/33 audits, restart 1/1, profile unchanged (`logs/bug124-full`).

### BUG-123 — A page's own Share button does nothing (YouTube)
- Found 2026-12-25 (owner: "you press the share button on youtube and it does nothing"); medium.
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19 and 0.1.19-debug, GeckoView 162.0.20261218144139.
- Status: **Verified/Closed** 2026-12-25. **Owner-confirmed PASS** (debug, shared to a real app): "the share works". Not in
  daily 0.1.19. Fix commit `872ee24`.
- Repro: open a video on m.youtube.com, tap **Share** under the video.
- Expected: Android's share sheet opens with the video's link.
- Actual: nothing happens.
- Root cause: GeckoView offers pages `navigator.share`, but `PagePrompts` did not override `onSharePrompt`. Its default
  returns null, which the engine answers as dismissed, so the page sees a share the user cancelled and shows nothing.
  Web Share was listed as not handled in `docs/PAGE-PROMPTS.md` (BUG-078, 2026-10-28) and never followed up.
- Fix (`tools/patches/BUG-123.py`, tests `BUG-123-tests.py`): `onSharePrompt` opens Android's share sheet with the page's
  text and link. Unsafe links (credentials, non-web schemes, `.onion`/`.i2p`) are refused with a short message; a
  request older than 5 seconds is dropped. The page learns only that its request was handed over.
- Files: `prompts/PagePrompts.kt`, `browser/PageShare.kt`, `ui/PagePromptDialog.kt`, `ui/PageShareButton.kt`.
- Verification: before the fix the fixture page got `AbortError` (test failed, `logs/red-share`). After it: automated
  PASS — JVM 193/193, lint 0 errors; device PASS (agent-observed, Pixel 9a debug) — 4 new phone tests and their server
  audits, and on real YouTube **Share** opened Android's sheet with the video's `youtu.be` link. Nothing was sent.
  Full suite: first run 296/297 (BUG-125), rerun 297/297, 33/33 audits, restart 1/1 (`logs/full-share-2`).
- Limit: the link is not cleaned; YouTube's own link carries a `si=` identifier. **Tools → Share → Copy clean link**
  gives one without it.

### BUG-122 — Device tools broke, or could reach the wrong phone, with two phones plugged in
- Found 2026-12-25 (owner: "I have both pixel 9a and pixel 10 plugged in. So fix the tools"); medium (tooling; no app
  change). Nothing was installed on the wrong phone.
- Device/build: Pixel 9a and Pixel 10, both Android 17 / SDK 37, USB, at the same time.
- Status: **Verified/Closed** 2026-12-25 (device PASS with both connected).
- Repro: plug in both phones; run `run_phone_suite.py`, `Invoke-YouTubeCanary.ps1`, `Show-MediaSession.ps1` or
  `watch_media_handoff.py`.
- Expected: debug and canary tools use the Pixel 9a; daily-app tools use the phone you name.
- Actual: some tools refused ("exactly one phone"), some failed in adb ("more than one device"), and the rest needed a
  serial copied by hand. `gradlew installDebug` and the connected tests without `ANDROID_SERIAL` use **every** connected
  phone, so the debug app could have been installed on the Pixel 10.
- Root cause: each tool chose its phone in its own way, all written when one phone was plugged in.
- Fix (`tools/patches/BUG-122.py`): one picker, `tools/device/phone.py`, chooses by model name. Test packages only ever
  go to `TEST_PHONE` (Pixel 9a), even if `ANDROID_SERIAL` names another phone. Every adb call names its serial. A Gradle
  guard refuses install, uninstall and connected-test tasks until `ANDROID_SERIAL` is set.
- Verification: automated PASS — host **231/231** (7 new; the two source checks failed before the patch), canary tools
  24/24, performance safety 25/25; the Gradle guard proven with print-only tasks. Device PASS (agent-observed) with both
  phones connected — debug tools read the Pixel 9a, daily-app tools asked for a choice and then read the Pixel 10, and
  debug tools refused while the Pixel 10 was selected. Fix commit `846227f`.

### BUG-121 — YouTube Layer 1 reported lost coverage when EasyList improved a hiding rule
- Found 2026-12-21 when the canary refreshed the list cache (EasyList 202612220135); low (test tooling; ads stayed
  hidden, no app change). `npm test` passed earlier the same day on the older cached lists, then failed 111/112.
- Device/build: PC check; the canary ran on Pixel 9a / Android 17 / SDK 37, GeckoView 162.0.20261218144139.
- Status: **Verified/Closed** 2026-12-21 (automated PASS; live canary on the same lists 5/5).
- Repro: `Update-ListCache.ps1`, then `npm test` in `tools\shield`.
- Expected: a rule replaced by an equal or stronger one for the same slot is not reported as lost.
- Actual: `FAIL hide-rich-item-ad-slot: lost coverage`.
- Root cause: EasyList commit `e006d4e4e9c8` (2026-12-17, #26575) replaced
  `m.youtube.com##ytm-rich-item-renderer > ad-slot-renderer` with
  `m.youtube.com##ytm-rich-item-renderer:has(> ad-slot-renderer)`, which hides the whole grid item instead of leaving
  an empty spot. The check compared the old selector text only.
- Fix (`tools/patches/BUG-121.py`): a hide case may name one exact `replacement` line. It counts only when it is in
  the named list and the engine applies it, is printed as a note, and never satisfies the bundled set.
- Verification: automated PASS — `npm test` **113/113** (cached 34/34 with the note, bundled 34/34); the new test
  proves that removing both rules still fails and that the bundled set still needs the recorded rule.
- Note: the app's bundled EasyList (202612011647) keeps the old rule; the app gets the new one by its list update.

### BUG-120 — Release preflight refused every commit after INSTALL.md was added
- Found 2026-12-21 by the 0.1.19 release gate; low (release tooling only; no app change, nothing shipped wrongly).
- Device/build: none (PC tooling); candidate `Void-Horizon-0.1.19-arm64.apk`, source `c8c967f`.
- Status: **Verified/Closed** 2026-12-21 (tooling defect, no phone behavior).
- Repro: run `candidate_preflight.py` with `--ref` at any commit since `ffa2cd7`.
- Expected: `PREFLIGHT_PASS_DEVICE_NOT_RUN` for a good candidate.
- Actual: `FAIL candidate preflight: Unreviewed project root path`, no report written.
- Root cause: `ROOT_FILES` in `tools/release/source_bundle.py` lists the reviewed root files, and `INSTALL.md`
  (added 2026-12-16 in `ffa2cd7`, after the 0.1.18 preflight) was never added. No test compared that list with the
  repository's real tracked files.
- Fix (`tools/patches/BUG-120.py`): `INSTALL.md` read (how-to only, no secrets or serials) and added to the list; new
  host test `test_every_tracked_project_path_is_reviewed` runs the same check on every tracked path.
- Verification: automated PASS — patch applied twice (second run changes nothing), host **224/224**, and the same
  preflight command on the same APK and commit now reports `PREFLIGHT_PASS_DEVICE_NOT_RUN`.

### BUG-119 — Signing-key backup test step never asked for the password and always failed
- Found 2026-12-16 by the owner on the first real run of `tools\backup\Backup-SigningKeys.ps1`: "its only letting
  me enter the pw one time and goes straight to the error"; low (backup tooling; the script deleted the new
  archive as designed, so nothing was lost or left half-done, and the keys and the backup folder were untouched).
- Device/build: none (PC tooling); Windows PowerShell 5.1 console, 7-Zip 25.01, commit `894dd41`.
- Status: **Verified/Closed** 2026-12-16 (owner run, fix `ff66976`).
- Repro: run the script, type a password at 7-Zip's create prompt.
- Expected: a second password prompt for the test, then `SIGNING KEYS BACKED UP`.
- Actual: no test prompt; `Cannot open encrypted archive. Wrong password?`, `Test failed (exit 2)`, archive deleted.
- Root cause: `7z t -p` with no value means an **empty** password; only `7z a` treats a bare `-p` as "ask". Also,
  `7z a -p` asks only once (no confirm prompt), so the script's "asks twice when creating" text was wrong.
  Reproduced with a dummy archive in the scratchpad: `t -p` fails without asking; `t` without `-p` asks and passes
  with the right password.
- Fix (`tools/patches/backup-keys-test-prompt.py`): the test call drops `-p`, so 7-Zip asks, and that entry is
  the typo check for the single create prompt. The help text, the on-screen text and the README wording are corrected.
- Verification: patch applied twice (the second run changes nothing); script parses; dummy archive check as above.
  Real-key run 2026-12-16 by the owner: 7-Zip asked at create and again at test, `Everything is Ok` (3 files,
  7,045 bytes), `SIGNING KEYS BACKED UP`. Afterwards Claude Code checked: the archive's SHA-256 matches its
  RESTORE.txt line, and a wrong password exits 2 without listing names.

### BUG-118 — Notices generator accepted an Android-only Gecko tag that the app's licence test rejects
- Found 2026-12-08 by the full phone suite on the GeckoView 162.0 bump (`logs/gecko162-full`: 293 tests, 1
  failure); low (release tooling; the shipped link would have worked, but the in-app contract and release gate
  failed). Exposed by the first GeckoView release whose POM revision carries only `FIREFOX-ANDROID_…` tags.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 162.0.20261204170453, commit `5e1260a`.
- Status: **Verified/Closed** 2026-12-08 (device PASS).
- Repro: `python tools\licenses\make_notices.py logs\release-deps.txt --gecko-tag FIREFOX-ANDROID_162_0_BUILD2`,
  build, run `LicencesTest#noticesNameEveryShippedLicenceWithItsText`.
- Expected: the generator only writes a GeckoView source the app accepts (`FIREFOX_…` tag or exact revision).
- Actual: it wrote `…/tree/FIREFOX-ANDROID_162_0_BUILD2/…`; the test failed "Gecko source must identify an
  upstream tag or exact revision" 20 minutes into the suite.
- Root cause: `make_notices.py` formatted `--gecko-tag` into the URL without the test's pattern check.
- Fix (`tools/patches/BUG-118.py`): the generator refuses any value other than `FIREFOX_[A-Za-z0-9_]+` or a
  40-character revision, before writing, and says to pass the exact revision. GeckoView 162.0's notices cite git
  `28eab01ab96ba4885f9f693a946bf027b7d15658` (= `FIREFOX-ANDROID_162_0_BUILD2`; `api.txt`, changelog,
  `build.gradle` and `version.txt` 162.0 identical at both refs).
- Verification: automated PASS — the Android tag is refused (exit 1), the revision writes, `--check` current, host
  223/223. device PASS — full `run_phone_suite.py --output logs\gecko162-full-2` on `737fd9e`: **293/293** (incl.
  `LicencesTest`), 33/33 audits, profile unchanged; daily 0.1.17 ships these notices. (The first run's runner had
  been stopped by Claude Code for low PC memory; the debug profile was checked unchanged against its `before.json`.)
- Fixing commit(s): `737fd9e` (branch `claude/gecko-162`).

### BUG-117 — PrintSelectionTest failed whenever an older print job was left in Android's spooler
- Found 2026-12-05 by `PrintSelectionTest` (5/5 failed twice in a row) after the owner's own Print check in the
  debug app; low (test tooling only, no app change). Introduced with the test in `3491092`.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161.0.1, branch `claude/print-selection`.
- Status: **Verified/Closed** 2026-12-05 (device PASS).
- Repro: leave one "VOID HORIZON selected text" job in the print spooler in state CREATED (`adb shell dumpsys
  print` shows `state=1`; here one created 10:26 phone time, with no print dialog on screen), then run the class.
- Expected: the tests ignore jobs they did not create.
- Actual: every test failed: the "exactly one open job" waits never held, and the cleanup pressed Back three
  times with no dialog in front, closing the app's own activity ("Activity has been destroyed already").
- Root cause: the test counted every job with the app's label and pressed Back on the count alone.
- Fix (`tools/patches/print-selection-test-jobs.py`, `print-selection-test-jobs-nullable.py`): jobs present
  before each test are ignored; Back only while one of this test's jobs is open and the app has lost focus;
  the spooler is read through the app context.
- Verification: device PASS — `PrintSelectionTest` 5/5 (`logs/print-private-fixed`) with the old job still in
  the spooler; afterwards only that old job remains, launcher in front, debug profile unchanged.
- Note: the leftover job is held by Android's print spooler, not the app; the agent did not remove it. When the
  spooler drops such never-printed jobs (for example after a phone restart) was not verified.
- Fixing commit(s): `beed352` (with the private-tab Print change); in daily 0.1.16 source `77e3a48`.

### BUG-116 — A refused pop-up could stay open as an empty tab
- Found 2026-12-01 by the full phone suite (`PrivateWindowRefusalTest#privateBlankWindowTurnedIntoAnAdLeavesNothingBehind`
  failed only after other classes; alone and as a class it passed); medium (a pop-up ad that Shield refused
  after the window opened left an empty tab in front of the page). Introduced with BUG-113 (0.1.14).
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161, Horizon Shield 0.7.0/0.7.1.
- Status: **Verified/Closed** 2026-12-02. **Owner-confirmed PASS** in the debug app (private tab with app links
  and pop-ups, normal browsing with Shield 0.7.1): "Everything checks out and working well".
- Repro: create a second `TabManager` on the app's engine (as `PrivateTabsTest` and `SessionRestoreTest` do),
  then on `popup-case.html?case=blank` tap the button.
- Expected: the blank window opens, Shield refuses the ad it is sent to, and the empty tab closes.
- Actual: the empty tab stays (`page-opened=true before-first-page=true`); the log shows Shield's
  `WebExtension:CloseTab` arriving 7 ms after the ad's PageStart, so the request was made and went elsewhere.
- Root cause: `TabManager.init` set the app-wide `engine.protection.closePopupTab`, so the last-created
  `TabManager` owned it; the request looked for the session among that manager's tabs and found nothing.
  In the shipped app only one `TabManager` exists, so this was test-reachable; the fix removes the trap.
- Fix (`tools/patches/BUG-116-popup-close-owner.py`): only `VoidHorizonApp.tabs()` (the app's own manager)
  registers `closeRefusedPopup`.
- Verification: device PASS — new `PrivateWindowRefusalTest#aSecondTabManagerDoesNotTakeOverClosingRefusedPopups`
  failed before the fix (`logs\bug116-before`, local) and passed after; the class 7/7 (`logs\bug116-after`).
- Fixing commit: `a905e80`.

### BUG-115 — A refused new window in a private tab keeps the private session alive
- Found 2026-12-01 by the full phone suite while fixing BUG-113 (`PrivateTabsTest` failed 3/7 only after
  `PopupRulesTest`; alone 7/7); **high** (privacy: cookies and storage of private tabs survive closing the last
  private tab, until the app process ends).
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161.0.20261118180411.
- Status: **Verified/Closed** 2026-12-02 (app workaround; owner-confirmed PASS in the debug app: "Everything
  checks out and working well"; device PASS for every path below; the engine bug
  stays upstream: draft report `docs/UPSTREAM-BUG-115.md`, for the owner to file).
- Repro (temporary probe class, not committed; `logs\probe-*`, local only): in a private tab, set a cookie and
  storage on `localhost:8711/private/storage.html`, then on `popup-case.html` tap a button whose window the
  app refuses; close every private tab; open a new private tab and read the same key.
- Expected: `cookie=empty storage=empty`. Actual: `cookie=secret storage=secret`, also after waiting 5 s.
- Probe results: no tap PASS; allowed pop-up opened and closed PASS; pop-up opened, ad refused inside it by
  Shield and the tab closed PASS; window refused in `onNewSession` (completed with null) **FAIL**; window
  refused in `onLoadRequest` (`window.open('')`, BUG-114 path) **FAIL**.
- Root cause (engine, not proven in Gecko source): when the app refuses a page's new window,
  `GeckoViewNavigation.createContentWindowInFrame` returns null without cancelling the pending
  `openWindowInfo` (its sibling `createContentWindow` cancels it), and Gecko never sees the private
  context end. Upstream: **Mozilla Bug 2102464**, filed by the owner 2026-12-07 (text in
  `docs/UPSTREAM-BUG-115.md`). Keep the workaround until a fixed GeckoView is verified on the phone. 2026-12-07: reproduced again on 161.0.20261130185826 (161.0.1) for a screen
  recording with a control run (local `logs\bug115-video2\`, temporary demo build, nothing committed).
- Workaround for Horizon Shield's pop-up rules (`tools/patches/BUG-113-popup-private.py`): private tabs skip the
  pre-check; the window opens as a tab, Shield refuses its first navigation and closes it.
  `PopupRulesTest#privateTabsKeepPopupRulesAndLeaveNothingBehind` checks a fresh private tab is empty
  afterwards; server audit: the ad never arrives.
- Fix for the older refusals (`tools/patches/BUG-115-private-refusals.py`, new `RefusedWindow.kt`): a private
  tab never refuses a page's window. For an external scheme (`intent:`, `market:` …), and for `.onion`/`.i2p`
  while Shield is active, `onNewSession` returns a hidden private throwaway session that denies every load and
  window and closes once its load stopped or failed (at most 3 s); the opener shows the usual notice. An empty
  address opens as `about:blank` (BUG-114). Defense in depth: Shield 0.7.1 also cancels `.onion`/`.i2p` in a
  fresh page-opened tab (`separateNetworkTarget`). Normal tabs keep refusing outright.
- Verification: device PASS — `PrivateWindowRefusalTest` (intent, onion, i2p, blank-then-ad, a pop-up redirected
  to `.i2p` refused inside the pop-up, normal tabs unchanged): a fresh private tab reads
  `cookie=empty storage=empty`; audit `verify_private_refusals.py` PASS. Observed, not proven: the throwaway's
  first request never reached Shield and no load error was logged, so the `.onion`/`.i2p` name was not fetched;
  DNS itself cannot be watched on the phone.
- Residuals (documented, not fixed): while Shield is not yet active, a private `.onion`/`.i2p` window is still
  refused (the leak path) so the name never reaches a network without Shield; a private `ws:`/unparsable
  address refused by the private-transport rule; the private tab limit (32 tabs) refuses further windows.
- Fixing commits: `a905e80` (app), `0013347` (Shield 0.7.1 assets with the separate-network cancel).

### BUG-114 — A page's blank pop-up (`window.open('')`) is always refused
- Found 2026-12-01 by `PopupRulesTest` on the phone while fixing BUG-113; low (sites that open an empty
  window and fill in its address later, some sign-in and payment flows, get no window). Pre-existing.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161, Horizon Shield 0.7.0.
- Status: **Verified/Closed** 2026-12-02. **Owner-confirmed PASS** in the debug app: "Everything checks out and
  working well".
- Repro: on `popup-case.html?case=blank` (tools/fixtures/popup_fixtures.py), tap the button.
- Expected (desktop, Firefox): a new blank window that the page can then send to an address.
- Actual: `window.open('')` returns null; no tab opens (`logs\popup-phone-3`, local only).
- Evidence: Gecko asks `onLoadRequest` with an empty address for the new window. `NavigationPolicy.decide("")`
  finds no scheme and returns `DenyExternalScheme("unknown")`, so the load is denied before `onNewSession`.
  That code path also sets an "external scheme" notice on the opener tab (not device-observed).
- Root cause: `NavigationPolicy` treats an empty address as an unknown external scheme.
- Fix (`tools/patches/BUG-115-private-refusals.py`): `BrowserTab` treats an empty new-window address as
  `about:blank` in `onLoadRequest` and `onNewSession`. Horizon Shield still judges the tab's later navigation
  (BUG-113): an ad sent there is refused and the empty tab closes.
- Verification: device PASS — `PopupRulesTest` blank case (window opens, ad refused, back to one tab; server:
  `/popup-ad/` never arrived) and `PrivateWindowRefusalTest#privateBlankWindowTurnedIntoAnAdLeavesNothingBehind`.
- Fixing commit: `a905e80`.

### BUG-113 — `$popup` filter rules are dropped (desktop BUG-141 parity)
- Found 2026-12-01 while porting desktop BUG-141/142/143; medium (pop-up and pop-under ads that EasyList and
  uBlock filters name with `$popup` still open).
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161, Horizon Shield 0.6.0 → 0.7.0.
- Status: **Verified/Closed** 2026-12-01. **Owner-confirmed PASS** on daily 0.1.14 (tabs and bookmarks,
  Appearance, usual sites incl. pop-ups and new-tab links, background playback): "All a pass".
- Root cause: the Ghostery engine does not support the `$popup` option and drops those rules when it parses
  a list (2,765 in EasyList, 108 in uBlock filters); nothing else in Shield decided whether a new window may open.
- Fix (patch scripts `tools/patches/BUG-113-popup-rules.py`, `BUG-113-popup-app.py`, `BUG-113-popup-fixtures.py`,
  `BUG-113-popup-release.py`; new `tools/shield/src/popup-filters.js`, reviewed port of desktop `popup-filters.ts`):
  - The lists' `$popup` rules become a second, network-only engine per Shield set (rewritten as `$subdocument`,
    so `third-party` and `domain=` keep their meaning against the opener page). Bundled as `popup*.txt` beside each
    engine (SHA-256 in `engine-info.json`); the update worker rebuilds them from downloaded lists and stores them
    with the update record (each list keeps at least half of its bundled pop-up rules, or the update is refused).
  - `onNewSession`: with Shield active, the app asks Shield (`POPUP`) before any tab exists; a match (or no answer
    in 3 s) completes with null, which GeckoView treats as denied. Off for the opener's site allows them. A
    refused pop-up counts on the opener page. Private tabs skip this pre-check (BUG-115): their pop-ups are
    refused by the in-tab check below, so a refused private pop-up appears briefly as a tab.
  - Inside a fresh page-opened tab, Shield also judges the first navigation and its redirect hops against the
    opener (`originUrl`); a match is cancelled and Shield asks the app to close the tab (`tabs.remove` →
    `SessionTabDelegate.onCloseTab`), which `TabManager` does only for a page-opened tab before its first page.
- Verification so far: automated PASS (`npm test` 111/111 incl. `popup-filters.test.mjs` 8 new with the real
  bundled EasyList; lint 0 errors; JVM 182/182). Device PASS: `PopupRulesTest` 4/4 (`logs\popup-phone-4`):
  `window.open` and `target=_blank` to the fixture ad server refused before a tab exists (window.open returns
  null); an allowed pop-up whose first hop redirects to the ad is closed (`BLOCK type=popup` in logcat); an
  ordinary pop-up opens; Off for the opener's site lets the ad open; private tab refuses it. Server audit
  `verify_popup_rules.py`: 0 requests to the refused ad URLs. After the BUG-115 workaround:
  `PopupRulesTest` 4/4 again (`logs\popup-phone-5`) with the private check (ad refused inside the pop-up, tab
  closed, a fresh private tab empty) and the audit PASS. Full phone suite `logs\popup-full-2`: **281/281,
  32/32 audits (incl. `popup_rules`), restart 1/1**, debug profile unchanged.
- Fixing commit: `9e2a02a` (release-audit threshold follow-up in `ab90d45`). In daily 0.1.14.

### BUG-112 — Another list could hide a damaged EasyList update
- Found 2026-12-01 by `FilterUpdateTest` (`nocanary-209901010003`) on the phone while adding uBlock filters;
  high for list updates (a download with EasyList's Google ad rules removed was applied). Never shipped.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161, Shield 0.6.0 work in progress.
- Status: **Verified/Closed** 2026-12-01 (device evidence below).
- Expected: the fixture list without its canary rules is refused (`FAILED`, reason `canary`).
- Actual: `expected:<FAILED> but was:<UPDATED>` (`logs\shield-filterupdatetest`, local only).
- Root cause: update canaries were only checked on the combined engine. uBlock filters blocks
  `adsbygoogle.js` with its own `redirect=` rule, so the EasyList canary still passed.
- Fix (patch script `tools/patches/shield-list-canaries.py`): each list must block its own canaries by itself,
  in a network-only engine parsed from that list (`listCanaryFailures` in `src/list-update.js`), in the
  update worker after the rule-count checks and in `build.mjs`. The combined engine still has to pass every
  canary. New Node test builds a gutted EasyList with uBlock filters and shows the combined check accepts it
  while the per-list check refuses it.
- Fixing commit: `5cd348a`.
- Verification: automated PASS (`npm test` 104/104); device PASS: `FilterUpdateTest` 8/8 on the phone
  (`logs\shield3-filterupdatetest`), including `nocanary` (refused) and `truncated` (still `too-few-rules`).

### BUG-111 — Shield lacked uBlock filters; list scriptlets only ran on YouTube; `#?#` rules were dropped
- Found 2026-12-01 by the owner's request to bring the desktop's newer Horizon Shield (desktop BUG-142/143) to
  Android; medium (ads and anti-adblock walls that uBlock Origin handles stayed on many sites).
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app, GeckoView 161, Horizon Shield 0.5.1 → 0.6.0.
- Status: **Verified/Closed** 2026-12-01. **Owner-confirmed PASS** on daily 0.1.14 (usual sites, background
  playback): "All a pass".
- Root cause: (1) only uBlock's YouTube subset was bundled. (2) Scriptlets were registered statically for a
  fixed host list, so a list's `example.com##+js(…)` never ran elsewhere. (3) Ghostery rejects `#?#` lines,
  so procedural rules (`:has-text()`) in EasyList and uBlock filters were lost. (4) uBlock `!#if` blocks were
  not resolved. Also hardened: Ghostery pastes scriptlet arguments into a template literal without escaping
  the backtick, so every list scriptlet argument is now percent-encoded (`toGhosteryScriptlet`) and can never
  become code; `trusted-` scriptlets only come from uBlock's own list.
- Affected files: `tools/shield/src/list-text.js` (new), `build.mjs`, `src/background.js`, `src/updates.js`,
  `src/update-worker.js`, `src/list-update.js`, `update-lists.ps1`, `lists/SOURCES.json`,
  `lists/ublock-filters.txt` (new), tests; app assets under `app/src/{main,debug}/assets/shield/`;
  `tools/release/audit_release.py`, `tools/spike/Watch-UidSockets.ps1`, `tools/licenses/make_notices.py`,
  `notices.json`; phone tests `SiteScriptletTest` (new), `EngineStartupTest`, `ListSelectionTest`.
- Fix (patch scripts `tools/patches/shield-ublock-filters.py`, `shield-ublock-filters-app.py`,
  `shield-procedural-fixture.py`):
  - uBlock filters (uAssets `filters.min.txt`, GPL-3.0) is in every Balanced/Strict set and updated in the app
    from `ublockorigin.github.io` (new approved host, owner request). Its version is its `! Last modified:`.
  - One list recipe (`list-text-1`) for the build and the updater: `!#if` resolved for Firefox on Android,
    `#?#` → extended `##`, `##^` and `$replace=` dropped, uBlock filters' own YouTube rules removed (YouTube
    keeps the reviewed subset and the Remove YouTube video ads switch).
  - Site scriptlets: at each main-frame request the background registers that host's scriptlets
    (`MAIN` world, document start, per cookie store, at most 64 hosts, LRU), skipping YouTube, the static
    hosts and Off sites; private registrations go when the last private page closes.
  - YouTube regression attribution is judged on the EasyList family plus the YouTube subset, as desktop does;
    the shipped engine still has to block every case.
- Fixing commit: `5cd348a`.
- Verification so far: automated PASS (`npm test` 104/104, lint 0 errors, JVM 182/182); device PASS:
  `SiteScriptletTest` 2/2 (scriptlet: first visit ran, Off missing, back on ran, private ran; procedural
  `:has-text()` rule: only the sponsored card hidden, shown again with Off, hidden again when back on;
  `logs\shield4-sitescriptlet`), `ScriptletTest` 2/2,
  `EngineStartupTest` 2/2, `ListSelectionTest` 4/4, `StrictModeTest` 4/4, `FilterUpdateTest` 8/8; full phone
  suite 277/277 with 31/31 audits (`list_selection` re-evaluated on the same run's log after its download
  plans gained `ublock-filters.txt`) and restart 1/1. YouTube canary 5/5 PASS (2026-12-01 10:30, `e388435`,
  rerun after a first attempt was stopped for low PC memory). NOT RUN: fresh-profile self-traffic watch.
  Pending: owner check on real sites.

### BUG-110 — Router and other local-network pages never load (engine error 195)
- Found 2026-11-30 by the owner's request to bring desktop BUG-136 (home router login) to Android; high
  (no device on the home network is reachable). Affects the daily release 0.1.13 and debug alike.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug app on GeckoView 161.0.20261118180411, targetSdk 37.
  Router: the owner's home router at `192.168.88.1` (HTTP only; port 443 refused).
- Status: **Verified/Closed** 2026-12-01 in debug. **Owner-confirmed PASS** on the real router: "we are good on
  the router log in now!", with a screenshot of the home router login page at `http://192.168.88.1/`, "Not secure ·
  HTTP connection is not encrypted", Horizon Shield on · Strict. The daily release 0.1.13 does not have the
  fix until it is rebuilt.
- Repro: type `192.168.88.1` (opens `https://192.168.88.1/`), or open `http://192.168.88.1/`.
- Expected (Brave, desktop VOID HORIZON 0.1.14+): the router's login page, over HTTP after an explicit choice.
- Actual: a blank page for about 40 s, then "This page couldn't load (engine error 195)" with only
  Retry/Dismiss, for both schemes (`logs\router-https-before-2.png`, `logs\router-http-before-2.png`, local only).
- Evidence: 195 is `WebRequestError.ERROR_LOCAL_NETWORK_ACCESS_DENIED` (GeckoView 161 API). From the PC the
  router answers on 80 and refuses 443. The phone defines `android.permission.ACCESS_LOCAL_NETWORK`
  (dangerous, group NEARBY_DEVICES); the app does not request it. Android documentation: local network
  protection is enforced from Android 17 for apps targeting 37, and blocked TCP connections typically time
  out. Gecko's own LNA exempts top-level navigations (`network.lna.allow_top_level_navigation` true in
  `FIREFOX_161_0_BUILD1`).
- Root cause (two layers): (1) Android 17 local network protection blocks all of the app's traffic to
  local addresses until the user grants Nearby devices / `ACCESS_LOCAL_NETWORK`; the app never asks.
  (2) Same as desktop BUG-136: a typed bare address opens as HTTPS, and nothing offers HTTP when an
  HTTP-only local device refuses TLS (the existing HTTP warning only handles `ERROR_HTTPS_ONLY`).
- Affected files: `AndroidManifest.xml`, new `browser/LocalNetwork.kt`, `browser/LoadFailure.kt`,
  `browser/BrowserTab.kt`, `ui/BrowserScreen.kt`, `res/values/strings.xml`; tests `LocalNetworkTest` (new),
  `LoadFailureTest`, `LoadErrorTest`, `FoundationLaunchTest`; `tools/release/audit_release.py`.
- Fix (patch script `tools/patches/BUG-110-local-network.py`; replay: already applied, no writes):
  - The manifest declares `ACCESS_LOCAL_NETWORK` (Android 17 runtime permission, Nearby devices); it is
    added to the reviewed permission sets of `FoundationLaunchTest` and the release audit. Nothing asks at
    startup: error 195 becomes `LoadFailure.LOCAL_NETWORK`, and when Android 17+ has not granted access the
    notice explains it and offers **Allow**. Only that tap opens Android's prompt (`CaptureRuntime`, like
    camera/location); once granted, the failed address loads again. A refusal changes the notice to the
    Settings path. With access granted, a 195 is reported as an engine block. Gecko's own LNA permission
    (pages reaching local devices) stays denied as before.
  - `LocalNetwork.httpFallback()` (desktop BUG-136 rules): only a failed top-level `https:` load to a local
    host (RFC 1918, 127/8, 169.254/16, `::1`, `fc00::/7`, `fe80::/10`, single-label names, `localhost`,
    `.local`, `.lan`, `.home`, `.home.arpa`, `.internal`, `.localdomain`) with a no-TLS error (refused, reset,
    timeout, interrupt, `ERROR_SECURITY_SSL`). Certificate errors, public sites, `http:` and private tabs get
    no offer. The notice shows **Open over HTTP**; the tab loads its own stored address. A failed HTTP
    attempt ends with the plain error. Once visited, history completes `http://192.168.88.1/` directly.
- Verification 2026-11-30/12-01: **automated PASS** lint 0 errors (no new warnings), 175/175 JVM (6 new).
  **device PASS (agent-observed)** via `run_phone_suite.py --class-name`: `LoadErrorTest` 2/2 (new: refused
  local HTTPS offers HTTP once, HTTP failure ends plain), `FoundationLaunchTest` 3/3, profile unchanged
  both times (`logs\bug110-*`). On the real router the debug app showed the Allow notice after about 40 s
  (`logs\router-after-1.png`, local only). **Owner-confirmed PASS**: the router login page over HTTP in the debug
  app (owner screenshot above). Afterwards `dumpsys package` showed `ACCESS_LOCAL_NETWORK: granted=true`
  with `USER_SET` for the debug app, and the debug app in front. Whether a login was completed was not
  stated.
- Limit: before access is granted, the first attempt waits for Android's TCP timeout (about 40 s) before the
  notice appears; Android gives the app no earlier signal for a blocked connection.
- Fixing commit: `29288bc`.

### BUG-109 — Mobile `m.` sites are never suggested or completed (`you` finds nothing for m.youtube.com)
- Found 2026-11-26 by the owner, on the first real try of inline completion (debug, branch
  `claude/inline-autocomplete` at `1e47b42`); medium. Also affects the Slice 5 suggestion rows.
- Device/build: Pixel 9a / Android 17 / SDK 37, Gboard; debug on GeckoView 161.0.20261118180411.
- Status: **Verified/Closed** 2026-11-26. **Owner-confirmed PASS** with Gboard in the debug app: "works!!"
- Repro: on a profile whose YouTube visits are all `https://m.youtube.com/…`, tap the address bar and type
  `you`.
- Expected (Brave): `youtube.com` is filled in and offered; Go opens `m.youtube.com`.
- Actual: no completion and no suggestion row (owner screenshot, local only:
  `Screenshot_20261126-171423.png`).
- Evidence: the debug profile, read-only, host names counted only: 177 history entries and 2 bookmarks on
  `m.youtube.com`, none on `www.youtube.com`.
- Root cause: `AddressSuggestions.rank` (and `InlineAutocomplete.forms`) skipped only a leading `www.`;
  Brave/Chromium also treat the mobile `m.` as trivial. The phone tests used `localhost` only.
- Affected files: `browser/AddressSuggestions.kt`, `browser/InlineAutocomplete.kt`.
- Fix (patch script `tools/patches/BUG-109-mobile-prefix.py`): new `AddressSuggestions.trimTrivial` drops
  a leading `www.` or `m.` for matching when what remains is still a domain (`m.com` stays as it is). Rows
  and the completion use it; the row still shows the real host and Go opens the saved address. New JVM
  cases in `AddressSuggestionsTest` and `InlineAutocompleteTest`.
- Verification 2026-11-26: **automated PASS** lint 0 errors, 169/169 JVM (2 new). **device PASS
  (agent-observed)**: `InlineAutocompletePhoneTest` 3/3 + audit, `AddressSuggestionPhoneTest` 2/2 + audit,
  profile unchanged (`logs\bug109-*`). On the owner's debug profile, `you` typed with `adb shell input
  text` (key events, not Gboard taps) shows `youtube.com` with `tube.com` highlighted and `m.youtube.com`
  rows (`logs\bug109-after.png`, local only). Owner's Gboard retry: "works!!" (owner-confirmed PASS).
- Fixing commit: `d9ecac3`.

### BUG-108 — An interrupted phone run's fixture visits fail the next run's HTTP warning checks
- Found 2026-11-19, Claude Code, in the GeckoView 160.0.1 debug gate; low, test tooling only. No app
  behavior is involved and no owner data is at risk.
- Device/build: Pixel 9a / Android 17 / SDK 37, debug on the 160.0.1 bump (GeckoView
  160.0.20261116130455), working tree on top of `ae5cb26`.
- Status: **Verified/Closed** 2026-11-19 (device evidence below). Fixing commit: `9e7a20d`.
- Repro: let a full `run_phone_suite.py` run die after `HttpExceptionTest` has run (here the USB cable
  dropped at 18:07, 142 tests in, `logs/gecko160.0.1-phone-full`). Its end-of-run
  `FixtureHistoryCleanup.removeTestVisits(started)` never runs, so the real visits the test makes
  after granting an exception (`one.vh-http.invalid/page?run=httpnormal`,
  `restart.vh-http.invalid/page?run=httprestartprepare`) stay in the debug history. Next full run
  (`logs/gecko160.0.1-phone-full2`): 263/265.
- Expected: a test checks only what its own run did; an earlier run's leftovers cannot fail it.
- Actual: `HttpExceptionTest#normalScopeAndPrivateIsolation` (line 121) and `#restartScope` (line 189)
  fail with "warning recorded as a real visit". `warning()` asserts that *no* history entry
  contains `run=<id>`, with fixed run IDs and no time limit. The same run's cleanup also removes
  older leftovers that its visits refreshed, so the runner's profile check reports
  `history.json` changed.
- Root cause: fixed run IDs plus an unscoped history assertion; the interrupted-run recovery that
  exists for session, bookmarks and other settings (BUG-028/053/091) does not cover history.
- Workaround used (2026-11-19): removed exactly the test-host entries visited since the interrupted
  run's start (the cleanup it never ran), from the debug app's `history.json` only. The result's
  SHA-256 equals the pre-run hash (`79915eae…`), so it is an exact restore; the replaced file is
  kept in ignored `logs/gecko160.0.1/history-raw.json`. Bookmarks restored with
  `resolve_bookmark_guard.py --choice restore`, session by one completed focused run.
- Seen again 2026-11-19 19:00: a third run (`logs/gecko160.0.1-phone-full3`) stopped at 18:47 when the PC ran
  low on memory. Same recovery in the `engine-update-release-gate` worktree: bookmarks restored
  (`logs/run4-bookmark-resolve`), history cleaned by the same rule (test hosts `localhost`, `*.invalid` and
  `example.com` from `PrivateHttpUpgradeTest`, visited since that run's start; 144 entries removed), and
  the session restored by a focused `HistoryStoreTest` run (`logs/run4-session-restore`). All four files
  then equalled their hashes from before run 1. The next full run (`logs/run4-phone-full`) passed 265/265,
  30/30 audits, restart 1/1, profile unchanged.
- Fix (patch scripts `tools/patches/BUG-108-interrupted-run-history.py`, `BUG-108-missing-profile-file.py`):
  - `HttpExceptionTest.warning()` counts only entries with `lastVisited` at or after its own `submit`. A new
    visit to an old entry refreshes `lastVisited`, so a real recording is still caught.
  - New `InterruptedRunMarker` (`no_backup/vh-run-started.txt`): `FixtureHistoryCleanup` keeps a killed run's
    earlier start, so the next completed run's cleanup also removes that run's test-only visits. The marker is
    deleted only after every restore. New `InterruptedRunMarkerTest` (3 cases, synthetic files).
  - `run_phone_suite.py` refuses a normal run while `vh-owner-*` or `vh-run-started.txt` files remain, before
    touching the phone further. `--recover` runs one profile-independent class (`HistoryStoreTest` by
    default, or `--class-name`), lets the guards restore the files, reports `RECOVERED`, and fails if any
    recovery file remains. A file a killed run left set aside is hashed as `missing` instead of crashing.
- Verification:
  - **automated PASS:** host 220/220, including 6 new runner cases; lint 0 errors.
  - **device PASS (agent-observed)**, Pixel 9a / Android 17 / SDK 37, debug 0.1.11-debug on 160.0.1:
    focused `InterruptedRunMarkerTest` 3/3 and `HttpExceptionTest` 4/4, profile unchanged
    (`logs/bug108-marker`, `bug108-http1`).
  - Real interruption: `HttpExceptionTest` was force-stopped about 58 s in, after its `run=httpnormal`
    visit (`logs/bug108-killed`). This left all seven recovery files, `bookmarks.json` set aside, and
    session and history changed.
  - A normal run then refused at once, naming the files (`logs/bug108-refuse`, empty).
  - `--recover --class-name com.voidhorizon.browser.HttpExceptionTest` (`logs/bug108-recover`): **4/4 with the
    stale visit present** (the case that failed before), status RECOVERED. All four files equal their
    hashes from before the interruption, and no recovery file remains. No manual step was needed.
  - Full suite `logs/bug108-full`: **268/268, 30/30 audits, restart 1/1**, profile unchanged.
- Affected files: `app/src/androidTest/java/com/voidhorizon/browser/HttpExceptionTest.kt`,
  `FixtureHistoryCleanup.kt`, `InterruptedRunMarker.kt` (new), `InterruptedRunMarkerTest.kt` (new),
  `tools/release/run_phone_suite.py`, `tools/release/test_phone_suite_results.py`.

### BUG-107 — Save-as time limit can miss when its timer lands 1 ms early
- Found 2026-11-04, Claude Code, in the 0.1.9 release gate; low, intermittent. Present since Slice 10b.
- Device/build: Pixel 9a / Android 17 / SDK 37, debug at `ca3985f`, GeckoView 159.0.20261102144711.
  No owner report. Not seen outside the test.
- Status: Verified/Closed (2026-11-04, full debug gate).
- Repro: `SaveAsDownloadsTest#pickerTimeLimitDropsTheDownloadAndALateAnswerLeavesNoDocument` failed
  once in `logs/release-0.1.9-phone-full` (263/264) and passed alone. Reliable repro:
  `bug107TheLimitFiresWhenItsTimerLandsAMillisecondEarly` (7 ms limit, 150 rounds).
- Expected: the choice closes at the 5-minute limit and its response is released.
- Actual: the choice stays open with the response held, and new downloads are refused, until the
  picker answers or the process ends. An overdue answer still expires correctly.
- Root cause: the delay runs on `uptimeMillis` and the limit on `elapsedRealtime`, and the two round
  separately. A temporary probe measured 89 of 2000 timers (4.5%) firing before `elapsedRealtime`
  reached the delay (`logs/release-0.1.9-timer-probe`, probe not committed). The timer then did
  nothing and was never re-armed. The original failure's own logs had overflowed, so this is the
  demonstrated mechanism for that run rather than a direct observation of it.
- Fix: `download/DownloadController.kt` uses one timer that re-arms for the time left
  (`SaveAsGate.remainingMs`). Starting a new choice removes any stale timer. No other timer in
  the app checks a separate clock this way (`elapsedRealtime` and `postDelayed` uses reviewed).
- Verification: red `logs/bug107-before`, failed after 3.7 s; green `logs/bug107-after`, 150 rounds and
  7/7 class tests, profile unchanged, device PASS (agent-observed). JVM test added. Full gate
  `logs/release-0.1.9-full2`: 265/265, 30/30 audits, restart 1/1, profile unchanged.
- Fixing commit: `a2a7c85`.

### BUG-106 — YouTube's next video is slow or stalls in the background while the page waits
- 2026-11-05: owner-confirmed PASS on release 0.1.9, screen off: "Videos play fine and switch to the next video quickly".
- Found 2026-11-04, owner comparison on battery: background next video 30–35 s in VOID HORIZON,
  15–18 s in Brave; both equal on screen. Medium, then high: one build showed a full stall.
- Device/build: Pixel 9a / Android 17 / SDK 37; debug on `392e019`, GeckoView 159.0.20261102144711.
  Daily 0.1.8/9 does not have the BUG-105 handoff at all.
- Status: Verified/Closed (2026-11-04, debug). Owner-confirmed on real YouTube, locked, on USB
  power with a temporary timing probe, then on battery on the clean build ("Yes played fast on the
  battery!"). In daily 0.1.9/10; not yet owner-tested on that release build.
- Repro: play a YouTube video with autoplay on, lock the phone, let it end, time the next video.
- Expected: about the site's 10 s countdown plus loading, as on screen.
- Actual: tick gaps of 2–3 s and 37 s of silent timers (`logs/bug106-live2`, temporary probe), so
  the next video took 30–35 s, or never started before the 45 s handoff expired.
- Root cause: when a hidden page's media ends, its media controller stops keeping the page awake.
  Gecko then budget-throttles its timers and can suspend the inactive page
  (`dom.timeout.enable_budget_timer_throttling`, `dom.suspend_inactive.enabled`,
  `BrowsingContext::InactiveForSuspend`, read at the FIREFOX_159_0_1_RELEASE tag). YouTube's
  countdown is a 1 s `setInterval`, so it ran slowly or stopped. Brave's lower time is an owner
  stopwatch figure; how Brave does it was not examined.
- Wrong turn, kept for the record: `setPriorityHint(HIGH)` was tried first and was removed
  unmerged. Owner: first video played, then "the spinner on the lockscreen kept spinning until it
  timed out". It changes process priority, not the page's timers.
- Fix: `media/MediaPlayback.kt` calls `setActive(true)` on the waiting page's session for the
  handoff only, and `setActive(false)` when it ends; GeckoView reactivates the shown session when
  its surface returns. Chosen over turning the two prefs off, which would let every hidden tab run
  timers with a standing battery cost. No pref, permission or dependency change.
- Trade-off: during the wait of up to 45 s a non-YouTube page can see itself as visible, and hidden
  again when the wait ends. YouTube's own script already hides visibility changes from the page.
- Verification, heavy-page fixture (`--heavy`, page burns CPU on timers between tracks), device
  PASS (agent-observed): before, `logs/bug106-heavy-before`, largest tick gap 19.3 s, next track
  79.6 s after the end and only after return, service expired. After, `logs/bug106-heavy-after`
  and clean build `logs/bug106-final-heavy`: largest gap 1.0 s, next track 10.3 s after the end
  while hidden, 32/32 samples with the service, adj 200, 0 frozen, profile unchanged.
- Owner-confirmed PASS (real YouTube, locked by hand, USB power, probe build, `logs/bug106-live3`):
  "All played fast! on par with Brave now." Same run, device PASS (agent-observed): 4 runs with
  ticks 1.0 s apart, next video playing about 12.4, 12.1, 12.3 and 12.5 s after the end, handoffs
  logged 11.0–11.2 s. One return mid-wait: rendering live again and the handoff released; owner saw
  the countdown continue at 7 s.
- Unexplained, not examined: run 3 of that log has more countdown ticks after a 25 s gap, up to
  45.7 s after the end, although the next video was already playing at 12.3 s.
- Clean build regressions (no probe, same source as `9173a43`): chain 6/6, media 5/5 and
  YouTube-controls audit, `--long` 32/32 with track 2 hidden, all device PASS (agent-observed),
  profile unchanged; 154 JVM, Shield 95 Node, lint 0 errors automated PASS.
- Affected file: `app/src/main/java/com/voidhorizon/browser/media/MediaPlayback.kt`.
- Fixing commit: `9173a43` (tooling `5928ec1`).

### BUG-105 — YouTube next-video countdown stalls in the background
- 2026-11-05: owner-confirmed PASS on release 0.1.9, screen off (same report as BUG-106).
- Found 2026-11-04, owner report and two screenshots; high, background media continuity.
- Device/build: Pixel 9a / Android 17 / SDK 37; daily 0.1.8/9, GeckoView
  159.0.20261102144711. Screenshot shows the mobile YouTube up-next countdown.
- Status: Verified/Closed (2026-11-04, debug). Owner-confirmed on real YouTube, locked, on USB
  power and on battery, on debug. In daily 0.1.9/10; not yet owner-tested on that release build.
  The slow wait that remained is BUG-106.
- Owner-confirmed PASS (2026-11-04, debug `392e019`, USB power): owner locked the phone by hand,
  next video played ("Yes, it played"). Device PASS (agent-observed, `logs/bug105-live1`, read-only
  watcher + wake-lock history): handoff 17:35:24–17:35:59 ended with the next media while
  `locked: true`; a second, unlocked background handoff 17:36:41–17:37:10; both logged the service
  up throughout. What looks like an explicit Stop at 17:37:35 started no handoff (no wake lock
  acquired): app adj 915 at once, frozen 17 s later, supporting the cause below.
- Owner-confirmed PASS (same build, unplugged): "Yes on battery too"; logged wait 32.8 s,
  17:42:20–17:42:53. The watcher's `frozen` flag in the earlier run meant "any process"; it is now
  patched to name them.
- Answered question: handoffs took about 29–35 s rather than the 10 s countdown because of hidden
  page timers, not video load (about 2 s). See BUG-106.
- Root cause (Claude Code, 2026-11-04, supersedes the idle-guard explanation below as the main
  cause): the media foreground service stopped when the video ended. Two consequences, both
  measured with `logs/bug105-long-before2`: (1) the app then had only Android's previous-app
  protection (adj 700 for about 60 s), then went cached (adj 900) and every process froze about
  10 s later (`freeze_debounce_timeout` 10000 on this phone). (2) The next track's service start
  was refused from the background (`ForegroundServiceStartNotAllowedException`, logged
  repeatedly, uidState LAST), so it had no protection: track 2 was playing at adj 900 when all
  processes froze at +71 s. YouTube's countdown is a 1 s `setInterval` from `countDownSecs`
  (default 10), so an owner report of it stopping on the last second fits a freeze about 10 s after
  the end, if locking removes the previous-app window. That last step is an inference until
  the owner's locked-phone run. Earlier fixtures could not see this: instrumentation is exempt
  from the start restriction, and the host check ended within the previous-app window.
- Fix: `media/MediaPlayback.kt` handoff. Hidden media that ends by itself keeps the service,
  audio focus and a timed partial wake lock for at most 45 s (`HANDOFF_MS`); the card shows
  buffering with Stop. New page media takes over the same service. Expiry, returning to the app
  or closing the tab release it. Stop, Pause, unplugged headphones or lost audio focus end the
  wait and pause the page's next track if it starts while hidden. No new permission (WAKE_LOCK
  was already merged and allowlisted). Nothing starts playback; the site still decides.
- Fix verification: `logs/bug105-long-after` host-driven device PASS: 32/32 hidden samples with
  the service, app adj 200, 0 frozen, track 2 hidden, no refused start, profile unchanged.
  Baseline for the same check: service gone at +2 s, adj 700 then 900, all frozen at +71 s.
  Chain 6/6 (`logs/bug105-handoff-focused`, adds Stop in handoff, return in handoff, expiry);
  media 5/5 + YouTube-controls audit PASS; 154 JVM, Shield 95 Node, lint 0 errors.
- Fixing commit: `392e019`.
- Repro: start a YouTube video with autoplay enabled, background/lock the phone, let
  the video finish. Media card disappears; reopening VOID HORIZON resumes the
  countdown and the next video plays.
- Expected: the site's chosen next video continues after its countdown while hidden.
- Actual: countdown waits for the app to become visible. Screenshots supplied by
  owner remain private; no video titles or account details copied into this entry.
- Investigation: plain animation and interval countdowns passed in the background
  and with screen off, including a host-driven run without instrumentation. A native
  service grace period was considered but never applied. Current mobile YouTube's
  bundle has an independent 30-minute inactivity guard that pauses its interval
  countdown. This is a plausible cause, not yet confirmed for the owner's live stall.
- Candidate: `tools/patches/BUG-105-youtube-idle-handoff.py` refreshes that site's own
  guard once at a genuine natural end of an observed playing hidden finite video.
  No Play/click, timer polling, permission or native-media change. Autoplay Off and
  Cancel stay site-owned. See `docs/YOUTUBE-BACKGROUND.md` for limits and source.
- Negative control: installed baseline, accelerated independent-idle fixture,
  `logs/bug105-idle-before/result.json`: `playing1`, `idle`, `ended1`, no hidden next
  track. All four protected profile hashes unchanged. This models the guard;
  it is not a live YouTube reproduction or a real 30-minute acceptance run.
- Candidate verification: `logs/bug105-focused` 3/3 device PASS (agent-observed):
  ordinary background chain, accelerated independent-idle handoff, explicit Stop.
  `logs/bug105-idle-after` host-driven background PASS: idle → activity → countdown
  → `playing2` while hidden, without instrumentation; all four profile hashes match.
  Lint/debug/test APK + 153 JVM tests PASS; Shield 17 engine + 95 Node checks PASS.
  Existing media regressions 5/5 + server-observed YouTube-controls audit PASS;
  profile unchanged after each batch. Candidate implementation commit: `3ef9776`.
  Live owner acceptance remains open; the candidate has not been signed/released.
- Safety: preserve site autoplay choice and explicit Pause/Stop/tab-close behavior;
  no broad autoplay permission change, stream extraction or battery-setting change.

### BUG-104 — App update that changes Shield's composition leaves old bundled lists active until the next period
- Found 2026-11-03, Claude Code, while checking the first launch of personal 0.1.8; medium,
  protection freshness. Rules stay active and the panel states the source truthfully, but they
  are the older rules.
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159.0.20261102144711, release 0.1.8/9
  (`325f1f0`) installed over 0.1.7/8. Predates this build: the logic is older than 0.1.8.
- Status: Verified/Closed (2026-11-03, canary-package update test + debug full gate). The fix reaches
  the owner's daily app in 0.1.9/10; 0.1.8 itself had the defect.
- Fixing commit: `913c484`.
- Repro: have an automatic or manual check complete, then within one update period (4 days for
  EasyList) install a build whose uBO subset or engine composition changed. Open the Shield panel.
- Expected: the app promptly replaces the old bundled lists with current ones.
- Actual: panel showed `EasyList · 202610121919`, `EasyPrivacy · 202610121919`, "Bundled with this
  app build", "Last check Nov 1, 7:14 AM: newer lists installed". No `List update` log line in the
  first run. Without a manual check, the next automatic one was due about Nov 5.
- Root cause: `recordProblem` (`tools/shield/src/list-update.js`) rightly rejects the stored download
  on a composition change, but `FilterUpdateRules.due` (`shield/FilterUpdates.kt`) uses the newer of
  the last completed check and the lists' time, so the recent check suppresses a new one.
- Fix: `tools/patches/BUG-104-check-after-app-update.py`: a completed check older than the package's
  `lastUpdateTime` no longer defers the next one, so a first launch checks if the active lists are at
  least one period old. No new stored data for this part; a later check defers as before.
- That first patch had its own regression, found before commit: after an app update with fresh lists,
  "Use previous lists" made the older lists look due and a restart replaced the owner's choice
  (`logs/bug104/useprevious-without-guard.txt`, RESULT FAIL). `BUG-104-keep-previous-choice.py` stores
  when that choice was made; a choice made since the last app update keeps the normal schedule.
- Verification: `tools\canary\Test-ListFallbackAfterUpdate.ps1` on the canary package, device PASS
  (agent-observed). RuleChange without the fix reproduces it (`before-fix.txt`: Nov 3 lists →
  `202610121919`, no check); with the fix `rulechange-fixed.txt`: `outcome=updated` on first launch,
  current lists, no repeat on restart. UsePrevious `useprevious-fixed.txt`: choice holds across a
  restart, no check. JVM 153 (`FilterUpdateRulesTest` 7 new); `logs/bug104-phone-full` **258/258, 30/30
  audits, restart 1/1 + audit**, profile unchanged. Not exercised on a signed release build.
- Owner's phone: panel **Check for updates** tapped 2026-11-03 10:05, `List update outcome=updated`;
  EasyList, EasyPrivacy and Fanboy's Annoyance now `202611031750` (device PASS, agent-observed).
- Related observation, cause not established: one `Failed to open storage.local backend after the
  extension was already shutdown (horizon-shield@…)` Gecko console error 0.74 s after that first
  launch started, 0.23 s before `Shield active`. Shield then worked and the update applied. Not
  found in the retained logs searched, which were mostly filtered, so it cannot be called new or old.
- Evidence: `logs/personal-release/first-launch-0.1.8.txt`; panel text read from a UI dump, no page text.

### BUG-103 — Gecko pref check reads the base release's source for a dot-release GeckoView
- Found 2026-11-03, Claude Code, GeckoView 159.0.1 bump; medium, bump-routine tooling.
  No shipped behaviour changed; a pref renamed in a dot release could have passed unnoticed.
- Device/build: host only; GeckoView 159.0.20261102144711 (Firefox 159.0.1).
- Status: Verified/Closed (2026-11-03; host-only tool, new regression tests and real tags).
- Fixing commit: `eed5abe`.
- Repro: pin 159.0.20261102144711, run `python tools\gecko\check_gecko_prefs.py`. GeckoView's
  version string has no dot-release part, so `derive_ref` chose `FIREFOX_159_0_BUILD1` and
  reported a pass against the wrong source. The 158.0.2 bump's check took the same path.
- Expected: check the release actually pinned, or refuse.
- Root cause: `derive_ref` only enumerated `FIREFOX_<major>_<minor>_BUILDn`.
- Fix: `tools/patches/BUG-103-prefs-check-dot-release-ref.py`. Without `--ref`, the check
  refuses once a desktop or Android-only dot-release tag exists, and a network failure is not
  read as "no dot release". AGENTS.md/CLAUDE.md step 4 say to map the POM revision and pass `--ref`.
- Verification: `tools/release/test_gecko_prefs_ref.py` 4/4; on the real tags the unforced
  check refuses, `--ref FIREFOX_159_0_1_BUILD1` reports 26/26. Real pref evidence for 159.0.1:
  all six `defined_in` files are byte-identical to the 159.0 tag.

### BUG-102 — Accessibility assertion rereads live clipped geometry across layout changes
- Found 2026-11-01, Codex, full Slice 12 gate; low, test synchronization.
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, debug `e77904c`.
- Status: Verified/Closed (2026-11-01, focused + final full phone gate).
- Fixing commit: `15556e9`.
- Repro: `logs/slice12-full` 256/258; regular/bold Find assertion fails while its
  message reports 271.61905dp, above the unchanged 240dp threshold. The message and
  condition independently read a live node's clipped bounds off the UI thread.
- Expected: one coherent UI-thread measurement, with measured width distinguished
  from clipping during Find focus/IME/scroll transitions. No narrow product field proven.
- Fix preparation: capture measured and visible widths once on UI thread; retain the
  180dp address / 240dp Find limits. Focused class + audit, then full gate required.
- `BUG-101-102-accessibility-snapshots.py`: one measured-width snapshot, visible bounds
  retained for diagnostics. Geometry fixtures check measured width; full UI reflow/IME
  coverage remains separate. `logs/slice12-accessibility` **8/8 + audit PASS**, profile unchanged.
- Final `logs/slice12-final`: **258/258, 30/30 audits, restart 1/1 + audit PASS**;
  all four protected profile files unchanged and page-display preferences restored.

### BUG-101 — Accessibility fixture replaces content before Activity/root readiness
- Found 2026-11-01, Codex, full Slice 12 gate; low, test readiness; cause not fully established.
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, debug `e77904c`.
- Status: Verified/Closed (2026-11-01, focused + final full phone gate).
- Fixing commit: `15556e9`.
- Repro: first short-window case in `logs/slice12-full` times out waiting for the
  replacement fixture root. Other accessibility cases and all seven new Slice 12 cases
  execute; protected profile unchanged. Audits/restart correctly not run after failure.
- Expected: render only while Activity is resumed/attached; require the exact replacement
  generation so an old fixture cannot satisfy readiness. Existing BUG-045 proves paused
  Activities do not register Compose roots. This does not establish a product layout cause.
- Plan: explicit lifecycle precondition, unique fixture root, bounded diagnostic capture;
  include the new display control in narrow-window reachability and rerun unchanged limits.
- `BUG-101-102-accessibility-snapshots.py`: explicit resumed/attached precondition,
  generation-specific root readiness and bounded failure diagnostics. Focused **8/8 +
  audit PASS**, including the delayed-resume regression and new button's 48dp target.
  Original timeout trigger remains partly unattributed; no product layout fix claimed.
- Final **258/258, 30/30 audits, restart 1/1 + audit PASS**, protected profile unchanged.

### BUG-100 — Nontext pixel test nests Compose synchronization on the UI thread
- Found 2026-11-01, Codex, Slice 12 verification; low, test helper.
- Status: Verified/Closed (2026-11-01, focused + final full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, debug Slice 12 tree.
- Fixing commit: `e77904c`.
- Repro: `logs/slice12-focused-fixed` 3/4, profile unchanged. The new marker-height
  helper resolves GeckoView through runOnIdle inside another runOnIdle, which Compose
  correctly rejects. Text-only mode, private scaling, zoom/reset and media otherwise PASS.
- Fix: resolve the visible view before the UI capture block. Keep the nontext pixel
  assertion and strict audit; rerun the full focused class.
- `BUG-100-display-pixel-capture.py`; final focused `logs/slice12-focused-final`
  **4/4 + server audit PASS**, profile unchanged. Final **258/258, 30/30 audits,
  restart 1/1 + audit PASS**, protected profile unchanged.

### BUG-099 — Native text-size factor follows full-page zoom instead of text-only scaling
- Found 2026-11-01, Codex, Slice 12 development; medium, page-display semantics.
- Status: Verified/Closed (2026-11-01, focused + final full phone gate).
- Fixing commit: `e77904c`.
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, uncommitted Slice 12.
- Repro: set native fontSizeFactor 2, load the controlled 20px text fixture. Runtime
  reports 2 but DOM height stays 20; text-size assertions fail in normal/private modes.
- Cause: Firefox 159 `LookAndFeel::SystemZoomSettings` routes TextScaleFactor through
  `browser.display.os-zoom-behavior`, whose default 1 means full-page zoom. Value 2
  selects text zoom. The Java API's historical description alone was insufficient.
- Expected: fixed text percentages scale text, preserving nontext page dimensions.
- Fix preparation: pin the supported text-only mode in engine-prefs.json with its
  defining StaticPrefList.yaml; verify the pinned source, then rerun actual phone evidence.
- Applied `BUG-099-native-text-zoom-mode.py`; 26/26 prefs verified at Firefox 159.
  Focused normal/private reports now 40px at 200%; final focused **4/4 + audit PASS**,
  including unchanged nontext pixel height at 150%. Final **258/258, 30/30 audits,
  restart 1/1 + audit PASS**, protected profile unchanged.

### BUG-098 — New display tests dereference a temporary blank title during reload
- Found 2026-11-01, Codex, Slice 12 focused batch; low, test tooling.
- Status: Verified/Closed (2026-11-01, focused + final full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, debug Slice 12 tree.
- Fixing commit: `e77904c`.
- Repro: `logs/slice12-focused` 1/4, profile unchanged. Text and zoom reload waits throw
  NullPointerException while the engine replaces the previous acknowledged fixture title.
- Expected: bounded waits tolerate the intermediate document state and require the new
  acknowledged dimensions. No product navigation failure was established.
- Fix: nullable title-derived geometry during waits, keeping final assertions
  and server evidence strict. Zoom already reached 2.33x; playback case passed.
- `BUG-098-display-reload-waits.py`; final focused **4/4 + audit PASS**, protected
  profile unchanged. Final **258/258, 30/30 audits, restart 1/1 + audit PASS**.

### BUG-097 — PDF attachment stalls with an "unknown external app" notice
- Found 2026-10-31, Codex, Slice 11; medium, PDF/download compatibility.
- Status: Verified/Closed (2026-10-31, focused + full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159, debug Slice 11 tree.
- Repro: controlled valid `application/pdf` with `Content-Disposition: attachment`;
  `logs/codex-slice11-idle` passes 5/6 scenarios but the attachment neither displays
  nor offers a download. Native `isPdfJs=false`, loading remains true, notice is
  `ExternalSchemeBlocked(unknown)`. Screenshot `logs/pdf-attachment-state.png`.
- Expected: native inline viewing or the existing explicit download flow, without
  treating a valid response as an attempt to launch another app.
- Cause: Gecko's inline attachment conversion presents scheme-less navigation steps
  rejected by the app's strict policy; the test-owned delegate captured the empty URI.
  Preserving attachment download semantics avoids that conversion without a bypass.
- Other idle PDF actions PASS: original-byte save, Find/Back, private Cancel,
  observed Shield block, and audio continuity. Protected profile unchanged.
- Follow-up: the test-owned delegate recorded the real PDF URL followed by an exact
  empty load URI. A narrowly scoped empty-load attempt advanced further but still
  stalled with another scheme-less step; it was not committed and was reverted via
  a reviewed patch. Attempts are preserved in ignored `logs/attempt-BUG-097-*` files.
- Final fix: keep NavigationPolicy unchanged and set the supported
  `browser.download.open_pdf_attachments_inline` pref false. Ordinary inline PDFs
  retain the native viewer; explicit attachment headers use the existing confirmed
  download flow. `BUG-097-pdf-attachment-download-policy.py`; source check **25/25 PASS**
  at `FIREFOX_159_0_RELEASE`. Final focused `codex-slice11-attachment-policy`
  **6/6 + PDF server audit PASS**, protected profile unchanged.
- Fixing commit: `df7a8de`. Full `logs/codex-slice11-full` **251/251, 29/29 audits,
  restart 1/1 + audit PASS**, protected profile unchanged. Strict NavigationPolicy unchanged.

### BUG-096 — Release-input audit rejects Slice 10a's reviewed Copy image provider
- Found 2026-10-31, Codex, Slice 11 release-input check; low, verification tooling integration.
- Status: Verified/Closed (2026-10-31, host/tooling checks; app configuration unchanged).
- Fixing commit: `d184d61`.
- 2026-11-01 follow-up: actual signed 0.1.7 candidate preflight PASS, including
  the binary provider/path-resource policy. Release image-action UI acceptance NOT RUN.
- Repro: merge release metadata then `python tools/release/audit_release.py`: fails
  "Unreviewed provider may initialize itself at startup". Host suite also fails its
  positive release-manifest acceptance case with the same error.
- Actual: Slice 10a added a nonexported AndroidX FileProvider for `cache/copied-images/`,
  but the audit still allows only Startup and GeckoClipboard providers. No new provider
  was added by Slice 11, and this does not establish an application vulnerability.
- Expected: audit the reviewed provider's exact authority, export/grant flags, metadata
  and narrow cache-path resource, while rejecting unknown or broadened providers/paths.
- Affected: `tools/release/audit_release.py`, manifest/resource audit regressions.
- Fix: `BUG-096-copy-provider-audit.py` checks exactly three reviewed providers; exact
  image authority, export/grant flags and path metadata; only `cache/copied-images/` in
  the merged resource and the binary candidate's resolved resource. Unknown providers,
  duplicate providers, wrong metadata and broader paths remain refused.
- Verification: merged-release audit PASS; host **184/184**, including positive current
  configuration, mutated export/authority/grant flags, wrong resource metadata and broad/
  extra path refusal. Existing binary-resource identity test covers the copied-image
  resource as well as backup resources. Actual signed-APK preflight NOT RUN in this scope.
  Personal release unchanged; no release APK generated.

### BUG-095 — Rendered native PDF keeps the ordinary HTML Shield status pending
- Found 2026-10-31, Codex, Slice 11 capability probe; low, status clarity.
- Status: Verified/Closed (2026-10-31, focused + full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159.0.20261022150525,
  debug at `e7bafa6` plus PDF test fixture. Native `isPdfJs()` and rendered color marker PASS.
- Repro: open a controlled application/pdf response; after it renders, the strip still says
  "Horizon Shield is ready · site status pending" (`logs/pdf-phone-inline.png`).
- Expected: identify the native PDF viewer and explain the protection boundary. Shield can
  decide the PDF request; ordinary page filtering/inspection is not PDF-content inspection.
- Actual: the native viewer has no ordinary HTML page binding in the probe, so the existing
  strip waits indefinitely for that state. No blocked-request leak was established.
- Fix: engine-confirmed PDF state with navigation/session guards; explicit strip/notice,
  retaining disabled ordinary page-inspector controls when no HTML binding exists.
- Verification: focused native probe 1/1 and PDF actions 6/6 + audit PASS; notice screenshot
  inspected. Five JVM lifecycle/query-budget regressions PASS. Fixing commit `df7a8de`;
  full **251/251, 29/29 audits, restart 1/1 + audit PASS**, protected profile unchanged.

### BUG-094 — YouTube-controls audit can miss the "playing" report of a run whose tab closes at once
- Found 2026-10-31, Claude Code, Slice 10b full phone gate; low (test tooling; no product cause).
- Status: **Verified/Closed** (2026-10-31; focused + full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159.0.20261022150525, debug on the
  uncommitted Slice 10b tree (no media or YouTube code changed).
- Repro: full `logs/slice10b-full2` **244/244 tests PASS**, 27/28 audits; `youtube_controls`
  FAIL "a fixture run never played". Run 1 (seek test) has all reports. Run 2
  (`closingTheYouTubePlayerReleasesControlsAndAStaleControllerCannotRestartIt`) has its three
  `handler-*` reports but no `playing`, although the test observed `app.media().playing` before
  closing the tab.
- Expected: every fixture run that played leaves a server-side `playing` report.
- Root cause (likely, from source): the fixture page reports with `new Image().src`; the test
  closes the tab right after `play()` returns, so the in-flight report request can be cancelled
  with the document. Timing-dependent, like BUG-075.
- Evidence: focused rerun `logs/slice10b-ytc-rerun` 2/2 + `verify_youtube_controls.py` device
  PASS (agent-observed), run 2 had its `playing` report.
- Fix: `tools/patches/BUG-094-youtube-report-ack.py`. A local `playing=` count alone would
  still precede the report request. The fixture now publishes `reportedPlaying` only after
  a successful fetch response body completes; the shared play helper waits for that before
  either test can close its tab. Reports omit credentials; the server audit remains strict.
- Automated PASS: two Node-VM host regressions delay the response/body or return failure;
  neither may prematurely advertise acknowledged evidence.
- Device PASS (agent-observed): `logs/codex-bug094-focused` **2/2**, plus
  `verify_youtube_controls.py` PASS, protected profile unchanged. No application/media change.
- Fixing commit: `e7bafa6`. Full `logs/codex-slice11-full` **251/251, 29/29 audits,
  restart 1/1 + audit PASS**, including both YouTube-controls runs and their acknowledged
  server reports. Four protected profile files unchanged.

### BUG-093 — HTTP redirect/isolation test fails its redirected-address assertion
- Found 2026-10-31, Codex, full Bold-text follow-up of BUG-092; low test reliability
  (no security bypass or product cause established).
- Status: Verified/Closed (2026-10-31, focused class + final full phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37 / GeckoView 159.0.20261022150525,
  debug at `3a71948`, system Bold text 300 and font scale 1.15.
- Repro: full `logs/codex-bug092-full`, `HttpExceptionTest.normalScopeAndPrivateIsolation`,
  line 132. After the HTTP-only fixture redirects from one synthetic origin to another,
  the test observes a trusted HTTPS-only failure page but the assertion that the visible
  address starts with `https://two.vh-http.invalid` fails. The assertion has no actual-value
  diagnostic. Later phases in this test are therefore not exercised in that run.
- Expected: no HTTP document reaches the redirected origin without consent, and the
  warning identifies the failed target. The original failure's actual value was not captured.
- Evidence: PID-scoped TestRunner error, fixture `/redirect?run=httpredirect` arrived once;
  no redirected `/page` observed. Full run finished **226/227**, with only this failure,
  profile unchanged. The runner refused the failed XML and did not run audits/restart.
- Follow-up: diagnostics-only focused rerun (`codex-bug093-evidence`) **1/1 PASS**,
  profile unchanged; original failure is intermittent. Source review finds that
  `onLoadError` sets the notice and warning flags before the visible URL, while the test
  polls the flags off the UI thread and immediately asserts the URL. That permits an
  intermediate-state read; the exact original interleaving/actual URL was not captured.
- Fix: `BUG-093-http-redirect-evidence.py` adds actual-value diagnostics; subsequent
  `BUG-093-wait-for-redirect-target.py` reads on the UI thread and waits for the full
  redirected target/error state. The test now requires the exact HTTPS URL (host, port,
  path and query) and NO_SECURE_VERSION, strengthening the original prefix assertion.
  Application/engine/network policy unchanged; no HTTP exception is added.
- Verification: full HTTP class `codex-bug093-fixed` **4/4 device PASS**, server audit
  PASS (including cross-origin redirect refusal and private transport); profile unchanged.
  Final lint/JVM/debug build PASS. Final `codex-bug092-final`: **227/227**, **25/25
  audits**, restart **1/1 + audit**, system Bold text on; protected profile unchanged.
- Fixing commit: `65f1e8d` (test synchronization; no app policy change).
- Affected: `app/src/androidTest/.../HttpExceptionTest.kt`.

### BUG-092 — Historical Bold-text geometry failures and private-tab test cascade
- Found 2026-10-30, Claude Code, Slice 8 full run; severity medium (accessibility layout;
  test-suite reliability).
- Status: Verified/Closed (2026-10-31, regular/bold fixtures + full Bold-text phone gate).
- Device/build: Pixel 9a / Android 17 / SDK 37, debug. Reproduced on both the uncommitted
  Slice 8 tree and committed `8fe9a0a` (built separately), so not caused by Slice 8. The same
  tests passed in the Slice 9 full run earlier the same day.
- Phone state at the time (read only, not changed): **Bold text on**
  (`secure font_weight_adjustment` = 300), **font size 1.3**, portrait, one saved debug tab.
- Repro: turn on Settings → Display → Bold text, then
  `python tools\release\run_phone_suite.py --output logs\<new> --class-name com.voidhorizon.browser.AccessibilityLayoutTest`.
- Expected: at a 280 dp window with 2× text the address field keeps ≥ 180 dp and Find ≥ 240 dp
  (BUG-042); the tab switcher exposes the selected row (BUG-043).
- Actual: address 117.7 dp, Find 165.7 dp, `tab_row_2` not found. Identical on both builds
  (`logs/phone-slice8-diag-a11y`, comparison run of `8fe9a0a`). The test overrides the
  font scale but not the font weight, so Bold text still widens the labels.
- Full suite under these settings (`logs/phone-slice8-full`): 187/225; 38 failures in 18
  classes. Failure types: elements out of reach ("Failed to inject touch input",
  `performScrollTo` failed), a private tab left selected after
  `AddressSuggestionPhoneTest:121`, and later classes inheriting it (the downloads helper saw
  a private pending download, history recorded nothing, the private session outlived its tabs).
  `RequestInspectorTest` and `ThirdPartyCookiesTest` passed in that run; profile unchanged.
- Control: after the owner turned Bold text off and set the font size to 0.85, the same
  tree passed 225/225 with 25/25 audits (`logs/phone-slice8-full2`). This coincided with
  the settings change; the later follow-up below does not establish Bold text as its cause.
- Follow-up (2026-10-31, Codex): the unchanged geometry tests pass **7/7** with the
  phone's Bold text enabled (adjustment 300, font scale 1.15), matching Claude's later
  `bug092-a11y-bold115` and `bug092-a11y13` reports (both 7/7). Bold text alone is
  therefore not an established cause of the historical geometry failures. No application
  layout change is justified by the current reproduction evidence.
- Established tooling causes: geometry fixtures override scale but inherit the system font
  resolver's weight; the tab-state assertion queries a lazy row without scrolling it into
  view; the shared process can inherit private tabs after an earlier failure.
- Fix: retain Claude's `BUG-092-private-tab-cascade.py`: per-test listener closes leftover
  private tabs without starting an unused engine; download and frame-probe tests also own
  their cleanup. `BUG-092-deterministic-accessibility.py` pins an app-only font resolver,
  exercises regular/300 weight at 280dp/2x text, and scrolls lazy tab rows before assertions.
  No phone settings changed. The temporary intentionally failing diagnostic is preserved
  locally in ignored `logs/claude-TempBoldDiag.kt.txt`, outside test discovery.
- Verification: `codex-bug092-geometry` **8/8 device PASS**, accessibility server
  audit PASS (one resize/rotation document each, allowed controls present, zero leaks).
  `PrivateTabCleanupTest` **1/1 device PASS** (`codex-bug092-cleanup`): an inner JUnit
  test actually fails after opening two private tabs; the following test sees none and a
  normal selected tab. Protected profile hashes unchanged in all three focused runs.
  Automated PASS: lint (0 errors), JVM/debug build, host **169/169**, Shield **17 + 66**.
- Final `logs/codex-bug092-final`: **227/227 device PASS (agent-observed)**, **25/25
  server audits**, restart **1/1 + audit**. Actual system Bold text **300**, font scale
  **1.15**, unchanged. App-only fixtures separately cover regular and 300 weight at 2x.
  Four protected profile files match both this run's start and the session's first baseline.
  No recovery copies or reverse mappings remain. No application-layout cause established;
  the historical geometry trigger remains unattributed rather than claimed fixed in app code.
- Fixing commit: `3a71948`.

### BUG-091 — Bookmark test guard keeps the only owner copy in purgeable cache during a run
- Found 2026-10-30, Claude Code review of Codex `7e39958`; low, test data safety (debug
  profile only).
- Status: Verified/Closed (2026-10-30, full suite PASS).
- Device/build: static review of the `7e39958` debug test tree (Pixel 9a / Android 17 /
  GeckoView 159). Not reproduced on the phone; no owner loss observed.
- Repro (static): `ProfileSafeRunner` → `OwnerBookmarkGuard.snapshot()` copies the debug
  profile's `bookmarks.json` and `bookmarks-v1-backup.json` into
  `cacheDir/vh-owner-bookmarks.bin`, then deletes both originals for the whole run. Only the
  end-of-run listener puts them back. If a run is killed (cable pulled, process killed,
  instrumentation crash):
  1. the debug app shows no bookmarks until the next instrumented run;
  2. Android may clear `cacheDir` under storage pressure, which would delete the only copy;
  3. bookmarks the owner adds in the debug app meanwhile are deleted without notice by
     the next run, whose snapshot reuses the old copy and then deletes the current files.
- Expected: the recovery copy is kept in storage Android does not purge (for example
  `noBackupFilesDir`). A leftover copy is never applied over files changed since it was
  taken; the runner refuses visibly instead, as BUG-089 does for the migration copy.
- Affected: `app/src/androidTest/.../OwnerBookmarkGuard.kt`, `ProfileSafeRunner.kt`. The other
  owner guards (session, downloads, filter choice) also keep their copies in `cacheDir`. Their
  run-time behaviour was not re-checked for this entry.
- Fix (patch `tools/patches/BUG-091-owner-copies.py`, new `OwnerCopies.kt`):
  - The four run-wide owner copies (bookmarks, session, downloads, filter choice) live in
    `no_backup`. `ProfileSafeRunner` moves copies left in `cache` by older test builds before
    JUnit starts, and refuses if both places hold one.
  - A bookmark copy left by an interrupted run is reused only when the current files are
    absent or identical. Otherwise the runner refuses and changes nothing, until
    `tools/release/resolve_bookmark_guard.py --choice restore|keep-current` is run. That tool
    runs the no-Activity lifecycle test with the choice. The version not kept goes to
    `no_backup/vh-bookmarks-set-aside-<time>/`; nothing is deleted.
  - Not changed: the session copy's documented reuse after a killed run, and the separate
    wrappers' own copies (`cache/vh-perf-session.json`, `cache/vh-restore-original.json`).
- Verification (Pixel 9a / Android 17 / SDK 37, debug):
  - `BookmarkGuardLeftoverTest` 5/5 on synthetic dirs (`phone-bug091-leftover`): reuse,
    refusal, restore, keep-current, legacy move / both-places refusal.
  - `BookmarkReviewTest` 3/3 (`phone-bug091-review`).
  - `check_bookmark_guard_refusal.py` PASS (`phone-bug091-refusal`): refused before JUnit,
    lifecycle 1/1, copy removed from `no_backup`.
  - Resolver correctly reports "nothing to resolve".
  - Profile unchanged in each run. No `vh-owner-*` copy left in `cache` or `no_backup`.
  - Automated PASS: host 167/167, lint 0 errors.
  - NOT RUN: a real interrupted run on the owner's profile, and the resolver's two choices
    on the real profile (covered on synthetic dirs only).
  - Full suite with the fix (`logs/phone-slice8-full2`, tree `1b1805c`): device PASS
    **225/225**, 25/25 audits; restart 1/1 + audit (`phone-slice8-restart`). Profile
    unchanged; no `vh-owner-*` copy left in `cache` or `no_backup`.
- Fixing commit: `8fe9a0a`.

### BUG-090 — Legacy fixture wrappers still target the old instrumentation runner
- Found 2026-10-30 during integration review of `7e39958`; low, own test tooling regression.
- Status: Verified/Closed (static mappings + no-Activity phone probe, 2026-10-30).
- `Test-PrivateTabs.ps1` and `Test-SessionRestore.ps1` explicitly name the old runner,
  which is no longer registered. The session-restore phases intentionally omit the
  full run listener and therefore also need bookmark-only cleanup for the new guard.
- Fix: point both wrappers at ProfileSafeRunner; attach BookmarkGuardCleanup to the
  session wrapper. A no-Activity lifecycle probe checks that listener restores the
  owner bytes without interfering with the session phase's separate recovery.
- Patch: `BUG-090-fixture-runner-components.py`. Host 162/162 and both PowerShell
  AST checks PASS. `phone-bookmark-guard-lifecycle`: synthetic refusal before JUnit
  and bookmark-only listener 1/1 PASS; five files/absence unchanged, copy removed.
  Legacy process-death scenarios themselves NOT RUN.
  Fixing commit: `8520d31`.

### BUG-089 — Schema-1 migration backup can be partial or unreadable and still be trusted
- Found 2026-10-30, Codex review of `7bab509`; medium, recovery integrity.
- Status: Verified/Closed (device, 2026-10-30).
- Repro (static): migration uses `Files.copy` straight to the final backup name,
  and later writes skip the copy whenever that name exists. A copy interrupted by
  I/O/process failure can leave a partial file; a later migration then replaces the
  live schema-1 file without a usable rollback copy. No owner loss observed.
- Fix: sync a staged copy, then atomically rename it; an existing backup must be
  bounded schema-1 bookmark JSON. Invalid existing backups are retained and the
  migration fails visibly without replacing current bookmark bytes.
- Patch: `BUG-089-bookmark-migration-backup.py`; fix `7e39958`.
- Verification: focused import 5/5 includes invalid recovery-copy refusal, retained
  current/recovery bytes. Final full phone 215/215 + 23 audits + restart PASS;
  profile unchanged. Pixel 9a / Android 17 SDK 37 / GeckoView 159, debug.

### BUG-088 — Many folder chips push the bookmark list outside the manager
- Found 2026-10-30, Codex review of `7bab509`; medium, bookmark UI.
- Status: Verified/Closed (device, 2026-10-30).
- Device/build: Pixel 9a / Android 17 SDK 37 / GeckoView 159, review debug tree.
- Repro: create 40 folders and one bookmark, open manager. `BookmarkReviewTest`
  fails `bookmark_row_0 is not displayed` in `logs/phone-review6a-before`.
- Root cause: every folder occupies an unbounded wrapping FlowRow in a fixed header.
- Fix: a single horizontally scrolling folder row, with bounded chip widths.
- Patch: `BUG-088-folder-chip-row.py`; fix `7e39958`.
- Verification: `phone-review6a-after` 3/3 PASS; the same 40-folder case shows
  the bookmark row. Final 215/215 + 23 audits + restart PASS, profile unchanged.

### BUG-087 — Bookmark folder tests can remove owner entries that match fixture names
- Found 2026-10-30, Codex review of `7bab509`; severity medium, test data safety.
- Status: Verified/Closed (device, 2026-10-30).
- Repro (static): `BookmarkFoldersTest` uses the real bookmark store, adds a fixed URL
  (which returns an existing entry), and its finally block removes every matching URL
  and folder name. An owner entry with either value is deleted. Existing older tests
  also use fixture-name cleanup. Historical empty/simple-profile hash PASS does not
  cover collisions or interrupted cleanup.
- Expected: owner bookmark bytes and the schema-1 backup are isolated and restored.
- Fix: a recoverable, digest-checked two-file bookmark guard runs before Activities,
  uses a blank test store, stops subsequent writes and restores exact bytes/absence.
  Synthetic guard regressions cover collisions, interruption and corrupt copies.
- Patches: `BUG-087-owner-bookmarks.py`, `BUG-087-runner-preflight.py`; fix `7e39958`.
- Verification: review guard cases PASS, full 215/215 + 23 audits + restart PASS;
  profile unchanged. Separate synthetic refusal before JUnit and bookmark-only
  lifecycle 1/1 PASS, five protected files/absence restored, recovery removed.
  Pixel 9a / Android 17 SDK 37 / GeckoView 159, debug. No owner loss observed.

**2026-10-30 (Claude Code):** review of Codex Slice 7c (`b5cabe5`, `22220bb`) and Slice 5
(`5b7467f`) found no new bug; next free stays BUG-087. Slice 6a (`7bab509`) and personal
release 0.1.6 (`e4fb8c8`) added none.

**Current unresolved (2026-10-30, Claude Code review of Codex Slice 6b):** BUG-077 (low,
release UI-smoke tooling) and BUG-091 (low, bookmark test-guard copy in purgeable cache)
Open. Slice 9 (third-party cookies) added none.

**Earlier (2026-10-30):** BUG-077 (low, release UI-smoke tooling) Open.
BUG-087/088/089/090 Verified/Closed; Slice 6b final full: 215/215, 23/23 audits,
restart 1/1 + audit; profile unchanged. Auxiliary bookmark lifecycle 1/1 PASS.
BUG-084/085/086 Verified/Closed. Slice 7c final full3: 201/201, 21/21 audits,
restart 1/1 + audit; protected profile and original filter choices restored.

### BUG-086 — List-selection media test can Stop before its second evidence tick
- Found 2026-10-30, full Slice 7c run; low severity, new test tooling.
- Status: Verified/Closed (device/server evidence, 2026-10-30).
- Device/build: Pixel 9a / Android 17 SDK 37 / GeckoView 159, `b5cabe5` debug/test APKs.
- Repro/evidence: `logs/phone-slice7c-full2` passes 201/201 tests and 20/21 audits;
  selection media audit sees only one unpaused tick at 1.6 seconds, then the deliberate
  Stop at 3.5 seconds. The next 2-second timer tick arrives after Stop, already paused.
- Expected: at least two distinct playing positions and exactly one pause at Stop.
  Actual: a 3-second observation cannot always span two 2-second ticks.
- Root cause: the newly added media test's observation duration was too short;
  there is no extra pause or page reload in this evidence.
- Fix/patch: `BUG-086-list-media-observation.py` observes for 6 seconds before Stop;
  audit requirements remain unchanged. No production code change.
- Verification: full3's corrected media test completes and its unchanged selection
  audit PASSes (5 request scenarios, 3 exact download plans, advancing playback,
  one deliberate pause); full3 201/201, 21/21 audits, restart 1/1 + audit PASS.
  Fix `22220bb`. Original full2 failed audit retained.

### BUG-085 — Phone suite inherits the owner's Strict/list choices
- Found 2026-10-29, Slice 7c full run; severity low, test tooling.
- Status: Verified/Closed (device, 2026-10-30).
- Device/build: Pixel 9a / Android 17 SDK 37 / GeckoView 159, Slice 7c debug tree.
- Repro: start the full suite with saved Strict enabled. `FilterUpdateTest` never
  selects Balanced; its `ok-209901010007` and other updates fetch Fanboy, while
  `verify_filter_updates.py` correctly expects Balanced for those scenarios.
  Evidence: `logs/phone-slice7c-full/list_update_server.txt`.
- Expected: deterministic test recipes and preservation of the owner's saved choices.
  Actual: tests/audits depend on owner preferences. New per-list choices can also
  remove lists that older tests assume are enabled.
- Root cause: the run listener guarded tabs/downloads but not protection-level/list choices.
- Fix: `OwnerFilterChoiceGuard` saves the two exact preference keys (including absence)
  to a verified, digest-bound recovery copy before selecting Balanced/all core lists;
  restores/verifies them at run end. An interrupted run's copy is retained and recovered.
  Existing explicit staged Strict restart tests keep their deliberate choices.
- Patch: `BUG-085-phone-suite-filter-choice.py`. Relevant files: the run listener,
  new test-only guard, new guard regression. No production behavior change.
- Verification: first full run `logs/phone-slice7c-full` has 196/197 tests;
  `EngineStartupTest` expected Balanced but received the correctly saved Strict engine.
  The separate filter-update audit reports 18 unexpected Fanboy downloads under its
  Balanced-only scenarios. Four protected profile files unchanged. Corrected full2:
  201/201, filter-update audit PASS; focused guard 4/4; exact owner choice restoration
  and profile checks PASS. Fix `b5cabe5`. Full2's separate media observation gap is BUG-086.

### BUG-084 — A valid wrong bundled engine can be reported as Strict
- Found 2026-10-29, Codex review of `5228da3`; severity medium, bundled-engine integrity.
- Status: Verified/Closed (host fault injection + relevant device paths, 2026-10-30).
- Repro: `node --test bundled-integrity.test.mjs` in tools/shield supplies valid Balanced
  bytes when the Strict asset is requested. Before fix: missing expected rejection.
- Expected: the requested bundle's pinned SHA-256 must match. Actual: the deserializer
  accepts the valid wrong engine; its own internal integrity check cannot detect substitution.
- Root cause: bundled startup/rollback paths did not compare `engineSha256`; downloaded
  records already validate their digest. A packaging mismatch could silently weaken Strict.
- Patch: `BUG-084-bundled-engine-integrity.py` requires digest + canaries on bundled paths.
- Verification: `logs/bug084-before.txt` fails before the fix. Host substitution tests
  now pass for startup, explicit bundled choice and rollback (bad rollback leaves
  storage/active rules untouched). Pixel full2 201/201 includes selected recipes,
  Strict, reload and rollback; fault injection itself is host-only. Fix `b5cabe5`.

### BUG-083 — After Gecko restarts Shield, open tabs never get their Shield status again
- Severity: medium (site line, counts and "Turn off for this site" vanish for every tab that
  was open, until the app restarts; blocking itself continues).
  Found 2026-10-29 by Claude Code (diagnostic full run `phone-7b-full4`).
- Status: Verified/Closed (device, 2026-10-29).
- Device/build: Pixel 9a, Android 17 / SDK 37, debug build of the Slice 7b tree,
  GeckoView 159.0.20261022150525. The code is older: personal release 0.1.4 has it too.
- Repro: `ShieldReconnectTest` (regression added): load three pages in a tab, disable and
  re-enable Shield (the BUG-073 engine-restart path), load another page in the same tab.
- Expected: the new page's Shield state arrives. Actual: none (15 s timeout), every time.
- Evidence: full run diagnostic — tab 11394 bound, connected, but its state stayed the
  pre-restart page at generation 260 while newer pages were rejected;
  `logs\phone-bug083-before2` (focused, deterministic).
- Root cause: page generations are counted per Shield background instance; a restarted
  instance starts again from 1, and `ShieldController` kept the old states, so
  `page.generation < previous.generation` rejected every newer page of an open tab.
  (Earlier StrictModeTest full-run failures came from ShieldReconnectTest running first.)
- Patch: `tools/patches/BUG-083-shield-restart-generations.py` (fix),
  `tools/patches/BUG-083-reconnect-regression.py` (regression).
- Fix: a new control port clears the page states and asks Shield for a SNAPSHOT of every
  bound tab.
- Verification: before fix `ShieldReconnectTest` FAIL (focused, deterministic); after PASS,
  `ShieldPanelTest` 5/5; full `logs\phone-7b-full5` 193/193, 20/20 audits, restart 1/1.
- Commits: fixed in `5228da3` (Slice 7b implementation); shipped in personal release 0.1.5.

### BUG-082 — Shield status and site controls stop after many tabs that never showed a page
- Severity: medium (a Shield control silently disappears; blocking itself continues).
  Found 2026-10-29 by Claude Code (Slice 7b full runs, 191/192 twice).
- Status: Verified/Closed (device, 2026-10-29).
- Device/build: Pixel 9a, Android 17 / SDK 37, debug build of the Slice 7b tree on `c67d669`,
  GeckoView 159.0.20261022150525. The code is older: personal release 0.1.4 has it too.
- Repro: in one app process, open and close 128+ tabs whose only load fails or becomes a
  download (no document, so the content script never sends BIND), then load a normal page in
  a new tab. `ShieldStateCapTest` does this with 140 tabs on the never-listened port 8719.
- Expected: the new page's Shield status, site line and "Turn off for this site" appear.
- Actual: `tab.protection.state` never arrives (15 s timeout); the panel says "Open a web
  page to view its site protection." In the full suite, `StrictModeTest` hit the same wall.
- Evidence: `logs\phone-bug082-before\TEST-Pixel 9a - 17.xml` (timeout at the state wait).
- Root cause: `ShieldController.update()` keeps per-tab states in a map capped at 128 and
  ignores new tab ids once full; entries are removed only in `unbind()` for sessions that had
  bound. STATE arrives for every top-level load, so never-bound tabs leak one entry each.
- Patch: `tools/patches/BUG-082-shield-state-cap.py`; regression `ShieldStateCapTest` (new).
- Fix: at the cap, forget the oldest state of a tab with no bound session; bound tabs keep
  theirs, and a forgotten tab that binds later uses the snapshot its BIND carries.
- Verification: `ShieldStateCapTest` FAIL before (`logs\phone-bug082-before`), PASS after;
  the diagnostic full run showed eviction at work (127 never-bound + 1 bound state); full
  `logs\phone-7b-full5` 193/193, 20/20 audits, restart 1/1.
- Commits: fixed in `5228da3` (Slice 7b implementation); shipped in personal release 0.1.5.

**Current unresolved (2026-10-29):** BUG-077 (low, release UI smoke assumes a New Tab) Open. BUG-082/083 Verified/Closed (`5228da3`, in 0.1.5).

Claude Code review (2026-10-29 night) of Codex Slice 3 `7384720`, BUG-081 `eff5cae` and
Slice 4 `757968b`: no new defect. Slice 7a (`c67d669`, Use previous lists) full run
188/188, 20/20 audits; its one pre-commit test failure was fixed before commit (HANDOFF §4).

Slice 4 verification (2026-10-29): no new confirmed product defect. Full phone run
184/184, 20/20 audits, restart 1/1 + audit; profile hashes unchanged. Test-development
failures and their corrections are retained in HANDOFF; next free ID stays BUG-082.

### BUG-081 — Fixture completion accepted network errors as server acknowledgement
- Found 2026-10-29 (Codex review of Slice 2); severity low, test tooling.
- Status: Verified/Closed (2026-10-29, Codex).
- Build: `1ed7ef0`, GeckoView 159; applies to prompt/context fixture scripts on the PC.
- Repro: inspect `report()`/`beacon()` in `prompt_server.py` and `context_server.py`:
  both `onload` and `onerror` publish completion. A disconnected server also raises onerror.
- Expected: completion requires an HTTP response from the fixture. Actual: network failure
  can publish the title, although the later server audit correctly refuses missing evidence.
- Fix: `tools/patches/BUG-081-report-ack.py` uses same-origin fetch and requires status 204;
  rejected fetches publish no completion. No release application change.
- Verification: host regression executes both actual JS helpers against HTTP 204, 500
  and rejected fetch; only 204 completes. Full `phone-slice3-full`: 179/179, 18/18
  audits including prompts and link menus, restart 1/1 + audit; profile unchanged.
  BUG-079's original lost-beacon race remains fixed, but its prior acknowledgement claim
  was overstated.
- Fixing commit: `eff5cae`.

### BUG-080 — Tab-churn memory guard failed inside full phone runs (transient sample spike)
- Severity: low (test signal; no reproduced product leak). Found 2026-10-29 (Claude Code).
- Status: Verified/Closed for the sampling mitigation (2026-10-29, Codex).
  Two clean full runs with the same six-sample policy; this is not proof of no leak.
- Device/build: Pixel 9a, Android 17 / SDK 37, debug build of the Slice 2 working tree
  (on `9a350d0`), GeckoView 159.0.20261022150525.
- Repro: `python tools\release\run_phone_suite.py --output logs\phone-slice2-full2`. It did
  not repeat in the focused runs.
- Expected: `PerformanceBaselineTest#tabChurnMemoryLevelsOffAcrossRounds` stays under its
  48 MB growth guard (round 0 → round 3, after closing 5 tabs per round).
- Actual: `PSS grew 106625 KB after warm-up`. The other 173 of 174 tests passed. The previous
  full run on the same app code (`logs\phone-slice2-full`) passed this test. The per-round
  samples were lost because logcat wrapped before they could be read.
- Evidence so far: three focused runs right afterwards
  (`run_phone_suite.py --class-name com.voidhorizon.browser.PerformanceBaselineTest`,
  `logs\phone-perf-check1..3\churn.txt`) all passed, with growth of −42,011 / −32,991 /
  −18,294 KB. Every round ended with 5 processes and about 733–783 MB PSS. The next full run
  streams the `VHPerf` lines to `logs\perf-stream-slice2.txt` so a repeat keeps its samples.
- Further runs, with `VHPerf` streamed to `logs\perf-stream-slice2.txt`:
  - `phone-slice2-full3`: growth +53,506 KB. The round-3 sample read 1,230,461 KB, but the
    per-process breakdown read right after it summed to about 1,190,500 KB. Main process
    +16 MB from round 0.
  - `phone-slice2-full4`, with the lowest of three samples 1 s apart: rounds 0–2 were
    1,138,789 / 1,138,961 / 1,142,274 KB; round 3 read 1,218,189 KB in all three samples. The
    breakdown right after summed to about 1,144,900 KB, with the main process +8 MB. The only
    change was a replaced content process (a new `sandboxed_tab` pid).
- Working hypothesis (review correction, 2026-10-29): the guard compared single PSS samples. In a full run, which starts this test
  with 7 processes and about 1.1 GB versus 4 processes and 585 MB when focused, Gecko replaces
  an idle content process after the churn. The new process reads high for a few seconds.
  The separate breakdown staying flatter suggests sampling/process churn, but does not prove
  absence of a leak: it is a later, non-atomic reading. Not attributed to Slices 1 or 2:
  the same code passed the guard in `phone-slice2-full`, and per-tab `PagePrompts` uses one
  shared copy executor per process.
- Fix: each round's after-close value is the lowest of six samples 1.5 s apart (patches
  `BUG-080-steady-churn-sample.py`, then `BUG-080-steady-churn-window.py`). The 48 MB guard is
  unchanged. This measures the lower envelope of memory use, not peak usage, and can conceal
  intermittent retention. Retain this limit when interpreting a PASS.
- Verification: `phone-slice2-full5` **174/174, 18/18 audits**. Growth was 9,470 KB, with
  rounds 1,107,963 / 1,110,693 / 1,113,510 / 1,117,433 KB.
- Follow-up: `phone-slice3-full` **179/179, 18/18 audits**, restart 1/1 + audit;
  growth **9,403 KB** (`logs/slice3-perf-stream.txt`), protected profile unchanged.
- Fixing commit: `878a4db`.

### BUG-079 — A fixture page's server report can be lost when the test closes the tab at once
- Review addendum (2026-10-29): the historical image `onerror` wording below was too strong;
  BUG-081 now requires an HTTP 204 response and tests failed delivery explicitly.
- Severity: low (test tooling; no product defect). Found 2026-10-29 (Claude Code) in the Slice 2
  full phone run.
- Status: **Verified/Closed** (2026-10-29). The race is removed by construction: the title the
  test waits for now exists only after the server answered. One full run with audits after the
  fix (below).
- Device/build: Pixel 9a, Android 17 / SDK 37, debug build of the Slice 2 working tree
  (on `9a350d0`), GeckoView 159.0.20261022150525.
- Repro: `python tools\release\run_phone_suite.py --output logs\phone-slice2-full`. It is a race:
  the same tests passed their audit in the earlier full run and in the focused run.
- Expected: every page result the phone test saw is also in the server log.
- Actual: 174/174 tests passed and 17/18 audits passed. `page_prompts` failed
  `pr-color: color=no report` and `pr-background: background=no report`. Both pages were
  served, but no `/ok/report` row arrived for them (`logs/fixtures/prompts.jsonl`).
- Root cause: `prompt_server.py`'s `report()` set `document.title` first and then fired an
  `Image` beacon. Both runs were the last step of their test, which closed the tab as soon as
  it read the title, so the beacon could be cancelled before it was sent.
- Fix: the title is set only in the beacon's `onload`/`onerror`, so a test waiting for the
  title also waits for the server to have logged the report. Patch
  `tools/patches/BUG-079-fixture-report-before-title.py` for the committed `prompt_server.py`;
  the new `context_server.py` uses the same pattern from the start.
- Verification (device PASS): `phone-slice2-full5` had `page_prompts` 26/26 and `link_menu`
  27/27, and passed everything. Runs `-full2`…`-full4` stopped at the BUG-080 test failure
  before the audits, so they give no audit evidence.
- Fixing commit: `878a4db`.

### BUG-078 — Page dialogs, form pickers, file upload and HTTP sign-in never open
- Severity: **high** (everyday sites: `<select>` menus, date fields, file uploads and
  `confirm()` steps cannot be used; HTTP sign-in is refused). Found 2026-10-28 (Claude Code)
  in the desktop-parity read-over, Slice 1.
- Status: **Verified/Closed** (2026-10-29). Fixture behaviour has phone evidence for every
  dialog. **Owner-confirmed PASS** on the debug build of `5f691af`:
  - a real pick in the Android system file picker on a public upload test page: the site
    reported the PNG received, with name, size and type;
  - a real site's `<select>`: the choice dialog named the site, the current option was
    selected and the placeholder option was disabled.
  Real-site date fields and HTTP sign-in were not owner-checked; they have device PASS on
  the fixture only.
- Device/build: Pixel 9a, Android 17 / SDK 37, debug build of `2aa06ed`, GeckoView
  159.0.20261022150525. The personal release 0.1.3 has the same code path.
- Repro: `python tools\fixtures\prompt_server.py`, `adb reverse tcp:8723 tcp:8723`, then open
  `localhost:8723/confirm.html`, `/prompt.html`, `/alert.html`; tap the green block on
  `/select.html`, `/date.html`, `/color.html`, `/file.html`; open `/auth.html`.
- Expected: a dialog for alert/confirm/prompt; a choice list, date or colour picker; the
  Android file picker; a sign-in dialog.
- Actual (temporary repro test, server log `logs/fixtures/prompts.jsonl`, runs
  `repro`/`repro2`): no dialog ever shows. `alert()` returns at once, `confirm()` → `false`,
  `prompt()` → `null`, each about 350 ms after load. Select, date and colour taps change
  nothing (no `change` report). The file input reports `cancel` without a picker. `/auth.html`
  receives one request without credentials and stays refused.
- Root cause: `BrowserTab.newSession()` sets no `GeckoSession.PromptDelegate`. GeckoView
  159's `PromptController.handleEvent` then answers every prompt with `sendSuccess(null)`
  (dismissed), confirmed from the AAR's bytecode.
- Fix: `prompts/PagePrompts.kt` (a per-tab `PromptDelegate`: one prompt at a time, shown
  only for the selected tab, repeat blocking per page, upload copies in `cache/vh-upload/`
  with cleanup and a low-storage guard). `prompts/PromptValues.kt` holds the sanitizing
  and HTML value formats. `ui/PagePromptDialog.kt` has the VOID-styled dialogs, which name
  the site from the committed address. Wired in by `tools/patches/BUG-078-page-prompts.py`;
  the runner change is `BUG-078-phone-suite-prompts.py`. Details: `docs/PAGE-PROMPTS.md`.
- Engine limit noted: a background tab's prompt may only arrive once the tab is selected
  again (Android/Gecko hold the background content). It never shows over another tab.
- Verification (2026-10-29, Pixel 9a / Android 17, debug build of `5f691af`):
  - **automated PASS:** `lintDebug` (0 errors, 9 warnings, the baseline);
    `testDebugUnitTest` 79/79 (8 new `PromptValuesTest`); `assembleDebug`.
  - **device PASS:**
    - `PagePromptsTest` 15/15, and `verify_page_prompts.py` 26/26 against the server log
      (Stay sent no request; Cancel on resend sent no POST; credentials arrived only after
      the dialog; the private tab sent none; audio advanced 3.2 s during a 3 s dialog).
    - Full `run_phone_suite.py --output logs\phone-slice1-full2`: **165/165**,
      **17/17 audits**, profile unchanged.
  - **owner-confirmed PASS:** a real Android picker upload and a real-site dropdown (see
    Status).
- Fixing commit: `5f691af`.

### BUG-077 — Release UI smoke fails when the owner's remaining tab is a web page
- Severity: low (test tooling; no product defect). Found 2026-10-27 night (Claude Code) on
  personal release 0.1.3, right after release acceptance PASS on the owner's profile.
- Status: Verified/Closed (2026-11-05, device PASS on daily 0.1.9, tool only; no app change).
- 2026-11-01: daily 0.1.7 rebuild/install/basic launch PASS; UI smoke NOT RUN on the
  owner's profile. This tooling defect remains the next recorded task after Slice 12.
- Device/build: Pixel 9a, Android 17 / SDK 37, release 0.1.3 (versionCode 4, `5a11e09`).
- Repro: owner profile with one restored web-page tab → `release_acceptance.py --mode
  release …` (opens the fixture tab) → `python tools\release\release_ui_smoke.py --adb <adb>
  --output logs\personal-release\ui-smoke-0.1.3.json`.
- Expected: fixture tab closed, licences panel and MPL text checked, PASS.
- Actual: `release_acceptance.Failure: Expected release UI node not found`. The fixture tab
  was closed (tab count 2 → 1); the next wait for the `Licences & notices` button timed out.
- Evidence: `logs/personal-release/ui-smoke-0.1.3-fail.png` (owner's browsing, never
  committed); UI dump shows `Open tabs: 1` and the restored page, no New Tab panel.
- Root cause: `release_ui_smoke.py` taps `Licences & notices`, which exists only on the New
  Tab page (`BrowserScreen.kt`, `licences_open` next to `newtab_version`). With 0.1.1/0.1.2
  the owner's remaining tab was a New Tab, so the assumption held by chance.
- Second cause, found while fixing: a sheet that fills a portrait screen exposes no `Close sheet`
  node, so the old check thought it was closed. This explains the "licences sheet stayed open" notes
  on 0.1.1 and 0.1.2. Every sheet has `Drag handle`, in both orientations.
- Fix: `tools/release/ui_smoke_flow.py`. When the button is absent, the smoke opens its own New Tab,
  checks there, selects the original tab again and closes its tab from the background, so no restored
  page loads. Rows are counted while scrolling; a count mismatch refuses. Back is sent only while a
  sheet is open. A failed check tries to close its own tab and reports `own_tab_left_open`. It refuses
  before input if media plays or the phone is locked. The fixture step stays strict. New options:
  `--no-fixture-tab`, `--package`. Tab labels are read in memory and never written to the report.
- Verification: automated PASS, 20 new host tests, `tools/release` 214/214. Device PASS
  (agent-observed), Pixel 9a / Android 17 / SDK 37, final code in portrait:
  `logs/personal-release/ui-smoke-0.1.9-portrait.json` on daily 0.1.9 (own tab opened and closed,
  original selected again) and `logs/bug077/debug-portrait.json` on debug (`session.json` byte-identical).
- Limits: landscape was device PASS only before the final `Drag handle` change
  (`logs/personal-release/ui-smoke-0.1.9.json`); with final code it is host-tested only. The fixture step
  closed the real fixture tab on daily 0.1.9 before the final code (`logs/bug077/daily-with-fixture.json`);
  it has not run end to end after an acceptance run, which would add another History entry.
- Incident during the fix: that same daily run failed on a licences button below the fold in landscape
  and left its New Tab open. It was closed by a one-off script, and the tool now scrolls and cleans up
  itself. The original tab was not recorded in that run, so the selection may have moved to a neighbour.
- Fixing commit: `0fcc7b6`.

**Previous summary (2026-10-27 evening):** none. BUG-073 (high), BUG-074 (low), BUG-075
(low) and BUG-076 (medium) Verified/Closed with device evidence: full phone suite on GeckoView
159 **150/150 + 16/16 audits**, restart 1/1, owner profile unchanged
(`logs/phone-gecko159-catchup`). Fixing commit `972530c`.
New gaps: GAP-GK-10 (engine), GAP-SH-1 (filter engine).

### BUG-073 — Horizon Shield never starts after the GeckoView 158 → 159 engine update
- Severity: **high** (every navigation stays gated behind "Shield did not start"; the
  browser fails safe but is unusable without the explicit unprotected-browsing choice).
  Would hit the owner's release profile on its first 159-based update. Found 2026-10-27
  (Claude Code) during the Gecko bump routine, step 6.
- Status: **Verified/Closed** (2026-10-27 evening).
- Device/build: Pixel 9a, Android 17 / SDK 37; debug build on GeckoView
  159.0.20261022150525 over a profile last run on 158.0.20261021001945.
- Repro: run a 158 build (Shield active), install a 159 build over it, launch.
- Expected: Shield READY in about 1 s, as on a fresh 159 profile.
- Actual: `VHEngine: Shield failed: Shield did not start within 20 s`; full phone suite
  94 page tests time out (`logs/phone-gecko159-full`). No `onConnect`/`onMessage` from the
  extension reaches the app; with console output temporarily enabled there is no JS error.
- Evidence: the profile's `extensions.json` lists `horizon-shield@voidhorizon.browser`
  `active=false, userDisabled=true`; the runtime reports `metaData.enabled=false`,
  `disabledFlags=2` (`DisabledFlags.USER`). A fresh 159 profile (canary build) has it
  `active=true` and Shield READY. Nothing in the app or tests calls `disable()`; the app has
  no UI that disables the engine extension. Upstream search found no report (GAP-GK-10).
- Root cause: engine profile migration (Gecko 159) left the built-in extension user-disabled;
  the app assumed `ensureBuiltIn` always returns an enabled extension and waited silently.
- Files: `engine/BrowserEngine.kt`, new `shield/ShieldRecovery.kt`, `ShieldRecoveryTest.kt`.
- Patch: `tools/patches/BUG-073-shield-reenable-after-engine-update.py`.
- Fix: after `ensureBuiltIn`, clear only engine-set `USER`/`APP` disabled flags with
  `WebExtensionController.enable` (logged as a warning); blocklist, signature, version or
  unknown flags are never overridden and now fail visibly at once with the flags in the
  reason instead of a 20 s timeout.
- Verification so far: `ShieldRecoveryTest` 3/3 automated PASS. Device PASS (agent-observed)
  on the real migrated profile: install-over → `Shield was disabled by the engine (flags 2);
  re-enabling the built-in` → `Shield active` 0.56 s later; `extensions.json` now
  `active=true, userDisabled=false`; restored YouTube tab did not auto-play (no playback
  configs for the app). Full suite rerun pending.
- Final verification (2026-10-27 evening, Claude Code): device PASS (agent-observed) —
  `python tools\release\run_phone_suite.py --output logs\phone-gecko159-catchup` on
  GeckoView 159: 150/150 tests (incl. `ShieldReconnectTest`, `DownloadsTest`,
  `YouTubeMediaControlsTest`), 16/16 server audits (incl. `youtube_controls`), restart 1/1,
  owner profile unchanged; debug profile's `extensions.json` shows Shield `active=true`
  afterwards.
- Fixing commit: `972530c`.

### BUG-074 — Hostile download name test pins GeckoView 158's exact output
- Severity: low (test expectation; no product defect). Found 2026-10-27 in the GeckoView 159
  suite rerun (`logs/phone-gecko159-bug073-full`, 148/149).
- Status: **Verified/Closed** (2026-10-27 evening).
- Device/build: Pixel 9a, Android 17 / SDK 37, debug on GeckoView 159.0.20261022150525.
- Repro: `DownloadsTest#hostileServerNameIsCleaned`; fixture sends
  `Content-Disposition: attachment; filename="../../etc/passwd.txt"`.
- Expected (test): `passwd.txt`. Actual: `_.._etc_passwd.txt`.
- Root cause: GeckoView 159 already replaces `/` in the header's filename with `_` before
  the app reads it; the app's `DownloadNames.sanitize` keeps the last path segment, so no
  segment is cut any more. Still one safe name in Downloads: no separator, traversal,
  leading dot or reserved character. Engine behavior change, not an app bug.
- Patch: `tools/patches/BUG-074-hostile-download-name-gecko159.py` (test asserts the
  security property and accepts either engine's shape).
- Final verification (2026-10-27 evening, Claude Code): device PASS (agent-observed) —
  `python tools\release\run_phone_suite.py --output logs\phone-gecko159-catchup` on
  GeckoView 159: 150/150 tests (incl. `ShieldReconnectTest`, `DownloadsTest`,
  `YouTubeMediaControlsTest`), 16/16 server audits (incl. `youtube_controls`), restart 1/1,
  owner profile unchanged; debug profile's `extensions.json` shows Shield `active=true`
  afterwards.
- Fixing commit: `972530c`.

### BUG-075 — YouTube-controls fixture reports can be served from the image cache
- Severity: low (test tooling). Found 2026-10-27: full suite on GeckoView 159
  (`logs/phone-gecko159-final`) 149/149 tests PASS but the `youtube_controls` audit FAILED:
  `unexpected rapid-seek positions [20, 30, 20, 20, 30, 20, 30, 20, 30, 20, 20, 30, 20, 35]`.
- Status: **Verified/Closed** (2026-10-27 evening).
- Device/build: Pixel 9a, Android 17 / SDK 37, debug on GeckoView 159.0.20261022150525.
- Root cause: the fixture page reported each media event with `new Image().src` and a URL
  that is identical for repeated seeks to the same position; Gecko's in-document image
  cache answered some of those without a request, so the server saw 14 of the test's 22
  seeks (timing-dependent). The phone test itself observed every seek in the page title.
- Patch: `tools/patches/BUG-075-unique-media-report-urls.py` (adds the page's per-event
  counter `&n=` to each report URL; auditor unchanged).
- Verification so far: focused `YouTubeMediaControlsTest` 2/2 + `verify_youtube_controls.py`
  device PASS (agent-observed); server log now has all 22 seek reports for the run.
- Final verification (2026-10-27 evening, Claude Code): device PASS (agent-observed) —
  `python tools\release\run_phone_suite.py --output logs\phone-gecko159-catchup` on
  GeckoView 159: 150/150 tests (incl. `ShieldReconnectTest`, `DownloadsTest`,
  `YouTubeMediaControlsTest`), 16/16 server audits (incl. `youtube_controls`), restart 1/1,
  owner profile unchanged; debug profile's `extensions.json` shows Shield `active=true`
  afterwards.
- Fixing commit: `972530c`.

### BUG-076 — Shield panel keeps "controls disconnected" after Shield reconnects
- Severity: medium (truthfulness: the panel says site status is unavailable while it works).
  Found 2026-10-27 (Claude Code) in a YouTube canary screenshot on GeckoView 159.
- Status: **Verified/Closed** (2026-10-27 evening).
- Device/build: Pixel 9a, Android 17 / SDK 37, canary build (fresh profile) on GeckoView
  159.0.20261022150525; also reachable on debug through the BUG-073 re-enable.
- Repro: Shield's background restarts (fresh 159 profile: the first instance shut down and a
  second connected, logcat showed two `onConnect` and a storage.local "already shutdown"
  error; or disable + enable of the built-in) → open the Shield panel.
- Expected: no error once the controls reconnect. Actual: red "Shield controls disconnected.
  Site status is unavailable." stays, next to working counts and lists.
- Root cause: `ShieldController.connect` set `connected = true` for the new port but never
  cleared the previous port's disconnect message.
- Patch: `tools/patches/BUG-076-clear-stale-disconnect-error.py` (clears only that message).
- Regression: new `ShieldReconnectTest` disables and re-enables the built-in through
  GeckoView's controller (the BUG-073 path), always re-enabling it in `finally`.
- Verification: before the fix (fix set aside with `git stash`) the test FAILS with
  `stale notice after reconnect expected null, but was: <Shield controls disconnected…>`
  (`logs/phone-bug076-before2`); with the fix 1/1 PASS (`logs/phone-bug076-after`); the
  profile's `extensions.json` shows Shield `active=true` after both runs.
- Final verification (2026-10-27 evening, Claude Code): device PASS (agent-observed) —
  `python tools\release\run_phone_suite.py --output logs\phone-gecko159-catchup` on
  GeckoView 159: 150/150 tests (incl. `ShieldReconnectTest`, `DownloadsTest`,
  `YouTubeMediaControlsTest`), 16/16 server audits (incl. `youtube_controls`), restart 1/1,
  owner profile unchanged; debug profile's `extensions.json` shows Shield `active=true`
  afterwards.
- Fixing commit: `972530c`.

**Previous summary (2026-10-25):** none. BUG-035 and BUG-045 Verified/Closed on 2026-10-25
(Claude Code) with device evidence: BUG-045's mechanism reproduced on demand and its
mitigation proven; BUG-035 localized to the engine (no app or test defect; residue
tracked as GAP-GK-9). BUG-005 owner-confirmed closed on 2026-10-25. BUG-072 is
Verified/Closed with host and focused phone evidence; see below.

### BUG-072 — Phone-suite runner can succeed without current test-result evidence
- Severity: medium (verification tooling); found 2026-10-25 during catch-up.
- Status: Verified/Closed (host + live phone runner, 2026-10-25).
- Device/build: host reproduction with fake ADB/Gradle; current Pixel 9a / Android 17,
  SDK 37, GeckoView 158.0.20261021001945, personal release 0.1.2 unaffected.
- Repro: all mocked commands return exit 0 but no instrumentation XML exists;
  `run_phone_suite.py` exits successfully with `tests: null`.
- Expected: require fresh, nonempty, internally consistent passing XML for each batch.
- Actual: XML is optional; prior files can be reused, multiple files overwrite one
  another in the summary, and the HTTP restart batch checks no XML at all.
- Root cause: command exit codes substitute for instrumented-test evidence.
- Files: `tools/release/run_phone_suite.py`, `test_phone_suite_results.py`.
- Patch: `tools/patches/BUG-072-phone-suite-evidence.py`.
- Live format follow-up: `tools/patches/BUG-072-agp-testsuites.py`.
- Fix: require fresh XML, reconcile testcase identities/counters, aggregate reports,
  and validate/preserve automatic restart results separately. Record PASS/FAIL/errors.
- Verification: mocked missing-XML regression FAIL before fix → PASS after. First
  live accessibility run had 6/6 passing tests but validator refused AGP's
  `<testsuites>` wrapper. Added parent/child counter validation and four format
  regressions; the corrected live rerun is PASS, 6/6, profile unchanged. Retained
  full 143/143 (40 classes) and restart 1/1 XML validate. All 143 host tests PASS,
  including 18 evidence regressions. Both patches applied, then verified no-op.
  Corrected runner: accessibility 6/6, search 4/4, HTTP restart 1/1 + audit, all
  with fresh XML and PASS summaries. Four profile files unchanged across all batches.
- Fixing commits: `a86db9a`, `8182b16` (AGP format follow-up).

Claude Code catch-up (2026-10-23 evening): no new defect. The phone's crash buffer
holds four 0.1.0 release crashes (15:42–15:45, map id `6ce0ed75…`), all the already
fixed BUG-066; none since 0.1.1 was installed at 16:45. The portrait Tools menu
(`dcce26b`) is a feature request, not a bug; its one test-only misstep (merged-button
semantics hid `shield_status` from FoundationLaunchTest) was fixed before commit.

Claude Code audit (2026-10-23) of Codex `05a1696`…`036832e`: app changes (Gecko
158.0.2 security update, SnakeYAML keep rule, tests) reviewed; three tooling defects
below, all Verified/Closed with before/after host evidence. No product defect found.

### BUG-071 — Gecko provenance tool cannot verify Android-only engine releases
- Severity: low (release provenance tooling/docs); found 2026-10-23, audit of `05a1696`.
- Status: Verified/Closed (automated + live upstream evidence).
- Device: host only; shipped engine GeckoView 158.0.20261021001945 (Firefox for Android 158.0.2).
- Repro: `gecko_provenance.py` on a HEAD inventory → `ABORT: Unreviewed Gecko notice source`.
- Expected: the shipped engine's revision mapping and Mozilla signatures verify.
- Actual: the tool accepted only a desktop `FIREFOX_…_BUILD` notice tag and fetched the
  KEY/SHA256SUMS of a desktop release folder. 158.0.2 is Android-only: the notice correctly
  pins git `08d23041…`, hg tags are `FIREFOX-ANDROID_158_0_2_*`, and archive.mozilla.org
  has no desktop KEY/SHA256SUMS/source tarball for it. The provenance doc described the
  previous engine only.
- Root cause: tool and doc not re-run in the Gecko bump routine.
- Patch: `tools/patches/BUG-071-android-only-gecko-provenance.py`; regressions
  `tools/release/test_gecko_android_release.py`.
- Fix: accept a notice that pins the exact commit (must equal hg `git_commit`); take the
  build tag from hg (desktop preferred) and cross-check it on GitHub; KEY from the base
  release folder (fingerprints still pinned); record "no desktop tarball" and refuse
  `--engine-source` for Android-only releases. Desktop evidence format unchanged.
- Verification: before ABORT; after hg ↔ lando ↔ GitHub `FIREFOX-ANDROID_158_0_2_BUILD1`
  agree on `08d23041…`, 4/4 Mozilla signatures (POM, module, sources JAR, shipped AAR),
  index `f10916f4…` re-verifies offline; retained 158.0 desktop evidence (`6a9217b1…`,
  tarball re-scan) still identical; `--engine-source` refused without creating output.
- Commits: introduced `05a1696`; fixed `2142e26`

### BUG-070 — Release harness discards unapproved-endpoint evidence
- Severity: low (release verification tooling); found 2026-10-23, audit of `05a1696`.
- Status: Verified/Closed (automated).
- Repro: `uid_sockets()` with `Watch-UidSockets.ps1` exit 3 (its documented "UNAPPROVED
  endpoints found" result).
- Expected: run fails with the endpoint list in `acceptance.json`.
- Actual: `UID socket sampler failed or produced no summary`; the report keeps no
  `self_traffic` lines, so a real leak would be recorded without its address evidence.
- Root cause: `05a1696` required exit 0 to reject sampler crashes, but 3 is a finding.
- Patch: `tools/patches/BUG-070-uid-sampler-evidence.py`.
- Fix: accept exactly (exit 0, 0 unapproved) or (exit 3, >0 unapproved); anything else fails.
- Verification: new `UidSamplerTest` fails on the committed harness, passes after.
- Commits: introduced `05a1696`; fixed `2142e26`

### BUG-069 — Signing and phone-suite safety checks vanish under `python -O`
- Severity: medium (signing-key and owner-profile safety, host tooling); found 2026-10-23.
- Status: Verified/Closed (automated).
- Repro: compile `sign_personal_apk.py` / `run_phone_suite.py` with optimization:
  0 of the guard messages remain ("Signing key must be outside the repository",
  "Protected owner files changed", …). `.gitignore` also did not cover `*.p12`.
- Expected: guards always run; PKCS#12 keys can never be staged by accident.
- Actual: all guards were `assert` statements; with `-O` a key + plaintext password file
  could be created inside the repository, and owner-profile/device checks were skipped.
- Patch: `tools/patches/BUG-069-explicit-safety-checks.py`; regression
  `tools/release/test_safety_guards.py` (no `assert` in any non-test release tool;
  signing patterns ignored).
- Fix: explicit `require()` checks (raise `SystemExit`); `*.p12`/`*.pfx` git-ignored.
- Verification: guards present 2/2 at optimization 0 and 1; `git check-ignore` covers both.
  The existing key stays outside the repo (unchanged); nothing was re-signed.
- Commits: introduced `05a1696`; fixed `2142e26`

Current audit (2026-10-23): signed personal APK passes bounded release phone
acceptance. Full debug tests 135/135; all 15 server audits pass after BUG-068's
expanded seek audit. BUG-035/045 remain non-reproducing test investigations;
live-service YouTube ad behavior and audio audibility retain their evidence limits.
Fixing commits: BUG-062/063 `05a1696`; BUG-064/065/066 `68a9524`;
BUG-067 `c00b605`; BUG-068 `5ef1917`.

### BUG-068 — Media server audit assumes the old four-seek test sequence
- Severity: low (test tooling); found 2026-10-23 after the expanded rapid-seek test.
- Status: Verified/Closed (retained phone server evidence + host regressions).
- Repro: 135/135 instrumentation PASS but auditor expects fourth seek at 35s;
  new test deliberately performs six further forward/reverse pairs before pausing.
- Fix: require every reversal and final paused seek, allowing coalesced duplicate
  20s base seeks. Wrong distances or missing reversal/pause targets still fail.
- Patch: tools/patches/BUG-068-rapid-seek-audit.py; tests test_rapid_seek_audit.py.
- Raw failing audit kept; corrected audit passes against the same unmodified server log.

### BUG-067 — Release readiness parser misses shortened Activity names
- Severity: low (verification tooling); found 2026-10-23 on Pixel 9a / Android 17.
- Status: Verified/Closed (release phone, 2026-10-23).
- Repro: Android logs `Fully drawn com.voidhorizon.browser/.MainActivity: +857ms`;
  harness requires the fully qualified Activity and records no readiness result.
- Fix: accept both exact full and same-package shortened component forms.
- Patch: tools/patches/BUG-067-release-drawn-component.py.
- Regression: shortened release name parses; debug package cannot match it.

### BUG-066 — R8 release crashes in SnakeYAML initialization
- Severity: high (release cannot launch); found 2026-10-23 on Pixel 9a / Android 17.
- Status: Verified/Closed (release phone, 2026-10-23).
- Repro: install first signed R8 APK, launch release MainActivity.
- Actual: ExceptionInInitializerError from Gecko DebugConfig.fromFile, caused by
  TypeDescription.getPackage().getName() with a null Package.
- Evidence: map-id 6ce0ed75…; mapping resolves mz2 to org.yaml.snakeyaml.TypeDescription.
- Root cause: default-package repackaging breaks the library's package reflection.
- Fix: keep SnakeYAML class names, allowing unused code shrinking/optimization.
- Patch: tools/patches/BUG-066-snakeyaml-package.py; automated release startup is regression.

### BUG-065 — Licence test requires a friendly tag instead of an exact source revision
- Severity: low (test tooling); found 2026-10-23 on Pixel 9a / Android 17.
- Status: Verified/Closed (135/135 final phone run, 2026-10-23).
- Repro: full run 134/135, LicencesTest.kt:54 rejects the generated Gecko source URL.
- Expected: allow a reviewed upstream tag or exact 40-character Git revision.
- Fix: constrain the assertion to the upstream repository/path and either identity form.
- Patch: tools/patches/BUG-065-notice-source-revision.py. Notices themselves were valid.

### BUG-064 — APK preflight rejects case-distinct Android resources
- Severity: low (release tooling); found 2026-10-23 on the first real R8 APK.
- Status: Verified/Closed (host integration).
- Repro: inspect APK with AAPT resources res/zR.png and res/zr.png; false rejection.
- Root cause: applied Windows case-folding restrictions to Android ZIP resources.
- Fix: exact duplicates still rejected; case-distinct res/ members accepted without
  extraction; non-resource case collisions remain rejected.
- Patch: tools/patches/BUG-064-apk-resource-case.py.
- Verification: regression cases plus signed APK PREFLIGHT_PASS_DEVICE_NOT_RUN.

### BUG-062 — Release acceptance allowed missing measurements
- Severity: medium (verification tooling).
- Found: 2026-10-23, audit of bdb41cc.
- Status: Verified/Closed (release phone, 2026-10-23).
- Repro: startup ready_ms=None or PSS with no processes still returned release success.
- Root cause: measurements recorded without validating presence; socket command exit ignored.
- Fix: reject incomplete startup/PSS and nonzero socket sampler exit.
- Patch: tools/patches/BUG-062-release-measurements.py.
- Tests: tools/release/test_release_measurements.py; complete release startup/PSS
  and zero-unapproved socket measurements in phone-final2/acceptance.json.

### BUG-063 — Bundled Gecko predates October security fixes
- Severity: high (upstream security update).
- Found: 2026-10-23; Mozilla MFSA 2026-116 (Android 158.0.2), MFSA 2026-111.
- Status: Verified/Closed (135/135 debug + production release phone, 2026-10-23).
- Fix: GeckoView 158.0.20261021001945, same declared dependencies; 24/24 prefs present.
- SCM: e4ce606692cd81e6898547e2edd7c552fefcbb04; Git 08d23041955657e661eef22c8fdc967735300233.
- Patch: tools/patches/gecko-bump-158-security.py; regenerated offline notices.
- Original evidence remains historical; native source/binary reproduction is unproven.

## Open bugs

- **2026-10-19 release acceptance harness:** no product defect; next free ID stays
  **BUG-062**. Two defects in the new, uncommitted harness were found on the phone and
  fixed before commit (not tracked as product bugs; see `docs/RELEASE-ACCEPTANCE.md`).
  Engine/list limit noted: EasyList disables generic cosmetics on loopback hosts.

- **2026-10-19 Maven/Gecko source provenance:** no product defect; next free ID stays
  **BUG-062**. Upstream notes (not app bugs): Mozilla revoked its 2025 release signing
  subkey on 2026-08-06 and signs with a new one (GeckoView 158 uses the new subkey;
  `gecko_provenance.py` pins it); 12 older androidx artifacts publish no PGP signature.
  Generated/vendored classes without published source are itemized in
  `docs/MAVEN-GECKO-SOURCES.md`.

- **BUG-061** Verified/Closed (low, test tooling): landscape fixture moved 8719 → 8720;
  8719 stays never-listened so LoadErrorTest/HistoryTest and LandscapeLayoutTest can share a run.
  Proven end-to-end: full suite 135/135 + 15 audits + restart 1/1 in one session.
- **BUG-060** Verified/Closed (low, host release tooling): candidate preflight accepts
  AGP's generated ART baseline-profile pair; any other unexpected asset still fails. 76/76.
- **2026-10-19 Claude Code audit** of Codex `3099e4a`…`8ee19c6`: app changes (BUG-054/055/056)
  re-verified on the phone, 12/12 + server audit 5/5; two tooling defects above. No open product bug.

- **BUG-059** Verified/Closed (low, host release tooling): hard-link targets now
  receive POSIX normalization before the commit-root containment check; 75/75 PASS.
  Archives are never extracted/followed; no phone/app effect.

- **2026-10-18 npm upstream acquisition:** no new product defect found; next free
  ID is **BUG-060** after the host-tooling BUG-059 fix. Six archives inspected,
  75/75 host tooling tests PASS.
  Generated-output correspondence and remaining Maven/Gecko sources are release
  preparation gaps (`docs/NPM-SOURCE-ACQUISITION.md`), not observed browser defects.

- **BUG-058** Verified/Closed (low, documentation): Maven licence
  totals conflated shipped components and version platforms; source inventory reconciles them.

- **BUG-057** Verified/Closed (low, test tooling): fullscreen fixture waits for
  focus, IME dismissal, painted content and target bounds; phone 1/1 PASS.

- **BUG-056** Verified/Closed (medium, landscape layout): compact controls;
  20/20 related phone regressions, two server audits and unchanged profile hashes.

- **2026-10-18 source-bundle preparation:** no new product defect found; next free
  ID remains BUG-056. Archive/rebuild tooling verifies pinned inputs and records
  missing upstream sources explicitly (`docs/SOURCE-BUNDLE.md`). Initial npm
  `EPERM` was a restricted-host environment failure; offline host validation passed.

- **BUG-055** Verified/Closed (device, low, address UI): initial `about:blank`
  preserves a submitted address queued at startup; before/after regression and final 130/130 PASS.

- **BUG-054** Verified/Closed (device, high, privacy): startup permission failures
  keep navigation blocked with Retry; focused 4/4, final 130/130 + 15 audits PASS.

- **BUG-053** Verified/Closed (device, low, test tooling): connected runs restored and loaded the
  owner's saved selected tab (a real History visit, the owner's cookies on the wire) and left
  `example.com` visits. The guard now sets saved tabs aside for the run; full suite 123/123.

- **BUG-052** Verified/Closed (device, medium, regression from `11d77db`): private tabs refused
  every `http://` address/link; Shield 0.5.1 upgrades them. Full suite 123/123 + 14 audits PASS.

- **BUG-051** Verified/Closed (device, HTTP feature): warning lifecycle and History
  title races fixed; only a successful HTTP page commits the buffered location.

- **BUG-050** Verified/Closed (device, high, privacy): Gecko's
  default-context HTTP exception also allowed the origin in private tabs without
  private consent. Context workaround failed; private HTTP exceptions disabled with
  native/request guards. Full suite and zero-arrival private transport audit PASS.

- **Engine findings 2026-10-15:** GAP-GK-7 (HTTP exception is origin/session-scoped,
  not one navigation) and GAP-GK-8 (conditional anonymous HTTP timeout probe).
  Source-audited and phone-verified; session expiry and zero timeout probes PASS.
  See `docs/HTTP-EXCEPTIONS.md` for the remaining engine limitations.

- **BUG-049** Verified/Closed (test tooling): rejected performance backups never restore;
  native failures abort, and staged restores validate before replacement. 25/25 mock
  cases plus successful phone run with four profile hashes unchanged.

- **BUG-048** Verified/Closed (device, low, test tooling): the private recovery test now waits for
  the recovery reload, and the audit requires it to arrive in a fresh private context.

- **BUG-047** Verified/Closed (device, medium, privacy): private download names show only in
  private tabs and end with the private session; a pending private offer is declined at last close.

- **BUG-042** Verified/Closed (device): responsive controls and bounded scrolling chrome.
- **BUG-043** Verified/Closed (device): standard selected-tab semantics.
- **BUG-044** Verified/Closed (device, test tooling): Activity orientation/configuration restored explicitly.
- **BUG-045** Investigating (test tooling; product cause unconfirmed): first cold test queried a replacement composition before any semantics root was available.
- **BUG-046** Verified/Closed (device, test tooling): touch-target assertions use measured size and separate visibility checks.

- **BUG-041** Verified/Closed (device): fixture runs now restore the owner's exact download journal.

- **BUG-040** Verified/Closed (device): active-to-completed list transition uses stable section snapshots and separate keys.

- **BUG-038** Verified/Closed (device): status retention keeps active downloads cancellable.
- **BUG-039** Verified/Closed (device, test tooling): cleanup removes only exact newly created files.

- **BUG-037** (low, test tooling) Verified/Closed (2026-10-14) — `patch_support` reported a
  pending deletion as "Already applied" and wrote nothing.

- **BUG-036** Verified/Closed (device, 2026-10-14) — Gecko kept a permanent record of every
  site-permission answer; the app now removes them at startup, after answers and on commit.

- **BUG-032/033/034** Verified/Closed (device) — queued-navigation consent,
  fixture acknowledgement and Android-stage callback lifetime fixed in the new slice.
- **BUG-035** Investigating (test tooling; product cause unconfirmed) — one full
  run timed out loading the shared search fixture; isolated SearchSubmissionTest 4/4.

- **BUG-031** Verified/Closed (device, 2026-10-14) — the self-traffic socket check now samples on the
  phone and caught the easylist.to list download it had missed.

- **BUG-030** Verified/Closed — recovery now closes the replaced GeckoSession;
  simulated callback regression and private cleanup verified on the phone.

- **BUG-029** Verified/Closed (phone controller route): six repeated rapid reversals
  and server-observed positions pass; audible playback is a separate sensory limit.
- **BUG-023** Verified/Closed (posted notification identity): actual active notification
  uses the horizon resource on the phone; OEM lock-screen styling is not asserted.

BUG-019 through BUG-022 are Verified/Closed after the 48/48 phone suite and
fixture audits. BUG-025 is Verified/Closed (device, 2026-10-13); BUG-024 and
BUG-026 are Verified/Closed (owner-confirmed, 2026-10-13); BUG-027 and BUG-028
are Verified/Closed (device, 2026-10-13). BUG-005 still
awaits owner confirmation in everyday YouTube use.
Older next-free counters below are historical; use the counter at the top.

Feature requests are not bugs; they are queued in HANDOFF §7.

### BUG-061 — Landscape fixture listens on 8719, the port refused-connection tests need closed
- Severity:     low (test tooling; app behavior unaffected)
- Status:       Verified/Closed (device, test tooling)
- Found:        2026-10-19, Claude Code audit of Codex `6436554` (BUG-056 slice)
- Device:       Pixel 9a / Android 17 (SDK 37) / debug build of `8ee19c6` app code
- Repro:        Follow docs/ACCESSIBILITY.md (start `landscape_server.py`, map 8719), then
                run the full connected suite, or `LoadErrorTest` / `HistoryTest` with it.
- Expected:     One full connected run can pass every class.
- Actual:       `LoadErrorTest` and `HistoryTest` require `localhost:8719` to refuse the
                connection (HANDOFF §8 reserves 8719 as never-listened); the landscape
                fixture answers there, so those checks fail while `LandscapeLayoutTest`
                fails without it. Codex ran only focused 20/20, so this never surfaced.
- Evidence:     `LoadErrorTest.kt` header comment; `HistoryTest.kt` refused-visit step;
                `landscape_server.py` bound 127.0.0.1:8719.
- Files:        `tools/fixtures/landscape_server.py`, `LandscapeLayoutTest.kt`,
                `docs/ACCESSIBILITY.md`
- Root cause:   New fixture took the reserved port without checking the port registry.
- Patch script: `tools/patches/BUG-061-landscape-fixture-port.py`
- Fix:          Landscape fixture and test move to 8720; 8719 stays never-listened.
- Verification: device PASS (agent-observed, 2026-10-19). Before: with a loopback
                listener mapped on 8719 (the old setup), `LoadErrorTest` FAILED (20 s
                timeout, no refused-connection notice). After, with the landscape fixture
                on 8720 and 8719 closed: LandscapeLayoutTest 5/5, LoadErrorTest 1/1,
                PermissionStartupTest 4/4, QueuedAddressTest 1/1, FullscreenTest 1/1;
                landscape server saw one document + scroll on 8720. Patch re-run no-op.
                Four profile hashes unchanged; all mappings/listeners removed.
                End-to-end (2026-10-19): unfiltered full connected suite with all six
                fixture servers (8711–8718 + 8720 mapped, 8719 closed and unmapped)
                **135/135**, all 15 server audits PASS, HTTP restart batch 1/1 + audit PASS.
- Commits:      introduced `6436554`; fixed `a480887`

### BUG-060 — Candidate preflight rejects AGP's generated ART baseline profile assets
- Severity:     low (host release tooling; fails closed, would block a real candidate)
- Status:       Verified/Closed (host tooling, automated evidence)
- Found:        2026-10-19, Claude Code audit of Codex `4d59f85`
- Device:       Windows 11 / Python host tool; phone/app/engine not involved
- Repro:        `apk_assets()` on a release-shaped APK containing
                `assets/dexopt/baseline.prof` + `baseline.profm`.
- Expected:     A legitimate minified release candidate's asset set is accepted.
- Actual:       `APK asset set differs from reviewed main assets and pinned Gecko omni.ja`.
- Evidence:     `:app:mergeReleaseArtProfile` (text merge only; no dex, R8, signing or
                APK) produced 3,007 library profile rules, so AGP packages the pair in
                release. The debug APK's only non-app asset is `omni.ja` (debug has no
                profile), which is why the mock-only tests and debug check missed it.
- Files:        `tools/release/candidate_preflight.py`, `test_release_preparation.py`,
                `docs/RELEASE-PREPARATION.md`
- Root cause:   Asset allow-set modelled from debug output and mocks only.
- Patch script: `tools/patches/BUG-060-release-art-profile-assets.py`
- Fix:          Accept exactly that pair (both or neither, ≤ 4 MiB each, `pro\0` /
                `prm\0` magic); every other unexpected asset still fails. Report limit
                notes that generated profile content is not source-bound.
- Verification: automated PASS — scratch repro rejected before, accepted after; new
                regression (pair accepted; lone file, bad magic, empty, extra name
                rejected); host tests 76/76; patch re-run is a verified no-op. Real
                aapt2/apksigner parsing re-checked on the debug APK. No device scenario.
- Commits:      introduced `4d59f85`; fixed `a480887`

### BUG-059 — Source archive hard-link validation accepts a lexical root escape
- Severity:     low (host release tooling; archive inspection only)
- Status:       Verified/Closed (host tooling, automated evidence)
- Found:        2026-10-18, final review of `56fc5dd`
- Device:       Windows 11 / Python host tool; phone/app/engine not involved
- Repro:        Inspect a synthetic source TAR containing a regular file and hard-link
                target `repo-FULL_SHA/../../outside`.
- Expected:     Reject the escaping target before producing an inspection index.
- Actual:       Raw prefix check accepts the target. No link is extracted/followed.
- Evidence:     `tools/release/test_source_links.py`; six real archives contain no
                hard links (one internal symlink only), so retained evidence is unaffected.
- Files:        `tools/release/acquire_npm_sources.py`
- Root cause:   Symlink targets were normalized; hard-link targets used raw text.
- Patch script: `tools/patches/BUG-059-source-hardlink-normalization.py`
- Fix:          Normalize both link kinds before checking containment; keep every link
                unextracted/unfollowed.
- Verification: automated PASS — two escaping hard-link cases reproduced before fix;
                75/75 host tests pass after, including two new link regressions.
                Patch already-applied no-op verified; six archive inspections and full
                trusted index remain byte-identical offline. No device scenario applies.
- Commits:      introduced `56fc5dd`; fixed `e6fd6e6`

### BUG-058 — Licence documentation miscounts Maven licences and version platforms
- Severity: low (documentation; shipped notices and dependency versions are unchanged)
- Status: Verified/Closed (automated host evidence; documentation only)
- Found: 2026-10-18, source-provenance preparation
- Build/device: committed app snapshot 5cbddb9 / GeckoView 158.0.20261007201254;
  host-only finding, no phone action required.
- Repro: Resolve releaseRuntimeClasspath and compare its POM licence inventory
  with THIRD-PARTY.md's 116 Apache / 1 MPL / 4 proprietary count.
- Expected: Module totals, metadata-only platforms and shipped notice counts reconcile.
- Actual: 122 modules = 117 Apache + 1 MPL + 4 proprietary. Three Apache version
  platforms are excluded from notices, leaving 119 Maven notice components
  (114 Apache + 1 MPL + 4 proprietary). The old prose's Apache count was wrong.
- Evidence: `logs/provenance-release-deps.txt`, `logs/source-provenance/5cbddb9-registry.json`;
  current notice identities reconcile without changing app assets.
- Root cause/fix: Handwritten historical tally did not separate all three BOMs;
  corrected prose and added an inventory derived from the exact resolved modules.
- Files: docs/THIRD-PARTY.md; new tools/release/dependency_sources.py.
- Patch script: not required (documentation edit and new tooling files only).
- Verification: fresh release report/licence audit and source inventory reconcile;
  notices generator --check says current. 46/46 release-tool tests PASS. No app
  change or new device milestone; phone tests not applicable to this prose fix.
- Commit: `4d59f85` (corrected tally and verified provenance/preflight tooling).

### BUG-057 — Fullscreen test injects before the fixture window is ready
- Severity: low (test tooling / input safety; no product failure established)
- Status: Verified/Closed (device, agent-observed; test tooling)
- Found: 2026-10-18
- Device/build: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254;
  BUG-056 working tree.
- Repro: Run FullscreenTest after accessibility keyboard/rotation scenarios.
- Expected: Wait for this Activity's focused, keyboard-free, painted viewport;
  verify the target point lies inside it before injecting a user gesture.
- Actual: `IllegalArgumentException: Targeted input event injection ... was not
  directed at a window owned by ...`; Android rejected the event. No successful
  input into another app is established.
- Root cause: tapStage samples coordinates immediately after a title callback;
  no focus, IME, paint or target-bounds readiness check. The precise transient
  window receiving the rejected point is unconfirmed.
- Evidence: `logs/landscape/FullscreenTest.txt`, ignored device XML.
- Files/patch: FullscreenTest.kt; `tools/patches/bug-057-fullscreen-input-readiness.py`.
- Fix: Dismiss the app's IME; wait for its focused window and painted fixture;
  refresh coordinates and refuse an out-of-viewport target before injecting.
- Verification: device PASS (agent-observed), FullscreenTest **1/1**, including
  >98% viewport coverage and Back exiting fullscreen without navigation.
- Commits: `6436554` (test input guard and verified landscape milestone).

### BUG-056 — Landscape browser chrome leaves too little viewing and scrolling space
- Severity: medium
- Status: Verified/Closed (device, agent-observed)
- Found: 2026-10-18 (owner screenshots)
- Device: Pixel 9a, Android 17 / SDK 37; GeckoView 158.0.20261007201254;
  installed debug implementation 3099e4a, repository e34ad87.
- Repro: Open an ordinary page and rotate the browser Activity to landscape.
- Expected: The page occupies most of the usable height, with secondary tools reachable on demand.
- Actual: Address row, expanded Shield strip and two secondary tool rows consume
  most of the short window, leaving a narrow scrolling viewport.
- Evidence: Owner-supplied landscape screenshots (2026-10-18); private images remain untracked.
- Files: `ui/BrowserScreen.kt`; regression `LandscapeLayoutTest.kt`.
- Root cause: Portrait tool rows remain permanently expanded; the 65% chrome cap
  prevents complete starvation but still permits most page space to be consumed.
  During this fix, a narrow-window keyboard/inset transition could also satisfy a
  height-only compact heuristic. A 480dp minimum width now keeps those controls expanded.
- Patch script: `tools/patches/bug-056-landscape-chrome.py`.
- Fix: Collapse secondary actions in short, wide windows behind Tools; compact
  Shield status opens details. Hide tools/Back restores page space. Keep the editor
  and GeckoHost in place; fullscreen/Find retain Back priority and safety errors remain.
- Verification: automated lint/64 JVM tests/debug build PASS; final phone 5/5 PASS,
  including real scrolling/rotation, engine/editor retention, local 2x text, and
  established quiet-tone media state/stop. Existing accessibility 6/6, fullscreen
  1/1, Find 4/4 and address 4/4 PASS: **20/20** total. Both accessibility server
  audits PASS (one document each, all allowed controls, zero leaks). Final fixture
  screenshots inspected. All four saved-profile hashes unchanged. Separately,
  **owner-confirmed PASS (2026-10-18):** audible playback continues through
  portrait → landscape → portrait. Other audio scenarios are not upgraded.
- Commits: `6436554` (compact layout, regressions, fixture and verified docs).

### BUG-055 — Initial blank callback clears a queued navigation's visible address
- Severity: low (address UI; pending destination remains queued internally).
- Status: Verified/Closed (device, 2026-10-18).
- Found: 2026-10-18, Codex synthetic BUG-054 screenshot and source audit.
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254,
  working debug audit build based on `2830ecb`.
- Reproduction: open a new tab, submit a URL while startup navigation is blocked,
  deliver the new session's initial `about:blank` location callback.
- Expected: keep showing the submitted address until the queued page can load.
- Actual: `commitLocation(about:blank)` clears the visible address despite `pendingUrl`.
- Root cause: BUG-022's initial-blank guard covers restored addresses only.
- Affected: `browser/BrowserTab.kt`; regression `QueuedAddressTest`.
- Patch: `tools/patches/BUG-055-queued-address.py` (rerun is a verified no-op).
- Fix: extend the initial-blank guard to pending submitted URLs as well as restored URLs.
- Verification: QueuedAddressTest 1/1 FAIL before fix on the phone (visible target
  becomes empty), then 1/1 PASS after fix; all four protected profile hashes unchanged
  in both runs. Final unfiltered suite 130/130 and all 15 server audits PASS;
  final screenshot retains the queued address. The earlier comma-separated class selector
  ran only PermissionStartupTest (4 tests); it is not claimed as BUG-055 evidence.
- Commits: `3099e4a`.

### BUG-054 — Failed startup permission cleanup releases navigation
- Severity: high (privacy; conditional on a stale engine permission and a failed startup query).
- Status: Verified/Closed (device, 2026-10-18).
- Found: 2026-10-18, Codex full audit of `2830ecb`.
- Device/build: Pixel 9a / Android 17 / SDK 37; GeckoView 158.0.20261007201254;
  source finding in the debug/release shared code. No owner capability grant used.
- Reproduction: fail or stall `StorageController.allPermissions` at startup. Both its
  failure callback and the 5-second timeout invoke `done()`; BrowserEngine then sets
  `storedPermissionsCleared=true` and releases pending navigation.
- Expected: browsing stays blocked until stored app-answered permissions have been reset;
  show a bounded failure with a retry action. Shield bypass must not bypass this gate.
- Actual: failure is only logged and is indistinguishable from successful cleanup.
  A surviving ALLOW may therefore be answered inside Gecko without new page consent.
- Evidence: `StoredSitePermissions.clearAll` and `BrowserEngine.clearStoredPermissions`;
  deterministic phone fault-injection verification below. No real-site leak claimed.
- Affected: StoredSitePermissions, BrowserEngine, BrowserScreen, strings; regression tests.
- Root cause: completion callback carries no outcome; timeout/error call the success path.
- Patch: `tools/patches/BUG-054-permission-startup-fail-closed.py`.
- Fix: explicit Boolean outcome; query errors/null/synchronous failures/timeouts are
  failures, and timed-out callbacks cannot later succeed. BrowserEngine keeps its
  independent navigation gate shut and UI offers a real-query retry. No bypass via Shield.
- Verification: lint (0 errors, 7 warnings, 2 hints), 64 JVM tests and debug/test
  builds PASS. Focused phone regressions 4/4 and server audit PASS: each document
  arrives only after retry checkpoint, allowed controls present, blocked requests absent.
  Four owner profile hashes unchanged. Initial test run 0/4 was a new fixture checkpoint
  sent to the wrong port (404); corrected to existing third-party `/ok/` handler, then 4/4.
  Full suite 129/129 + 15 audits PASS before the final waiting-label/address follow-up;
  final unfiltered suite **130/130, 0 skipped**, all **15 server audits PASS**, plus
  restartScope **1/1** and expiry audit PASS. Four profile hashes unchanged across the
  full/restart batch. Final synthetic failure UI inspected: readable retry/status,
  truthful queued address and permission-wait placeholder. Corrected the earlier placeholder
  that blamed a ready Shield; the four focused permission tests passed the final wording.
  Consolidated source patch replay produces all four targets byte-identically;
  rerun no-op; mixed/missing anchors reject without writes. New tests are new files.
- Commits: `3099e4a`.

### BUG-053 — Connected test runs load the owner's saved tabs and leave real-site History visits
- Severity: low (test tooling; touches the owner's real profile and signed-in session).
- Status: Verified/Closed (see below).
- Found: 2026-10-15 night, Claude Code, profile hash check after the BUG-052 closing runs.
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254, debug build of
  `b4b4675`.
- Reproduction: owner's saved session has a real selected tab (here `m.youtube.com`, signed in).
  Record `files/profile/history.json` hash, run any connected test that starts `MainActivity`
  (seen with `HttpExceptionTest#restartScope` alone), compare.
- Expected: a test run leaves the owner's History as it was and never loads the owner's own pages.
- Actual: the run's first `MainActivity` restores the owner's tabs; the selected one loads for real
  (network request with the owner's cookies) and its History entry gains a visit (`m.youtube.com`
  lastVisited 21:34:07, inside the restart run started 21:33:48). Opt-in `vhRealSites` runs also add
  `example.com` visits that are never cleaned (entry now at 6 visits). No audio started (audio
  service history has no app player in that window); session/bookmarks/downloads bytes unchanged.
- Evidence: `logs/c53-profile-before.txt` vs. post-run hashes; History inspected by host and
  timestamp only.
- Root cause: `OwnerSessionGuard.snapshot` only copies `session.json`; it leaves the file in place,
  so the app restores it. `FixtureHistoryCleanup.isTestVisit` covers `a.example.com` but not
  `example.com`.
- Files: `app/src/androidTest/.../OwnerSessionGuard.kt`, `FixtureHistoryCleanup.kt`,
  `VoidHorizonApp.kt` (`tabsOrNull()`).
- Patch script: `tools/patches/BUG-053-owner-tabs-set-aside.py` (rerun: verified no-op).
- Fix: at run start the guard writes its cache copy with `fsync`, verifies it byte-for-byte and only
  then removes `session.json`, so the run's first Activity starts on a blank tab. Restore is
  unchanged (exact bytes, atomic) but uses `tabsOrNull()`/`mediaOrNull()` so it never creates the
  engine in runs without an Activity. Cleanup also removes `example.com` visits made during the run.
- Verification (2026-10-15 night, Pixel 9a): automated PASS — lint 0 errors / 7 warnings, 64 JVM
  tests, debug + test APKs. Device PASS — repro run alone (`HttpExceptionTest#restartScope` verify)
  1/1 + audit PASS with **all four** profile hashes unchanged (History changed before the fix); guard
  logged `snapshot: 143 bytes` / `written back (143 bytes)`. Full suite (`vhHttpFixtures` +
  `vhRealSites`) **123/123**, 14 audits PASS; session/bookmarks/downloads unchanged; History: 0
  entries touched since the run start, the stale test `example.com` entry removed (41 → 40). The one
  `m.youtube.com` visit added by the pre-fix run is left as is (owner's real entry).
- Status: **Verified/Closed** (device, 2026-10-15).
- Fixing commit: `cef2e84`.

### BUG-052 — Private tabs block http:// links to HTTPS-capable sites
- Severity: medium (private browsing loses HTTPS-only upgrades of ordinary http:// links).
- Status: Verified/Closed (device, 2026-10-15; see closing verification below).
- Found: 2026-10-15, Claude Code audit of Codex `11d77db` (BUG-050 private transport guard).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; debug build
  of `7840916`.
- Reproduction: open a private tab, enter `http://example.com/` (or tap any `http://` link).
- Expected: like normal tabs and private tabs before `11d77db`, HTTPS-only mode upgrades the
  request and `https://example.com/` loads. Plaintext HTTP is still never sent from private tabs.
- Actual: `PrivateTransport.blocked` denies every non-loopback `http://` top-level and frame
  request before Gecko can upgrade it, and the Shield extension cancels such subresources; the tab
  shows "HTTP exceptions are unavailable in private tabs".
- Evidence: new opt-in `PrivateHttpUpgradeTest` (real `example.com`, `vhRealSites=true`) **FAIL**:
  normal tab committed `https://example.com/`; private tab `notice expected null, but was
  PrivateHttpBlocked`. HttpExceptionTest only used fixture hosts that have no HTTPS at all.
- Root cause: BUG-050's guard treated "the URL is http://" as "plaintext will be sent". In
  private mode HTTPS-only upgrades such requests unless an exception exists; denying the
  http:// request (natively, before Gecko) and cancelling it (extension) removed the upgrade.
- Fix (`tools/patches/BUG-052-private-http-upgrade.py`, `BUG-052-shield-version.py`, then
  `npm run build`): the Shield extension **redirects** private non-loopback `http://` to
  `https://` for every request type (HTTPS-only without exceptions, also when a normal tab
  holds one) and still cancels `ws://`/unparsable URLs. Native top-level/frame navigation lets
  private `http://` through only while Shield is Active, else denies as before. The tab keeps
  the upgraded host:port so a failed HTTPS attempt shows the private-HTTP notice (reworded);
  only a committed web page ends it. Shield 0.5.0 → 0.5.1 so `ensureBuiltIn` reinstalls.
- Found during the fix (phone, temporary fixture-host-only trace, not committed): in a second
  private session the new tab's late initial `about:blank` page-stop arrived between the
  `http://` request and its `https://` redirect. Clearing the endpoint at any successful
  page-stop lost it (LoadFailed INSECURE_CONNECTION, 3/3 runs); clearing on commit fixed it.
- Files: `PrivateTransport.kt`, `BrowserTab.kt`, `strings.xml`, `tools/shield/src/private-transport.js`,
  `tools/shield/src/background.js`, bundled `assets/shield/background.js`, both Shield
  manifests; tests `PrivateTransportTest` (4), `private-transport.test.mjs` (3),
  `HttpExceptionTest.privateRefused`, new `PrivateHttpUpgradeTest`.
- Verification (2026-10-15, Pixel 9a): automated PASS — lint 0 errors, 64 JVM tests, debug
  build, Node 30/30; patch scripts replayed on a clean `7840916` worktree reproduce all ten
  source targets byte-for-byte and rerun as no-ops. Device PASS — `PrivateHttpUpgradeTest` 1/1
  (normal **and** private commit `https://example.com/`); `HttpExceptionTest` 3 consecutive
  runs 4/4 with `verify_http_exceptions.py` all PASS (private runs: zero plaintext documents,
  frame/image/script/fetch/WS arrivals 0, on the final build); `PrivateTabsTest` 7/7 with
  `verify_private_tabs.py` PASS. PrivateHttpUpgradeTest and PrivateTabsTest ran on the first
  fix build (same transport change, before the failure-notice refinements). The first full-suite
  attempt was stopped by Claude Code for low PC memory (no result).
- Closing verification (2026-10-15 night, Pixel 9a / Android 17, debug build of `b4b4675`, APK
  byte-identical to the installed one): device PASS — full `connectedDebugAndroidTest` with
  `vhHttpFixtures=true` + `vhRealSites=true` **123/123** (includes `PrivateHttpUpgradeTest` and all
  four `HttpExceptionTest` cases); all 14 `verify_*.py` audits against one start time PASS (private
  HTTP arrivals 0); fresh-process `HttpExceptionTest#restartScope` verify stage 1/1 and
  `--restart-verify` audit PASS (anonymous root probes 0). Owner session/bookmarks/downloads
  hashes unchanged; History changed (BUG-053).
- Status: **Verified/Closed** (device, 2026-10-15).
- Fixing commit: `b785292`.

### BUG-051 — HTTPS warning state races page-start callbacks
- Severity: medium (trusted warning lifecycle/history correctness).
- Status: Verified/Closed (device, 2026-10-15).
- Found: 2026-10-15, focused HTTP phone run, two cases fail "no trusted error document".
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254;
  uncommitted HTTP feature working tree.
- Reproduction: load an HTTP-only fixture after another tab/case; observe NO_SECURE_VERSION
  notice while httpWarning is false. The warning still renders in Gecko, but native chrome
  duplicates it and its committed-location guard is no longer reliable.
- Expected: warning state lasts until a real navigation replaces the error document.
- Actual/root cause: onPageStart clears the flag for any non-data URL. Error-document
  callback ordering/URL reuse makes this too broad; the ordinary failed URI can arrive late.
- Files: BrowserTab.kt, regression HttpExceptionTest.warning (also checks no History visit).
- Patch: tools/patches/BUG-051-http-warning-lifecycle.py.
- Fix: keep warning state through page-start/load-request notifications; clear at a
  successful engine page-stop after buffering the HTTP location, or trusted app
  navigation. Location alone is insufficient: the error document can report the
  original HTTP location. Earlier page-start/request/location mitigations raced.
  Final patch `BUG-051-http-warning-success.py` uses engine success, with bounded
  URL-free synthetic-fixture diagnostics. `BUG-051-http-history-title.py` also prevents
  the deferred new title from renaming the preceding real History entry.
  Verification: focused class 4/4 and HTTP server audit PASS. An earlier full run
  was 121/122 and exposed the location-only mitigation; final full run 122/122,
  all 14 server audits PASS. Warning adds no visit and leaves the preceding entry's
  title intact. Restart check 1/1 plus zero-arrival audit PASS.
- Fixing commit: `11d77db`.

### BUG-050 — Normal HTTP exception also applies to default-context private tabs
- Severity: high (transport consent crosses browsing modes; feature not yet shipped).
- Status: Verified/Closed (device, 2026-10-15).
- Found: 2026-10-15, HTTP exception focused device run.
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254;
  owner-approved HTTP feature working tree on `5756d5c`.
- Reproduction: allow HTTP on one controlled origin in a normal tab; open the same
  origin in a new private tab without tapping its HTTP action.
- Expected: private mode needs its own explicit HTTP consent.
- Actual: private document arrived at the fixture server immediately, with no warning.
- Evidence: focused run case `normalScopeAndPrivateIsolation` times out at the private
  warning (`HttpExceptionTest.kt:115`); server log has `/page?run=httpprivate` before
  any private consent checkpoint. Normal consent/reload/second tab and other-origin
  warning already worked. No real HTTP site was used.
- Root cause: Gecko PermissionManager's `kStripOAPermissions` deliberately includes
  `https-only-load-insecure` and strips BOTH privateBrowsingId and userContextId.
  A separate private session context was tried and failed on the phone; removed.
- Affected files: BrowserTab.kt, PrivateTransport.kt, Shield background and guard;
  new HttpExceptionTest regression. TabManager's attempted context change was removed.
- Fix: HTTP exception action is normal-only. Native private top/frame navigation denies
  ordinary HTTP/WS; the built-in extension also denies every private unencrypted
  request type before filter readiness/site-Off handling. Secure protocols and existing
  loopback fixtures remain supported. These transport denials are not ad-filter counts.
- Patches: `BUG-050-private-http-context.py` (failed approach, safely superseded),
  `BUG-050-private-http-transport.py` (final boundary), under tools/patches.
- Verification: focused normal/private case PASS; final full suite 122/122 and all
  14 server audits PASS, including native private cookie/storage lifecycle tests.
  Private frame/image/script/fetch/WS arrivals all zero. Normal consent stays scoped
  to origin/port, and restart check 1/1 plus server audit PASS.
- Fixing commit: `11d77db`.

### BUG-049 — Performance cleanup restores a backup rejected by its own integrity check
- Severity: high (test tooling; saved normal-tab data can be overwritten on a failed backup).
- Status: Verified/Closed (automated failure paths + device successful restore, agent-observed).
- Found: 2026-10-15 (Codex catch-up, source review and isolated mock-ADB reproduction).
- Device/build: source at `82b2ca1` (tool introduced in `5dcb198`); Windows PowerShell,
  mock transport only. Connected Pixel 9a / Android 17 SDK 37, GeckoView
  158.0.20261007201254 was not used for this reproduction.
- Reproduction: run the actual `tools/perf/Measure-Performance.ps1` with a fake ADB that
  starts with an original session, makes the backup copy report success but contain a
  different hash, and emulates only the script's preflight/copy/hash operations.
  Local harness: `.\logs\catchup-perf-backup-repro.ps1`; shim:
  `logs/catchup-perf-fake-adb.ps1`. No real ADB process is invoked.
- Expected: backup mismatch aborts while leaving the original untouched, as the script's
  "Session backup does not match; nothing removed" error promises.
- Actual: `finally` sees the backup exists, copies it over `files/profile/session.json`,
  then detects the mismatch. The original is already overwritten; the final exception
  also masks the initial rejection. Mock copy trace proves backup-to-original occurred
  before any measurement or removal of the original session.
- Root cause: cleanup treats existence as sufficient to restore; it does not track whether
  the backup was validated or whether the original session was actually set aside.
- Affected file: `tools/perf/Measure-Performance.ps1` (backup-validation and finally blocks).
- Patch: `tools/patches/BUG-049-performance-session-safety.py` (verified idempotent).
- Fix: new `tools/perf/OwnerSession.ps1` tracks validated backup/original absence and removal
  attempts. No restoration after backup rejection; all ADB exits checked; explicit file-probe
  answers distinguish absence from transport failure. Restore validates the backup again,
  stages beside the destination, validates that copy, renames, checks final hash, then removes
  the backup. Failed recovery retains evidence and reports both original and recovery errors.
  Recovery requires an authorized target but no unlocked screen; it refuses to interrupt media.
- Original verification: **automated PASS (defect reproduced)** with synthetic in-memory files;
  original becomes `corrupted-backup-hash` and the script throws "Restored session does
  not match". No real profile change or data loss observed in the reproduction.
- Fix verification: `.\tools\perf\tests\Test-PerformanceSafety.ps1` **automated PASS 25/25**
  (actual measurement script, fake ADB/in-memory bytes, no sleeps/phone operations): corrupt/
  partial backups, hash/probe errors, stale recovery files, removal failures before/after
  taking effect, failed/corrupt staged copies, rename/hash/cleanup failures, simultaneous
  measurement/recovery errors, changed backup, absent original and screen lock during run.
- **device PASS (agent-observed):** Pixel 9a / Android 17 SDK 37, USB 80%, existing debug
  build/GeckoView unchanged. `Measure-Performance.ps1 -ColdRuns 1 -HotRuns 1 -IdleSeconds 1`
  completed and restored saved tabs SHA-256-identically; bookmarks/downloads/history hashes
  also unchanged, no recovery files remain. App left stopped. Cold 950 ms, ready 2135 ms,
  hot 42 ms (single smoke sample, not a new benchmark). No corrupt backup injected on phone.
- Fixing commit: `7b9192f`.

### BUG-048 — Private recovery audit depends on whether the recovery reload beat the tab close
- Severity: low (test tooling; product behaviour correct).
- Status: Verified/Closed (device, agent-observed; test tooling).
- Found: 2026-10-15 (Claude Code, full suite 118/118 for the performance slice; audit FAIL).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; `fd3b609` + perf working tree.
- Reproduction: full connected suite, then `python tools\fixtures\verify_private_tabs.py --since-file …`.
- Expected: deterministic audit of `PrivateTabsTest#privateRecoveryPreservesModeAndReleasesTheReplacedSession`.
- Actual: `FAIL priv…recover: documents=2 reports=1`. The same audit passed (1 document) in this
  session's earlier full run and in Codex's runs. Server log: the second `/private/storage.html`
  request is the recovery reload in the replacement session, with `private_cookie=empty`.
- Root cause: `recoverFromCrash()` always reloads the last address in a new session (intended). The
  test waits only for `!loading`, which can hold before the replacement starts loading, then closes
  the tab; whether the reload reaches the server first is a race. The auditor hard-codes 1 document.
- Files: PrivateTabsTest.kt, tools/fixtures/verify_private_tabs.py.
- Patch: tools/patches/BUG-048-private-recovery-waits-for-reload.py.
- Fix: the test also waits until the replacement session's fresh Shield binding reports the
  reloaded page. The auditor requires exactly 2 documents for `recover` (1–2 page reports), the
  second without the private cookie the first load set — proving recovery used a new private
  context — and now lists `recover` among the required scenarios.
- Verification: patched auditor PASSes the failing run's log (2 documents). `PrivateTabsTest`
  3 consecutive phone runs 7/7, each audit `recover: documents=2 reports=2 cookie=empty` PASS.
  Patch rerun: idempotent no-op. (The 118/118 full run preceded this test-only change.)
- Fixing commit: `fe17fcf`.

### BUG-047 — Private download metadata outlives the private session and shows in normal tabs
- Severity: medium (privacy: private-session data visible outside it; no disk persistence).
- Status: Verified/Closed (device, agent-observed).
- Found: 2026-10-15 (Claude Code, audit of Codex `effc7f1`; the status card dates from
  `12bd958` and private tabs from `a100041`, so the gap predates the downloads list).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; debug build of `823f993`.
- Reproduction: open a normal and a private tab; in the private tab load
  `localhost:8711/download/report.txt`, tap Download; switch to the normal tab. Then close the
  last private tab. Second case: close the last private tab while the private Download prompt is pending.
- Expected: private download names appear only in private tabs; finished private items and a
  pending private offer are forgotten when the last private tab closes (the saved file stays in
  Download, as `docs/PRIVATE-TABS.md` discloses).
- Actual: the normal tab's status card shows "report.txt saved" from the private tab, and it stays
  after the last private tab closes, when `FLAG_SECURE` is lifted (so it can appear in Recents
  previews/screenshots). The private offer stays pending after its session is gone and could still be saved.
- Evidence: new `PrivateDownloadsTest` on the phone before the fix, **FAIL 0/2**: "private download
  name shown in a normal tab expected:<0> but was:<1>"; "private offer outlived its session expected
  null". Local XML `logs/bug047-before/`.
- Root cause: `DownloadStatus` shows `items.firstOrNull()` regardless of the selected tab's mode, and
  nothing tells `DownloadController` when the private session ends.
- Files: ui/DownloadsUi.kt, ui/BrowserScreen.kt, download/DownloadController.kt, browser/TabManager.kt;
  regression `PrivateDownloadsTest` (2 tests).
- Patch: tools/patches/BUG-047-private-downloads-end-with-session.py.
- Fix: `DownloadStatus` shows the newest item of the selected tab's mode. `TabManager.close` calls
  `DownloadController.endPrivateSession()` when the last private tab closes: a pending private offer is
  declined (stream closed, nothing saved), finished private items are dropped, and running private
  transfers are marked to be forgotten when they end (their Cancel stays available in private tabs).
- Verification: `PrivateDownloadsTest` **device PASS 2/2** after the fix (0/2 before); no `report*`
  entry of this app left in MediaStore Downloads. Full suite **116/116** and all 13 server audits PASS;
  owner session/downloads/bookmarks SHA-256 unchanged across the run. Patch rerun: idempotent no-op.
- Fixing commit: `fd3b609`.

### BUG-046 — Touch-target test treats clipped viewport bounds as measured size
- Severity: low (test tooling; genuine undersized product control not established).
- Status: Verified/Closed (device, agent-observed; test tooling).
- Found: 2026-10-15 (Codex, full suite 113/114).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; accessibility working tree.
- Reproduction: short-window test scrolls to Find, then asserts boundsInRoot.height >=48dp.
- Expected: verify the layout's measured target size and visibility as separate properties.
- Actual: clipped visible height fails. Focused run passed; failure did not record unclipped size.
- Root cause: AndroidX SemanticsNode defines boundsInRoot with clipping applied and size with no clipping. The assertion used the former for size. Exact clipped height/transitional state in the failed run was not recorded.
- Files: AccessibilityLayoutTest.kt.
- Patch: tools/patches/BUG-046-measure-unclipped-touch-targets.py.
- Fixing commit: `fb0a3d3`.
- Fix: assert node.size for measured dimensions, keep performScrollTo + displayed checks, include actual measured/visible values on failure; explicitly dismiss/wait out the old IME inset before synthetic geometry fixtures.
- Verification: corrected isolated case 1/1 PASS, then final full suite 114/114 and all 13 server audits PASS. Measured tool targets meet 48dp; scroll/display checks and start-page reachability pass. Saved-tab and download-journal hashes unchanged across runs.

### BUG-045 — Cold layout test sees no Compose hierarchy after replacing Activity content
- **2026-10-25 closure (Claude Code):** Status **Verified/Closed** (device, agent-observed;
  test tooling). Device: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261021001945,
  debug build of `2878aa3`.
  - Root cause (established): Compose ui-test 1.12.1 counts a root only while its
    Activity is RESUMED. Bytecode of `ComposeRootRegistry$StateChangeHandler` registers a
    root on `ON_RESUME` and unregisters it on any other lifecycle event; `waitForIdle`
    does not wait for a resume. So "No compose hierarchies found" means the Activity was
    not RESUMED at query time. That matches the historical run's `onResume` arriving mid-case.
  - Reproduced on demand: new `bug045RenderWaitsForAPausedActivityToResume` pauses the
    Activity (`moveToState(STARTED)`), then asserts that the old setContent → waitForIdle →
    query sequence throws exactly `No compose hierarchies found`. The current `render()`
    replacement-tree wait succeeds only after the resume (resumed 1.5 s later).
    Patch `tools/patches/BUG-045-paused-activity-regression.py`.
  - The app never pauses itself: three cold `AccessibilityLayoutTest` runs (7/7 each) with
    the `events` log streamed (`wm_on_*_called`). In all 21 cases MainActivity goes
    create → resume and pauses only at teardown; the only mid-test pause is the regression's
    deliberate floating activity. The external event that paused the 2026-10-15 run is
    unknowable now (no logcat retained). It was outside the app, and the mitigation handles
    any transient pause up to 10 s.
  - Verification: focused 1/1; three cold classes 7/7; final full suite 149/149 + 16/16
    audits + restart 1/1; profile unchanged in every batch. Commit `2878aa3`.
- 2026-10-25: no recurrence in full 143/143 or focused accessibility 6/6. The first
  focused run's 6/6 tests also passed; its host XML-format refusal is BUG-072,
  not a missing Compose root. Historical root-registration cause remains unknown.
- 2026-10-23 follow-up: accessibility checks passed in both full runs on the
  updated engine. Replacement-tree readiness tag remains the mitigation. No
  recurrence or established product defect; keep the historical cause unconfirmed.
- Severity: low (verification reliability; product cause unconfirmed).
- Status: Verified/Closed (2026-10-25; was Investigating — see closure above).
- Found: 2026-10-15 (Codex, corrected focused run 2: 5/6).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; accessibility working tree.
- Reproduction: first case `shortWindowRetainsPageSpaceAndEveryToolIsReachable` replaces the Activity content, waitForIdle returns, then the first browser_chrome query fails with No compose hierarchies found.
- Expected: root exists before bounds assertions.
- Actual: no registered root at the first query. Other five cases PASS, including the corrected landscape return. Phone is awake/unlocked; logs show app onResume during the case. No lock-screen blocker established.
- Root cause: not conclusive. Replacement-composition registration timing on cold start is a hypothesis; waitForIdle alone demonstrably did not ensure a root in that run.
- Files: AccessibilityLayoutTest.kt.
- Patch: tools/patches/BUG-045-layout-test-root-readiness.py.
- Mitigation commit: `fb0a3d3`; remains Investigating.
- Fix attempt: wait up to 10s for browser_chrome semantics after setContent before checking geometry; no product change or arbitrary sleep.
- 2026-10-18 refinement: `bug-056-accessibility-fixture-readiness.py` waits for an
  `a11y_fixture` tag unique to the replacement tree instead of the browser_chrome
  tag also present before replacement. Find geometry now loads a page first,
  matching the real control's started-page requirement. The first broad run was
  4/6, then 5/6 after fixture corrections; the remaining narrow-window tool failure
  exposed BUG-056's in-flight compact heuristic, fixed with a minimum width.
  Current accessibility class **6/6 PASS**. Keep BUG-045 Investigating: these
  checks still do not establish the historical missing-root cause.
- Verification: readiness mitigation PASS in corrected class 6/6 and both full runs (113/114 with unrelated BUG-046, then 114/114). No missing-root recurrence. Keep Investigating: these results do not establish the underlying cold registration timing cause. If repeated, capture Activity/root/frame registration before further workaround changes.

### BUG-044 — Landscape test cleanup assumes restoring a policy restores portrait
- Severity: low (test tooling; leaves test app orientation until it finishes).
- Status: Verified/Closed (device, agent-observed; test tooling).
- Found: 2026-10-15 (Codex, accessibility focused run 1, 5/6).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254; accessibility working tree.
- Reproduction: app-level landscape test passes layout/view/session checks, then restores requestedOrientation and waits for portrait.
- Expected: test returns to its actual starting orientation and restores its policy.
- Actual: cleanup times out. The launcher is portrait after the run; no system setting changed.
- Root cause: test conflated orientation policy with actual configuration and hard-coded portrait. The first run did not record the exact prior policy, so its value is not established.
- Files: AccessibilityLayoutTest.kt.
- Patch: tools/patches/BUG-044-test-orientation-restore.py.
- Fixing commit: `fb0a3d3`.
- Fix: capture actual starting configuration, temporarily request that orientation, wait for it, then restore the previous app policy.
- Verification: landscape/restore PASS in focused run 2 and run 3 (final class 6/6), and in first full 113/114 run (unrelated touch assertion failed). Original Activity orientation restored; no system setting changed.
- Final verification: full suite 114/114 and all 13 server audits PASS.

### BUG-042 — Browser and Find controls lose usable space with narrow windows and large text
- Severity: medium (accessibility and split-screen usability).
- Status: Verified/Closed (device, agent-observed).
- Found: 2026-10-15 (Codex, next-slice source audit).
- Device/build: Pixel 9a, Android 17 / SDK 37; GeckoView 158.0.20261007201254; `effc7f1`.
- Reproduction: app-only 280dp width and 2x font override in AccessibilityLayoutTest; inspect address and find field bounds.
- Expected: usable input fields and reachable 48dp controls; page retains space in short windows.
- Actual: phone before-fix regressions measured address width 79.6dp and Find width 0dp at 280dp/2x text. Fixed rows also consume the page's available height in short windows.
- Root cause: fixed single-row layouts and unbounded chrome height before the weighted page.
- Files: ui/BrowserScreen.kt, FindBar.kt; new responsive layout and regressions planned.
- Patch: tools/patches/BUG-042-responsive-browser-controls.py, BUG-042-layout-build-and-focus.py, BUG-042-start-page-scroll.py.
- Fixing commit: `fb0a3d3`.
- Fix: stable toolbar children remeasure into two rows in narrow/large-text layouts; secondary tools wrap; Find query gets its own full-width row and group is brought into view with the IME; chrome scrolls within 65% of available height; start-page text scrolls.
- Verification: phone input regressions FAIL before → PASS after; corrected class 6/6 includes usable widths, start-page scrolling, nonzero page space, address edit/focus and identical GeckoSession/GeckoView across resize, plus real Activity landscape. Auditor: one document per resize/rotation scenario, allowed controls present, zero blocked arrivals. First full run 113/114 (test-only BUG-046). No system font/display settings changed; actual TalkBack remains unverified.
- Final verification: full suite 114/114 and all 13 server audits PASS.

### BUG-043 — Tab switcher omits selected state for accessibility services
- Severity: low (screen-reader navigation).
- Status: Verified/Closed (device, agent-observed; semantics).
- Found: 2026-10-15 (Codex source audit).
- Device/build: Pixel 9a, Android 17 / SDK 37; GeckoView 158.0.20261007201254; `effc7f1`.
- Reproduction: open two tabs, show switcher, inspect Selected semantics on current row.
- Expected: current tab exposes selected=true and the others selected=false.
- Actual: row is only clickable with a different background color; Selected semantics is absent.
- Root cause: visual state was not connected to selectable semantics.
- Files: ui/TabsPanel.kt; AccessibilityLayoutTest.kt.
- Patch: tools/patches/BUG-043-tab-selection-semantics.py.
- Fixing commit: `fb0a3d3`.
- Fix: selectable row with Role.Tab and current selected Boolean; panel title marked as a heading.
- Verification: before-fix phone Selected assertion FAIL → PASS after, including changing the selected tab and verifying both true/false values. Corrected class 6/6 and first full run's tab semantics PASS. Actual TalkBack speech requires the owner (AGENTS §8); semantics results are not a sensory result.
- Final verification: full suite 114/114 and all 13 server audits PASS.

### BUG-041 — Test downloads can evict the owner's oldest journal record
- Severity: medium (new test tooling, before first implementation commit).
- Status: Verified/Closed (device, agent-observed).
- Found: 2026-10-14 (Codex, source review after focused tests).
- Device/build: Pixel 9a / Android 17 SDK 37; GeckoView 158.0.20261007201254; downloads-list working tree.
- Reproduction: start with a full 100-record journal, run a fixture download, then remove its own record.
- Expected: owner's journal unchanged after the run.
- Actual: add trims the oldest real record; deleting the fixture record cannot recover it.
- Root cause: cleanup of only test-created records does not undo journal-cap eviction.
- Files: DownloadLedger.kt; FixtureHistoryCleanup.kt; new OwnerDownloadGuard.kt; DownloadManagerTest.kt.
- Patch: tools/patches/BUG-041-preserve-owner-download-journal.py.
- Fix: recoverable byte snapshot before tests, stop/drain journal writes at run end, atomic exact restore; reuse a snapshot left by an interrupted run. No existing owner records were present/displaced in this session's newly created journal.
- Verification: `bug041RunGuardRestoresAFullJournalAndRejectsLateWrites` PASS in final 108/108 phone suite: 100 original records restored byte-for-byte, interrupted-run backup recovered, late write ignored, originally absent file restored to absence. Real journal SHA-256 unchanged before/after the full run; backup removed. All 12 server audits PASS (`logs/manager-final/`).
- Fixing commit: `effc7f1`.

### BUG-040 — Cancelling a download can fail the list layout with a duplicate key
- Severity: medium (new downloads manager UI, found before its first commit).
- Status: Verified/Closed (device, agent-observed).
- Found: 2026-10-14 (Codex, first focused phone run, 6/7).
- Device/build: Pixel 9a / Android 17 SDK 37, GeckoView 158.0.20261007201254, downloads-list working tree over `1898ac1`.
- Reproduction: open Downloads during a slow transfer, tap its Cancel button as the terminal record is added.
- Expected: the active row becomes a Cancelled row.
- Actual: Compose throws IllegalArgumentException: Key was already used. No owner-file loss observed.
- Evidence: local `logs/manager-focused1/results.xml`, `listCancelsAnActiveDownloadAndRetainsItsOutcome`.
- Root cause: LazyColumn captures the running section at composition but reads the live completed records later at measure; one ID can appear in both sections during transition.
- Files: ui/DownloadsPanel.kt; DownloadManagerTest.kt.
- Patch: tools/patches/BUG-040-download-row-transition.py.
- Fix: capture an immutable completed snapshot beside the active snapshot; separate active/saved key namespaces.
- Verification: original device regression FAIL (6/7) → focused 7/7 PASS after patch → full 106/106 then final 108/108 PASS, including active-row Cancel retaining its persisted Cancelled outcome. Twelve audits PASS after each full run.
- Fixing commit: `effc7f1`.

### BUG-038 — Status retention can remove a running download's Cancel control
- Severity: medium (resource lifecycle and user control).
- Status: Verified/Closed (device, agent-observed).
- Found: 2026-10-14 (Codex, downloads-list source review).
- Build/device: `1898ac1`, GeckoView 158.0.20261007201254; Pixel 9a / Android 17 SDK 37.
- Reproduction: accept 21 downloads while older transfers are still running/queued.
- Expected: every accepted active transfer remains visible and cancellable.
- Actual: accept removes the oldest item at the 20-item limit, regardless of state; worker still owns its stream.
- Root cause: unconditional last-item eviction.
- Files: download/DownloadController.kt; DownloadManagerTest.kt.
- Patch: tools/patches/BUG-038-keep-active-downloads.py.
- Fix: reject offers when 20 transfers are active; otherwise trim terminal items only.
- Verification: synthetic active/terminal-row regression on the phone retains the old active item while trimming terminal cards, and refuses/closes a 21st active offer. PASS in focused runs and full 106/106 + final 108/108. No actual owner transfer lost in this session.
- Fixing commit: `effc7f1`.

### BUG-039 — Download test cleanup can delete older app-owned files with a matching prefix
- Severity: medium (test tooling with possible user-file loss).
- Status: Verified/Closed (device, agent-observed; test tooling).
- Found: 2026-10-14 (Codex, review before running the download suite).
- Build/device: `1898ac1`, GeckoView 158.0.20261007201254; Pixel 9a / Android 17 SDK 37.
- Reproduction: an existing app-owned `report*.txt` download precedes DownloadsTest; cleanup queries `report%` then deletes every result.
- Expected: only exact files created by the test are removed.
- Actual: filename-prefix cleanup includes earlier downloads. No deletion performed by this session before the fix.
- Root cause: test filenames were treated as ownership of the individual file.
- Files: DownloadsTest.kt; DownloadManagerTest.kt.
- Patch: tools/patches/BUG-039-download-test-exact-cleanup.py and BUG-039-download-cleanup-helper.py.
- Fix: snapshot item IDs; delete only the new items' exact saved URIs and remove their journal records. Queries used for assertions also require owner package.
- Verification: phone regression creates an older `report-protected-<random>.txt`, saves a separate fixture report, runs the same exact cleanup as DownloadsTest, and confirms the older bytes remain. PASS in focused runs and full 106/106 + final 108/108; original 7 DownloadsTest cases also PASS. Historical file loss is not established.
- Fixing commit: `effc7f1`.

### BUG-037 — Patch tooling reports a pending deletion as already applied
- Severity: low (test/patch tooling; silent no-op, no wrong write)
- Status: Verified/Closed (automated)
- Found: 2026-10-14 (Claude Code, share/VIEW slice), host tooling (Windows, Python 3).
- Reproduction: a hunk that deletes a line, e.g. old `super.onNewIntent(intent)\n
  setIntent(intent)\n` → new `super.onNewIntent(intent)\n`; run the script.
- Expected: "Patched …" on the first run.
- Actual: "Already applied; all targets verified, no writes"; the line stayed. Two
  instrumented runs (`logs/incoming-run4/`, `run5/`) therefore retested unchanged code.
- Root cause: `apply()` treated "new occurs once and old does not occur after removing
  new" as applied; when new is contained in old, removing it breaks the old text too.
- Patch: `tools/patches/BUG-037-patch-state-detection.py`. Fix: count only free
  occurrences — applied ⇔ count(new)=1 and count(old)=occurrences of old inside new;
  pending ⇔ count(old)=1 and count(new)=occurrences of new inside old; both/neither → ABORT.
- Verification: read-only harness evaluated every `patch_support` script's hunks with
  both rules; only the deletion script changed (applied → pending). The deletion then
  applied; every script re-run reports "Already applied" or a known superseded-hunk ABORT.
  Side effect while building the harness: executing the old non-`patch_support` spike
  scripts appended duplicate lines to `GeckoSpikeActivity.kt` and
  `shield_fixture_server.py`; both were restored to HEAD (`git restore`, own changes only).
- Commit: `f2d751d`.

### BUG-036 — Site-permission answers are stored permanently by the engine
- Severity: low today (only denials are stored; records outlive Clear history). Would be
  high once any site permission can be allowed: a stored ALLOW is honoured by Gecko
  without asking the app again, in any tab, after restart.
- Status: Verified/Closed (device, agent-observed)
- Found: 2026-10-14 (Claude Code, location-slice research)
- Device/build: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254,
  0.1.0-debug / `9c01f33`.
- Reproduction: `LocationPermissionsTest.bug036DeniedRequestsLeaveNoStoredSitePermission`:
  open `localhost:8715/?run=…`, tap "Request location and notification" (both denied by
  the app), then `runtime.storageController.getPermissions("http://localhost:8715/", false)`.
- Expected: no record of geolocation/notification (consent is per document).
- Actual: records `[1, 0]` (desktop-notification, geolocation) remain after 5 s.
- Evidence: device FAIL `logs/loc-bug036-before/` (XML local only).
- Root cause: GeckoView 158 `GeckoViewPermission.sys.mjs` `promptPermission()` calls
  `Services.perms.addFromPrincipal(…, EXPIRE_NEVER)` with the app's answer for every
  content permission (documented: "GeckoView will persist it across sessions"). Private
  principals are forced to session lifetime (`PermissionManager.cpp`) and dropped when the
  last private context closes, so private browsing does not leak to disk.
- Files: permissions/CapturePermissions.kt, new permissions/StoredSitePermissions.kt,
  engine/BrowserEngine.kt, browser/BrowserTab.kt; LocationPermissionsTest.kt.
- Patch: tools/patches/location-permissions.py (with the location slice).
- Fix: `StoredSitePermissions` removes records of app-answered types (geolocation,
  notifications, persistent storage, XR, local device/network access) at startup —
  navigation waits for it, bounded 5 s — after each answer (rechecks 30 ms … 4 s) and
  on page commit. First attempt used GeckoView's documented `setPermission(…,
  VALUE_PROMPT)`; on the phone the records stayed (run `logs/loc-run1/`), because
  GeckoView re-adds the record with value PROMPT. `PermissionManager::AddInternal`
  removes an entry only for UNKNOWN_ACTION (0), which the app now passes.
- Verification: LocationPermissionsTest 6/6 twice (`logs/loc-run5/`, `loc-run6/`),
  including normal + private denials leaving no record and a planted stored ALLOW
  removed by the startup check and by page commit. Full suite 90/90 + ten audits PASS
  (`logs/loc-full2/`).
- Commit: `656aebc`.

### BUG-035 — Full-suite search fixture occasionally fails to reach its ready state
- **2026-10-25 closure (Claude Code):** Status **Verified/Closed** (device, agent-observed).
  Not an app or test defect; engine residue tracked as **GAP-GK-9**. Device: Pixel 9a /
  Android 17 SDK 37, GeckoView 158.0.20261021001945, debug build of `2878aa3`.
  - Mechanism (established from the retained fixture-server log `logs/fixtures/requests.jsonl`):
    the failing run's only search-fixture loads are 16:19:48.628 and 16:20:19.218 PDT on
    2026-10-14, 30.6 s apart (= the 30 s timeout). The failing load's document, both
    scripts, image, `data.json` and the allowed cross-site frame `127.0.0.1:8712/ok/frame.html`
    all arrived with 200. Only the frame's own `/ok/frame-inner.gif` never arrived, and
    every passing load requests it. The frame document was fetched but never parsed, so the
    page never stopped (`loading` stayed true). The address and title were not the cause.
  - Ruled out:
    - **Horizon Shield:** its only network hook is a synchronous blocking `onBeforeRequest`
      (awaits only the startup-resolved `ready`). `enableBlockingInBrowser` is never called,
      so there is no `onHeadersReceived` or `StreamFilter` that could hold a frame body.
    - **App navigation code:** `onSubframeLoadRequest` allowed the frame, and the server served it.
    - **Android freezer:** under instrumentation, backgrounded content processes reach
      procState 17 but are never frozen (0 `isFrozen=true` across all snapshots).
    - **Fission** is confirmed active: one `:tab_*` process per site.
  - Targeted reproduction attempt: new `FramePageStopProbeTest` (process teardown,
    background reuse after 0–20 s, navigate-away/back, private session end, Activity relaunch
    as at the historical test boundary). Selected explicitly: 150/150 loads + 20/20 background
    rerun + final-code 150/150, **0 stalls**. `verify_frame_probe.py` confirms every load
    complete at the server, frame-inner image included. Full runs execute each scenario once and audit it.
  - Verification: final full suite 149/149 (search class incl. `bug006…` PASS), 16/16
    audits incl. `frame_probe` (11/11 loads complete), restart 1/1 + audit, profile unchanged;
    host 147/147. Patch `tools/patches/BUG-035-frame-probe-audit.py`. Commit `2878aa3`.
- 2026-10-25: no recurrence in full 143/143 or focused search 4/4. Keep Investigating;
  successful reruns do not establish the historical fixture-readiness cause.
- 2026-10-23 follow-up: no recurrence across two full runs. Added bounded diagnostic
  booleans/state lengths (no actual address/title content) via
  tools/patches/BUG-035-search-readiness-diagnostics.py. Keep Investigating until
  a repeat supplies evidence; no owner action required.
- Severity: low (verification reliability; product cause unconfirmed)
- Status: Verified/Closed (2026-10-25; was Investigating — see closure above)
- Found: 2026-10-14 (Codex, final permission full-suite run 1)
- Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254,
  0.1.0-debug / permission slice working tree.
- Reproduction: full suite 83/84; SearchSubmissionTest.bug006SeparateNetworkInputNeverChangesThePage
  times out in loadFixture before any separate-network input is submitted.
- Expected: localhost cold fixture reaches a nonempty title, matching URL and !loading within 30 s.
- Actual: waitUntil times out. No separate-network/search disclosure was observed.
- Evidence: logs/capture-final-run1/results.xml and bounded test log;
  isolated SearchSubmissionTest then passed 4/4 (logs/capture-search-rerun/results.xml).
- Root cause: unknown. Shared-tab/prior navigation timing is a hypothesis, not a finding.
- Files: SearchSubmissionTest.kt; no product/source patch yet.
- Next: if repeated, add FailureCapture with current fixture URL/loading/title/notice,
  bound server arrivals and callbacks, then isolate the fixture tab if evidence supports it.
- Verification: final full rerun 84/84 and all nine fixture audits PASS on unchanged
  application code. Remains Investigating; a green rerun does not establish the cause.

### BUG-034 — Android-stage permission callback is not rejected immediately on invalidation
- Severity: low (bounded permission lifecycle; no stale grant observed)
- Status: Verified/Closed (device, agent-observed, synthetic Android launcher)
- Found: 2026-10-14 (Codex, consent lifetime review before owner-assisted grant test)
- Device/build: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254,
  0.1.0-debug / uncommitted permission slice; actual system-dialog scenario NOT RUN.
- Reproduction: synthetic isolated CaptureRuntime launcher records a request without
  opening an Android dialog; answer the native prep prompt, invalidate, inspect callback.
- Expected: the engine receives a rejection immediately, independent of the system result.
- Actual: resolve is cleared when the native prompt is answered, so invalidate has no
  callback to reject until Android responds. A late response is already checked and denied.
- Root cause: only the native prompt stage, not the full permission operation, owns a cancellation callback.
- Files: permissions/CapturePermissions.kt; CapturePermissionsTest.kt.
- Patch: tools/patches/BUG-034-capture-inflight-completion.py.
- Fix: full operation owns one completion callback across native and Android stages;
  invalidation rejects once immediately, timeout covers both stages, late system result ignored.
- Verification: synthetic Android launcher regression FAIL before → PASS after on the
  phone; CapturePermissionsTest 7/7 in the 84-test run (the unrelated BUG-035 test failed).
  Real Android-dialog/grant path remains BLOCKED on owner; this result is not upgraded.
- Commit: `57ecb10`.

### BUG-033 — Permission fixture reports can be lost at teardown
- Severity: low (verification tooling)
- Status: Verified/Closed (device, agent-observed; verification tooling)
- Found: 2026-10-14 (Codex, new permission fixture audit)
- Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254,
  0.1.0-debug / uncommitted permission slice.
- Reproduction: focused CapturePermissionsTest 6/6 followed by
  verify_capture_permissions.py --since-file logs/capture-focused-start.txt.
- Expected: location/notification denial reports are present at the server.
- Actual: page title shows location-denied-1, but the server audit misses the report.
- Evidence: focused XML 6/6 and audit FAIL; logs/fixtures/capture-permissions.jsonl.
- Root cause: fixture writes its title before the asynchronous report fetch completes;
  test teardown can close the document first. Notification report is concurrent too.
- Files: tools/fixtures/capture_permission_server.py.
- Patch: tools/patches/BUG-033-capture-fixture-acknowledgement.py.
- Fix: report publishes its title only after fetch acknowledgement; location waits
  for both location and notification reports. Corrected HTTP response inspected.
- Verification: final-run capture auditor PASS with normal/private capture denials,
  location-denied-1 and notification-denied at the server, no granted report.
- Commit: `57ecb10`.

### BUG-032 — Pending capture consent survives a queued navigation
- Severity: medium (permission lifecycle race, found before the slice's first commit)
- Status: Verified/Closed (device, agent-observed; synthetic callback)
- Found: 2026-10-14 (Codex, permission slice on the phone)
- Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254,
  0.1.0-debug / `13c1ee7` plus the uncommitted permission slice.
- Reproduction: Open a synthetic capture consent request, call tab.reload(), inspect
  the pending request immediately on the same UI-thread turn, before PageStart.
- Expected: Navigation rejects the old request synchronously; a late answer grants nothing.
- Actual: Consent/Ask state remains until the asynchronous PageStart callback.
- Evidence: Initial phone suite 3/4, reload state assertion FAIL; strengthened
  synchronous pending-request regression recorded in logs/capture-focused-before/.
  No actual camera/mic access or unintended Android grant observed.
- Root cause: Invalidation was attached only to Gecko callbacks rather than the
  trusted UI's navigation methods.
- Files: browser/BrowserTab.kt; CapturePermissionsTest.kt.
- Patch: tools/patches/BUG-032-capture-navigation-consent.py.
- Fix: load/back/forward/reload invalidate synchronously before queuing engine work,
  in addition to engine PageStart invalidation.
- Verification: same-UI-thread pending-reload regression FAIL before (callback []) →
  PASS after ([false], no pending request, late answer ignored); focused 6/6 and
  final-run CapturePermissionsTest 7/7 on the phone.
- Commit: `57ecb10`.

### BUG-031 — Self-traffic socket check misses short-lived connections
- Severity: medium (verification tooling; a release gate check could report "0 unapproved" while
  a short self-initiated download went unseen)
- Status: Verified/Closed (device, agent-observed, 2026-10-14)
- Found: 2026-10-14 (Claude Code, filter-updater live check)
- Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug, Shield 0.5.0 working tree
- Repro: `Watch-UidSockets.ps1 -Package com.voidhorizon.browser.debug -Launch -Seconds 150`; during the window
  tap Shield panel → Check for updates (log: `List update outcome=updated` at 12:15:16, lists replaced by
  versions newer than easylist.to served at 18:45 UTC, so the download certainly happened).
- Expected: an endpoint line for easylist.to (Cloudflare).
- Actual: no easylist.to endpoint at all; only content-signature-2 (approved) and Google
  endpoints of the restored m.youtube.com tab (`logs/fu-live-sockets.txt`).
- Root cause: each snapshot ran four sequential `adb shell cat /proc/net/…` round trips plus a 0.5 s sleep
  (about 1.5 s per snapshot); a download that opens, transfers about 1.2 MB and closes falls between snapshots.
- Affected files: `tools/spike/Watch-UidSockets.ps1`
- Patch script: `tools/patches/BUG-031-dense-socket-sampling.py`
- Fix: one shell loop on the phone reads tcp/tcp6/udp/udp6 about every 0.1 s, filters the app's UID
  with awk, returns unique endpoints. Still blind to unconnected UDP (QUIC `sendto`), as documented.
- Verification so far: positive control with another UID that held connections returned its endpoints
  (3 lines in 2 s); app idle 5 s → 0 endpoints. Live rerun 12:34: Check for updates tapped 5 s into a 40 s
  watch → `approved tcp 104.21.60.31:443 easylist.to` (`logs/fu-live-sockets3.txt`); update outcome `updated`.
  One unattributed CloudFront endpoint (143.204.160.97) appeared with the owner's Dailymotion tab selected;
  no approved host or app code uses CloudFront. A clean-tab run is still worth doing.
- Commit: `798af1b`.
- Note: in the same run, Google (1e100.net) endpoints came with the owner's restored YouTube tab. That is
  page traffic, not engine self-traffic, but an IP-only check cannot prove that. Self-traffic runs need a
  non-browsing tab selected.

### BUG-030 — Session recovery does not close the replaced GeckoSession
- Severity: medium (resource lifecycle; a retained private context can outlive its visible tab)
- Status: Verified/Closed (device, agent-observed; simulated callback, 2026-10-13)
- Found: 2026-10-13 (Codex, private-tab lifecycle regression)
- Device: Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug,
  `68f91fb` plus the private-tab working tree.
- Reproduction: Load a private fixture; invoke its ContentDelegate.onCrash callback; tap the
  actual recovery path via reload(). Inspect old.isOpen on the UI thread.
- Expected/actual: Replacement keeps private mode and releases the old session; old.isOpen remains true.
- Evidence: PrivateTabsTest.privateRecoveryPreservesModeAndReleasesTheReplacedSession FAIL:
  "Recovery must close the replaced session"; local logs/private-recovery-before/results.xml.
  This uses a simulated callback on a real device, not an actual renderer crash.
- Root cause: BrowserTab.recoverFromCrash unbinds Shield and replaces its session reference without close().
- Affected files: browser/BrowserTab.kt; PrivateTabsTest.kt.
- Patch script: `tools/patches/BUG-030-close-replaced-session.py`.
- Fix: close the old session after releasing media and Shield, before creating its replacement.
- Verification: regression FAIL before → PASS in the full 72/72 phone suite; old.isOpen false,
  replacement remains private, closing it leaves a fresh private context with no fixture cookie/storage.
  All seven server audits PASS. Actual renderer death remains NOT RUN.
- Commit: `a100041`.

### BUG-029 — A quick second skip can start from a stale position report
- Severity:     low (wrong skip distance on rapid presses; no playback starts, no data impact)
- Status:       Verified/Closed (phone media-controller regression, 2026-10-23)
- Current verification: six extra rapid forward/reverse cycles in YouTubeMediaControlsTest;
  all controller assertions and expanded page-event audit PASS in the 135/135 run.
  This verifies positions, not audible output or every OEM lock-screen gesture.
- Found:        2026-10-13 (Claude Code, full connected run `logs/bug027-run1`)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / `62545b0` + tree
- Repro:        `YouTubeMediaControlsTest.youtubeFallbackSeeks…`: seekTo 20 s, ⏩, then ⏪ ~90 ms after the page's
                `seeked`. Intermittent (1 of 4 full runs today).
- Expected:     ⏪ moves 30 → 20 s.
- Actual:       `10 s back: 30 -> 10`. Fixture server: one `seeked` per command (t=20, t=30, t=10), so the app
                itself asked for 10.
- Root cause:   `MediaPlayback.seekTo` records the target position at once, but a position report the page sent
                before that seek (t=20) was still on its way through Gecko and arrived afterwards, overwriting it;
                the next skip extrapolated from 20.
- Files:        `media/MediaControls.kt`, `media/MediaPlayback.kt`, unit `MediaControlsTest.kt`
- Patch script: `tools/patches/BUG-029-ignore-stale-position-after-seek.py`
- Fix:          For 1.5 s after the app sends a seek, a report far from the target (more than 1 s plus the
                time played since) is treated as sent before the seek and ignored.
- Verification: Unit `bug029AReportFromBeforeTheAppsSeekIsStale` PASS (44/44). Phone: `YouTubeMediaControlsTest`
                and `MediaControlsTest` passed in 3 of 3 full runs (`logs/final-run1..3`); the race showed in 1 of 4
                runs before, so this is supporting, not conclusive.
- Commits:      `b902076`

### BUG-028 — Connected test runs leave fixture pages in the owner's saved tabs
- Severity:     medium (test tooling, but it changes the owner's real profile: tabs replaced/closed,
                fixture visit in History)
- Status:       Verified/Closed (device, 2026-10-13)
- Found:        2026-10-13 (owner's History screenshot: "newtab tabpop · 1:11 PM · localhost:8711")
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / `62545b0`
- Repro:        Full `connectedDebugAndroidTest` (suite ended 13:10:57), then `Watch-UidSockets.ps1 -Launch`
                (force-stop + launch at ~13:11) while the fixture server still runs.
- Expected:     After a run, the owner's tabs and History are as before (FixtureHistoryCleanup's promise).
- Actual:       Tests navigate the owner's selected tab to fixture pages and `TabsTest` keeps only the first tab.
                The last fixture page (`newtab.html?run=tabpop`) stayed in `session.json`, was restored and
                reloaded at 13:11:14, and was recorded in History after the run's cleanup had finished.
- Evidence:     `history.json` entry 13:11:14.114 (host/path only inspected); `Watch-UidSockets.ps1` lines 83–84.
- Root cause:   Instrumented tests share the owner's TabManager; nothing restored the saved session after a run.
- Files:        `app/src/androidTest/.../OwnerSessionGuard.kt` (new), `FixtureHistoryCleanup.kt`,
                `profile/Sessions.kt` (`stopSaving`), `app/build.gradle.kts` (comment)
- Patch script: `tools/patches/BUG-028-owner-session-guard.py`, `BUG-028-session-store-stop-saving.py`
- Fix:          Run listener copies `files/profile/session.json` at run start (raw bytes, without creating the
                TabManager); at run end it calls `SessionStore.stopSaving()`, drains queued writes and writes the
                copy back atomically; a copy left by a killed run is reused.
- First attempt FAILED (2026-10-13, 3 full runs): without stopSaving, a late tab callback saved the test tab
                over the restored file. **The owner's open tab (a YouTube page) was replaced by a fixture page**;
                the page is still in History. Fixed by stopSaving.
- Second attempt FAILED: registered as a second, comma-separated `listener`, the guard never ran (no log
                line; session changed). This setup keeps only the first entry of a comma-separated runner
                argument. Now FixtureHistoryCleanup (the one listener) calls the guard.
- Verification: TabsTest alone: session changed by the tests, guard logged "written back (140 bytes)",
                session.json sha256 identical before/after. Three full runs (`logs/final-run1..3`), 64/64 each:
                sha256 identical after every run; guard logged its restore; 0 fixture History entries since the
                runs began. The relaunch scenario could not be distinguished: the saved tab being protected is
                itself a fixture page left by the failed attempts (owner told).
- Commits:      `2c93696`

### BUG-027 — History panel row tap intermittently starts no load (full connected suite)
- Severity:     low (needs a tap during the keyboard's slide-in; also a usability flaw)
- Status:       Verified/Closed (device, 2026-10-13)
- Found:        2026-10-13 (Claude Code, full `connectedDebugAndroidTest`, 63/64)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / `56730c9` + working tree
- Repro:        Full suite; `HistoryTest.panelSearchesOpensAndDeletesOnlyTheChosenEntry` line 133.
- Expected:     Tapping row "a" loads that page in the current tab.
- Actual:       20 s timeout. Pages a/b/c had loaded and committed; after the row tap the fixture server got no
                request and GeckoView logged no PageStart/LocationChange, so no load was started at all.
- Evidence:     Server log (`logs/fixtures/requests.jsonl`, run `h692775`); the per-test logcat was overwritten by
                the reruns (later full runs now keep copies under `logs/full-run2/`).
- Related:      2026-10-12 the same test failed once with "No compose hierarchies found" (cause not established).
- Reproduced:   With failure capture (`BUG-027-history-row-tap-capture.py`, `FailureCapture.kt`), full run 3 of 3:
                row 1 was entry "a" (asserted); after the tap the panel was still open with the keyboard up
                (`logs/bug027-run3/test-failures/history-row-tap.png`); system log: keyboard inset 965 px at
                13:29:54.248, the moment of the tap.
- Root cause:   Cancelling the Clear dialog returned focus to the history search field, so the keyboard slid
                back up and moved the sheet under the finger; the tap became a drag and opened nothing. Also a
                usability flaw: the user tapped Clear, not the search field.
- Patch script: `tools/patches/BUG-027-history-row-tap-capture.py` (test evidence),
                `tools/patches/BUG-027-clear-hides-keyboard.py` (fix + test)
- Fix:          Tapping Clear history clears the search field's focus; the keyboard stays down after the dialog.
                `HistoryTest` asserts the keyboard is still hidden 600 ms after Cancel.
- Verification: Before: isolated `HistoryTest` 3/3 PASS; full suites failed 2 of 5 runs. First fix (focus manager
                taken outside the sheet) FAILED: the new keyboard assertion failed in 3 of 3 full runs. After the
                sheet-focus fix: `HistoryTest` 3/3 alone, then full suites 64/64 ×3 (`logs/final-run1..3`).
- Commits:      `7586c94`

### BUG-026 — Media card offers no skip/seek when the page's handlers are all engine defaults
- Severity:     medium (lock-screen controls missing on YouTube and many plain-media pages)
- Status:       Verified/Closed (owner-confirmed 2026-10-13: YouTube lock screen skips 10 s forward and
                back; Stop stops and removes the card until play is pressed in the app)
- Found:        2026-10-13 (Claude Code, while verifying the uncommitted YouTube seek fallback)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / `56730c9` + working tree
- Repro:        `YouTubeMediaControlsTest`: the fixture page declares play/pause, the shipped fallback adds
                seekbackward/seekforward/seekto (server log `ev=handler-*` proves it ran) → play.
- Expected:     Card offers 10 s skips and a seek bar.
- Actual:       Android session stays `actions=519` (play/pause/stop) with only the Stop custom action.
                Same shape as the 2026-10-13 real-YouTube observation, which was attributed to YouTube.
- Evidence:     Temporary URL-free probe (reverted, never committed): no `onFeatures` at all for the YouTube
                fixture; `features=0x3bf` for the track fixture; `0x23f` when a page's extra handlers went away.
- Root cause:   Gecko's MediaController starts each tab with its default keys (incl. seekto/seekforward/
                seekbackward, `sDefaultSupportedKeys` in `dom/media/mediacontrol/MediaController.cpp`) and fires
                `supportedkeyschange` only on change; GeckoView forwards only changes to `onFeatures`.
                `MediaPlayback.featuresOf` treated "never reported" as `Feature.NONE`. The earlier plain-page
                device PASS worked only because that tab had reported features for a previous page.
- Files:        `media/MediaControls.kt` (`ENGINE_DEFAULT_FEATURES`), `media/MediaPlayback.kt` (`featuresOf`),
                unit `MediaControlsTest.kt`
- Patch script: `tools/patches/BUG-026-engine-default-media-features.py`
- Fix:          An unreported session has the engine's defaults (0x23f).
- Verification: Unit 43/43. Phone: `YouTubeMediaControlsTest` FAIL 2/2 before → PASS 2/2 after, plus full suite
                64/64 and `verify_youtube_controls.py` PASS. Owner lock-screen check on real YouTube pending.
- Commits:      `7a483a3` (with BUG-025)

### BUG-025 — Stopped media session retains PLAYING state and page metadata
- Severity:     low (incorrect inactive controller state; no ghost audio observed)
- Status:       Verified/Closed (device, agent-observed)
- Found:        2026-10-13 (Codex source review; prior phone finding in docs/MEDIA-CONTROLS.md)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, `f1a2d17`
- Repro:        Play the media-controls fixture, send Stop, then inspect the same Android MediaController.
- Expected:     Inactive session reports STOPPED, no available controls or previous page metadata.
- Actual:       release() deactivates the session without clearing its PlaybackState or metadata;
                the prior device session recorded an inactive PLAYING state after Stop.
- Evidence:     docs/MEDIA-CONTROLS.md last paragraph; media/MediaPlayback.kt release().
- Files:        media/MediaPlayback.kt; MediaControlsTest.kt
- Root cause:   Platform MediaSession lives for the app process and retains the last published state.
- Patch script: tools/patches/BUG-025-stopped-media-state.py
- Fix:          release() publishes STOPPED with no actions and clears metadata before deactivating.
- Verification: Phone 2026-10-13 (Claude Code): `MediaControlsTest` (real MediaController: STOPPED, actions 0,
                no custom actions, metadata null) and `YouTubeMediaControlsTest` tab-close case PASS in the 64/64
                full suite; system log `state=STOPPED(1) … actions=0, custom actions=[]` after Stop.
- Commits:      `7a483a3`

### BUG-024 — History misses some top-level visits (YouTube watch page)
- Severity:     medium (history incomplete; no privacy or data-loss impact)
- Status:       Verified/Closed (owner-confirmed 2026-10-13: YouTube watch pages at 12:59 and 1:15 PM listed)
- Found:        2026-10-13 (agent, while checking media controls on YouTube)
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `f1a2d17` tree
- Repro:        App process launched 11:50 (selected restored tab: a localhost fixture page, recorded). In the same
                tab, typed `m.youtube.com/watch?v=…` → page loaded and played; later typed `https://example.com/`.
- Expected:     Both visits appear in History.
- Actual:       Neither appeared (panel and `history.json`: only the 4 localhost entries). After reinstalling a
                diagnostic build (new process), `onVisited` fired with `flags=0x1` and was recorded for example.com
                (restored + typed), example.org, example.net and a localhost page across site/process switches.
- Evidence:     `logs/history-yt-check.png` (panel without YouTube), probe logcat lines (local, URL-free).
- Files:        `browser/BrowserTab.kt` (Visits), `profile/History.kt`
- Root cause:   Not established. Checked and ruled out: HTTPS vs HTTP, cross-site process switches in general.
                Not yet checked: whether GeckoView calls `onVisited` for the YouTube watch navigation at all
                (service worker / SPA bootstrap / redirect flags), and what differed in the 11:50 process.
- Next step:    Diagnostic build (temporary `onVisited` flags/scheme log, no URLs) → open a YouTube watch page from a
                fresh launch and from an existing YouTube page; compare with `onLocationChange`. If Gecko does not
                report it, decide whether committed `onLocationChange` of a normal tab should also record (with the
                same exclusions) and test both paths.
- Patch script: `tools/patches/BUG-024-history-from-committed-location.py` (Codex, 2026-10-13)
- Fix:          History is recorded from the tab's committed top-level location (`onLocationChange`) instead of
                Gecko's `HistoryDelegate.onVisited`; no history delegate remains (no `:visited` probing). Same
                exclusions: failed loads halt in `onLoadError`, downloads/redirect hops/subframes never commit,
                private tabs skipped; a page committing twice in a row counts once. Same-document URL changes
                (e.g. YouTube in-app navigation) are recorded. Why Gecko skipped `onVisited` is still unknown.
- Verification: Phone 2026-10-13 (Claude Code): `HistoryCrossSiteTest` (new; 3 rounds of localhost ↔ 127.0.0.1)
                and `HistoryTest` (hops, frames, refused connection, download, same-document) PASS in the 64/64 full
                suite; `HistoryTest` 3/3 alone. Not shown: that the new test fails on the old code. A real YouTube
                watch page in History: owner check pending.
- Commits:      `f178bca`

### BUG-023 — Media card and lock screen show a generic play triangle instead of the app icon
- Severity:     low (identity/polish; no data or security impact)
- Status:       Verified/Closed (actual posted notification identity, 2026-10-23)
- Current verification: MediaControlsTest queries this app's active notification and
  verifies smallIcon is ic_stat_void_horizon, 135/135 final phone run. No listener
  privilege or other-app interaction. OEM-specific rendering is outside that claim.
- Found:        2026-10-13 (owner lock-screen screenshot, while asking for previous/next controls)
- Device:       Owner's Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `b160a5e`
- Repro:        1. Play page media (e.g. a YouTube video). 2. Lock the phone or open quick settings.
- Expected:     The media card's app-icon slot (and the status bar) shows a VOID HORIZON monochrome glyph, like
                other apps (the owner's separate Void Browser shows its "V").
- Actual:       A cyan play triangle is shown in the app-icon slot, even while media is playing, so the card
                neither identifies VOID HORIZON nor matches the play state.
- Evidence:     Owner screenshot 2026-10-13 09:32 (local, not committed; contains a page title).
- Files:        `media/MediaPlayback.kt` (`notification()`), new notification drawable
- Root cause:   Established from source: `Notification.Builder.setSmallIcon(android.R.drawable.ic_media_play)` —
                a BUG-016 placeholder. Android's media controls draw the small icon as the app icon.
- Patch script: `tools/patches/BUG-023-notification-icon.py`; new generator `tools/make_notification_icon.py`
- Fix:          Owner approved (2026-10-13) a glyph derived from the existing monochrome launcher layer; launcher
                icons untouched. The generator (standard library only) keeps the 72 dp visible region, crops to
                the artwork, thickens strokes 5 px (xxxhdpi source), fits Material's 20 dp live area in a 24 dp
                canvas and writes white+alpha `drawable-<density>/ic_stat_void_horizon.png`. `MediaPlayback`
                uses it as the small icon. `MediaPlaybackTest` now asserts the notification's icon resource.
- Verification: automated PASS — generator rerun "unchanged" (deterministic); patch script applied, rerun
                "Already applied"; lint 0 errors (7 known warnings); units; debug/test builds.
                device PASS (agent-observed) — full `connectedDebugAndroidTest` 48/48 (glyph at stroke 3 px)
                and `MediaPlaybackTest` 1/1 on the final 5 px glyph; fixture audits (panel, scriptlets, tabs,
                downloads, session restore) PASS. Quick-settings card with the fixture tone shows the horizon
                arc in the app-icon slot (`logs\bug023-card.png`, `logs\bug023-card2.png`, local); restored
                media page did not autoplay; `cmd media_session dispatch stop` → session inactive.
                The glyph is a wide, flat arc, so it is slim at 24 dp.
                owner-confirmed: PENDING — does the lock-screen mark look right?
- Commits:      `f1f4720`.

### BUG-022 — Initial about:blank clears the selected restored address
- Severity:     low (transient incorrect address during startup)
- Status:       Verified/Closed
- Found:        2026-10-12 (second full suite: 46/47)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / uncommitted restore slice
- Repro:        Restart with a saved selected tab; initial Gecko session about:blank arrives after the restored page was queued.
- Expected:     Saved address remains visible until the real committed location arrives (or a load error is explained).
- Actual:       The queued selected restore clears restoreUrl; the initial about:blank no longer satisfies the background-only guard and clears the visible address.
- Evidence:     AddressBarTest.disabledSearchShowsNoticeAndSendsNothing expected the saved fixture URL, observed an empty URL. Initial navigation was still completing; no search request leak established.
- Files:        `browser/BrowserTab.kt`, `SessionRestoreTest.kt`
- Root cause:   The deferred-load field was also used as initialization protection; selecting a restored tab removed it too early.
- Patch script: `tools/patches/BUG-022-restored-initial-location.py`
- Fix:          Keep a separate restored-address marker through initial about:blank; clear it on a real location or a different explicit load. Ignore its empty initial title.
- Verification: automated PASS — lint/build, 32/32 units. device PASS (agent-observed) —
                `SessionRestoreTest.bug022InitialBlankKeepsSelectedAndBackgroundRestoredAddresses`
                exercises both callback orders and empty initial title, then receives the real protected
                cold page and title. Final full suite 48/48, including the previously failing disabled-search test.
- Commits:      `54ca204`.

### BUG-021 — Bookmark storage accepts malformed and encoded separate-network web addresses
- Severity:     low (invalid saved entries; opening still uses the stricter address-input guard)
- Status:       Verified/Closed
- Found:        2026-10-12 (persistence boundary source review)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / restore slice
- Repro:        Add or read a bookmark record containing `https://bad host/`, `https://abc%2eonion/` or a trailing-dot `.i2p` host.
- Expected:     Invalid/unsupported addresses are refused by storage, consistent with opening a bookmark.
- Actual:       `BookmarkRules.acceptableUrl` delegates to NavigationPolicy, which allows HTTP(S) when Java URI has no host and misses encoded/trailing-dot markers.
- Evidence:     Exact source paths: BookmarkRules → NavigationPolicy; opening uses BrowserTab.submit → AddressInput, which already rejects these inputs. No browsing/search disclosure established.
- Files:        `profile/Bookmarks.kt`, new validator/store regressions
- Root cause:   A page-navigation scheme policy was used as a persisted URL validator.
- Patch script: `tools/patches/BUG-021-bookmark-url-validation.py`
- Fix:          Use the existing strict AddressInput resolver with search disabled; require a web Navigate result.
- Verification: Before fix: `:app:testDebugUnitTest --tests com.voidhorizon.browser.profile.BookmarkValidationTest`
                FAIL (1/2, malformed address accepted). After: automated PASS — 32/32 units, lint/build.
                device PASS (agent-observed) — BookmarkValidationTest refuses malformed/encoded records,
                preserves the original file and valid record, refuses invalid additions; existing bookmark UI/persistence
                tests also PASS in the final full 48/48 suite.
- Commits:      `4cf0d9e`.

### BUG-020 — Popup regression test taps before checking the fixture button is painted (test tooling)
- Severity:     low (verification reliability; product popup failure not reproduced in isolation)
- Status:       Verified/Closed (test tooling)
- Found:        2026-10-12 (full restore regression suite: 45/46)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / uncommitted restore slice
- Repro:        Full connected suite: `TabsTest.pageOpenedWindowsBecomeTabsAndBackReturnsToTheOpener` timed out waiting for a second tab; isolated rerun passed 1/1.
- Expected:     A fixture button is visibly rendered before the synthetic gesture, then the protected popup opens.
- Actual:       No popup request arrived after the single test tap; the test waits for title/load callbacks but not compositor paint.
- Evidence:     Full suite XML (local/ignored), `logs/restore-first-full-start.txt` server audit missing only tabpopw; isolated rerun requests arrived.
- Files:        `TabsTest.kt`
- Root cause:   Missing paint readiness is established in the helper. Exact reason for the original lost tap remains unconfirmed; a render/input timing race is an inference.
- Patch script: `tools/patches/tabs-test-paint-readiness.py`
- Fix:          Check actual GeckoView capture pixels at the fixture button before injecting its gesture. No product behavior change.
- Verification: automated PASS — lint/build. device PASS (agent-observed) — strengthened popup/media
                gestures passed in the final 48/48 suite; popup server audit: one protected document,
                allowed controls present, 0 ad/track arrivals. Original lost-tap timing remains an inference.
- Commits:      `f1df08a`.

### BUG-019 — Session restore can reopen a fresh-tab download offer
- Severity:     medium (unexpected repeat request/prompt after restart)
- Status:       Verified/Closed
- Found:        2026-10-12 (source review of the uncommitted session-restore slice)
- Device:       Pixel 9a, Android 17 / SDK 37, GeckoView 158.0.20261007201254, 0.1.0-debug / restore slice
- Repro:        Download or cancel a file from a fresh tab, background/kill the app, reopen it.
- Expected:     The blank tab remains blank; no repeated download request or offer.
- Actual:       New save logic fell back to the last requested URL even after Gecko reported a download.
- Evidence:     `savedAddress()` fallback plus `onExternalResponse()` did not clear `lastRequestedUrl`.
- Files:        `browser/BrowserTab.kt`, session restore tests
- Root cause:   BUG-018 restored the visible address, but retained the non-navigation request internally.
- Patch script: `tools/patches/BUG-019-download-session-restore.py`
- Fix:          Restore the last requested URL to the committed page (or null), clear the pending URL, save the corrected session.
- Verification: automated PASS — lint/build, 32/32 units. device PASS (agent-observed) —
                `SessionRestoreTest.bug019FreshDownloadIsNotASavedPage`: declined offer leaves New Tab,
                saved URL empty; the real session file read by a new store also has the blank tab.
                Final full suite 48/48; server audit: exactly one download request. Fixed before first commit.
- Commits:      `54ca204`.

### BUG-018 — After a download the address bar shows the download URL; a fresh tab is left blank
- Severity:     low (misleading address; no data or security impact)
- Status:       Verified/Closed
- Found:        2026-10-12 (agent, while screenshotting the downloads slice)
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug (uncommitted downloads slice)
- Repro:        1. New tab. 2. Enter `localhost:8711/download/tool.apk`. 3. Cancel (or accept) the download prompt.
- Expected:     A download does not navigate: the tab keeps the page it was showing and its address; a fresh tab
                returns to the New Tab panel.
- Actual:       Address bar keeps the typed download URL; a fresh tab shows a blank white page.
- Evidence:     `logs\download-prompt-apk.png` sequence (local).
- Files:        `browser/BrowserTab.kt`
- Root cause:   BUG-003 shows a typed address immediately; a download never commits a location, so nothing
                restores the address, and `started` stays true in a tab that never displayed a page.
- Patch script: `tools\patches\BUG-018-download-keeps-address.py`
- Fix:          The tab remembers the last committed location; when a response becomes a download it restores
                that address, stops the loading state, and a tab that never showed a page returns to New Tab.
- Verification: automated PASS — lint 0 errors (9 known), units 28/28. device PASS (agent-observed) —
                `DownloadsTest.bug018DownloadKeepsTheShownPageAndAFreshTabReturnsToNewTab` (page address kept;
                fresh tab back to New Tab), full suite 38/38; screenshot `logs\download-done.png` shows the New
                Tab panel with the "Saved to Download" card after a fresh-tab download.
                Fixed before the downloads code's first commit.
- Commits:      `12bd958`.

Awaiting owner verification:
BUG-017: Verified/Closed (`5cea647`; owner-confirmed 2026-10-12).
BUG-005: YouTube pre-roll ads (Fixed; `c681f75`) — confirm in everyday use (videos you watch).
BUG-016: Verified/Closed (`3140bc9`; owner-confirmed 2026-10-12).
BUG-014, BUG-015 are Verified/Closed (`78565f9`).

### BUG-017 — Fullscreen video keeps the browser chrome and fills only part of the screen
- Severity:     medium (video watching; no data or security impact)
- Status:       Verified/Closed (owner-confirmed 2026-10-12)
- Found:        2026-10-12 (owner report with screenshot)
- Device:       Owner's Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `3140bc9`
- Repro:        1. Play a YouTube video on `m.youtube.com`. 2. Tap the player's fullscreen button.
- Expected:     The video fills the whole screen: address bar, Shield strip, search row and system bars hidden;
                landscape video turns to landscape; Back (or the player's button) exits without reloading or
                interrupting playback.
- Actual:       Address bar, Shield strip and search row stay; the page area turns black with the video in its
                lower part ("like half of a screen"); portrait orientation.
- Evidence:     Owner screenshot (local, not committed).
- Files:        `browser/BrowserTab.kt`, `ui/BrowserScreen.kt`, `media/MediaPlayback.kt`
- Root cause:   Not implemented: GeckoView reports `ContentDelegate.onFullScreen(session, true)`; the app ignores it,
                so the page's fullscreen layout is drawn inside the unchanged, chrome-reduced GeckoView area.
- Patch script: `tools\patches\BUG-017-fullscreen-fixture.py`, `tools\patches\BUG-017-fullscreen.py`
- Fix:          BrowserTab tracks `onFullScreen` (reset on crash/replacement); BrowserScreen hides all browser
                chrome and safe-area padding, hides the system bars (transient on swipe), Back exits fullscreen
                first (`session.exitFullScreen()`). MediaPlayback reads `MediaSession.Delegate.onFullscreen`
                element width/height: wider-than-tall video → sensor landscape; exit → unspecified. No reload.
- Verification: Before: fixture `/fullscreen.html` reproduced it (chrome visible, block drawn low; the page itself
                reported `h=100`, so page-side viewport numbers cannot detect this bug).
                automated PASS — lint 0 errors (9 known), build; patch scripts idempotent.
                device PASS (agent-observed) — `FullscreenTest` 1/1: GeckoView covers >98 % of the window from y=0,
                address bar and Shield strip gone; Back → not fullscreen, chrome back, same URL. Full suite 24/24;
                panel + scriptlet audits PASS. Real YouTube (`m.youtube.com`): player fullscreen → 2424×1080
                landscape capture with only the video; Back → portrait with chrome; playback continued through both
                transitions, then stopped (0 players).
                owner-confirmed PASS (2026-10-12) — "fullscreen works"; it turns landscape and stays landscape
                until fullscreen is left (no portrait toggle), accepted as intended ("exact same way as Brave").
- Commits:      `5cea647`.

### BUG-016 — YouTube playback stops when the app goes to the background
- Severity:     high (Audio is King: user-started audio must survive backgrounding and screen-off)
- Status:       Verified/Closed (owner-confirmed background play, media-card and lock-screen pause/stop)
- Found:        2026-10-12 (owner report)
- Device:       Owner's Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `c681f75`
- Repro:        1. Play a YouTube video in VOID HORIZON. 2. Leave the app (Home) or turn the screen off.
- Expected:     Audio keeps playing, with a media notification to pause/stop; stop really stops.
- Actual:       Playback stops (owner: "Background play currently does not work; at least with youtube").
- Evidence:     Agent reproduction: YouTube's audio stream stopped within 3 s of Home while the process lived;
                fixture `/media-bg.html` (never pauses itself) kept playing (page reported `vis=hidden`,
                `paused=false`), then Android froze all 7 app processes between 60 and 90 s (`isFrozen=true`,
                cached procState, no foreground service).
- Files:        new `media/MediaPlayback.kt`, `media/MediaPlaybackService.kt`, `assets/shield/youtube-background.js`;
                `browser/BrowserTab.kt`, `VoidHorizonApp.kt`, `AndroidManifest.xml`, `strings.xml`, shield `manifest.json`
- Root cause:   Two: (1) no foreground service, so the cached-app freezer froze the backgrounded browser;
                (2) GeckoView marks the session inactive when its surface is destroyed (GeckoView.java 158
                `setActive(false)`), the page becomes `hidden`, and YouTube pauses itself on `visibilitychange`.
- Patch script: `tools\patches\BUG-016-media-fixture.py`, `BUG-016-background-media.py`, `BUG-016-fault-test-media.py`
- Fix:          (1) GeckoView `MediaSession.Delegate` → Android MediaSession + MediaStyle notification (play/pause,
                stop) + audio focus forwarded with `notifySystemAudioFocusChange` + becoming-noisy pause +
                `mediaPlayback` foreground service while media is active (paused: released after 10 min; not
                sticky; task removal stops media). Media-session notifications are exempt from the notification
                permission: no prompt. (2) YouTube-only MAIN-world script keeps the page "visible" (static
                manifest content script, independent of Shield site Off). No battery-optimization exemption.
- Verification: automated PASS — lint 0 errors (9 known), units, build; patch scripts idempotent.
                device PASS (agent-observed) — `MediaPlaybackTest` 1/1 (real tap → service + notification;
                Stop → both released, page paused); full suite 23/23; panel + scriptlet audits PASS;
                `Watch-UidSockets.ps1` 30 s: 1 approved endpoint, 0 unapproved.
                device PASS (agent-observed) — fixture tone, Home 150 s: 0 frozen processes, foreground service on,
                audio stream started throughout. `cmd media_session dispatch pause/play/stop` reached the page
                (pause → paused; play → resumed in background; stop → paused, service and notification gone);
                back in the app nothing resumed. YouTube (signed in), Home: audio stream still started at
                +4/+20/+40/+60 s (before: stopped by +3 s); quick-settings media card showed title, channel and
                pause while app notifications are "Off". `am kill` while backgrounded → reopen: 0 players, no service.
                owner-confirmed PASS (2026-10-12) — "background play works, pause and stop works from the media
                card and the lock screen and it's silence for sure". NOT RUN / not confirmed: headphone or
                Bluetooth disconnect pauses; swipe-away from Recents stops.
- Commits:      `3140bc9`.

### BUG-015 — Failed page loads show a blank white page with no explanation
- Severity:     medium (no feedback on network/security failures; HTTPS-only sites appear broken)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `2d711c1`
- Repro:        1. Enter `nonexistent-host.invalid` (DNS failure) or `expired.badssl.com` (expired certificate). 2. Press Go.
- Expected:     A trusted-UI message says what failed (no connection, unknown host, insecure certificate, no secure version) with Retry; never a certificate bypass.
- Actual:       Blank white content area, no notice, no retry; address bar keeps the requested URL. Expired certificate: same blank page (safe, but unexplained).
- Evidence:     Agent screenshots `logs\bug015-dns.png`, `logs\bug015-cert.png` (local only).
- Files:        `browser/BrowserTab.kt`, `ui/BrowserScreen.kt`, `res/values/strings.xml`
- Root cause:   `NavigationDelegate.onLoadError` is not implemented. GeckoView's default returns null, which halts the load with no error page (API 158: `onLoadError(GeckoSession, String, WebRequestError)`). `WebRequestError.ERROR_HTTPS_ONLY` (163) arrives through the same path, so the "continue to HTTP" interstitial recorded as an owner decision is not actually shown by this app.
- Patch script: `tools\patches\BUG-015-load-error-notice.py`
- Fix:          `onLoadError` records the failure (new `browser/LoadFailure.kt` maps WebRequestError code/category)
                and halts; the trusted notice card explains it with Retry and Dismiss. No certificate or HTTPS-only
                bypass. Retry re-requests the failed http(s) address via `load()` (Shield gate, navigation policy);
                a later successful page stop clears the notice.
- Verification: automated PASS — `LoadFailureTest` 4/4 (mapping incl. HTTPS-only, retry scope); units 21/21; lint 0 errors.
                device PASS (agent-observed) — `LoadErrorTest.bug015RefusedConnectionShowsRetryNoticeAndRetryRequestsAgain`
                (refused local port → notice, Retry → same failure again); full suite 20/20. By hand:
                `nonexistent-host.invalid` → "address couldn't be found" (`logs\bug015-after-dns.png`);
                `expired.badssl.com` → "can't be trusted … no option to continue anyway" (`logs\bug015-after-cert.png`).
                HTTPS-only (ERROR_HTTPS_ONLY) on the phone: NOT RUN — `neverssl.com` now redirects to an HTTPS host.
- Commits:      `78565f9`.

### BUG-014 — Tapping the address bar places the caret instead of selecting the URL
- Severity:     medium (typing a new address splices it into the old one and navigates to a bogus host)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, 0.1.0-debug / `2d711c1`, touch mode on
- Repro:        1. Load any page (address bar shows its URL). 2. Tap the middle of the address bar once. 3. Type an address and press Go.
- Expected:     The first tap selects the whole address (BUG-002 intent), so typing replaces it.
- Actual:       Caret at the tap position, nothing selected; typed text is inserted mid-URL
                (observed `https://m.you` + typed text + `tube.com/…`), and Go submits the spliced string.
- Evidence:     Agent screenshot `logs\bug014-tap.png`; UI dump of the spliced field (local only).
- Files:        `ui/BrowserScreen.kt`, `AddressBarTest.kt`
- Root cause:   On a touch, Compose's text field first requests focus (our `onFocusChanged` selects all), then
                applies the tap's cursor placement through `onValueChange`, overwriting the selection.
                Instrumented tests used `performTextReplacement`, which replaces the whole field and masked it.
- Patch script: `tools\patches\BUG-014-address-select-all-on-tap.py`
- Fix:          The first selection-only change after focus is turned back into select-all; later taps and edits are
                untouched. (Side effect: a D-pad/arrow move as the very first action after keyboard focus is absorbed once.)
- Verification: device PASS (agent-observed) — `AddressBarTest.bug014TapSelectsTheWholeAddress` (touch click on a
                URL-filled bar → selection 0..length; typed text replaces it); full suite 20/20. By hand: a tap selected
                the whole URL (`logs\bug014-after-tap.png`) and typing without select-all loaded the new address cleanly.
- Commits:      `78565f9`.
BUG-013: control-channel startup timeout is Verified/Closed.
BUG-008 … BUG-012 are Verified/Closed after the Shield panel phone regressions.
BUG-006 closed after source/unit/phone regression verification.
BUG-007 closed after phone keyboard-dismissal regression verification.
BUG-001 … BUG-004 are Verified/Closed (entries kept below).

### BUG-005 — YouTube ads still appear with Horizon Shield
- Severity:     medium
- Status:       Verified/Closed (owner-confirmed, 2026-10-25; personal release 0.1.2).
- Owner evidence: usual YouTube videos start without pre-roll; playback is audible and
  Stop works. This confirms the reported scenario, not every video/ad format or
  screen-off/headphone/interruption behavior. GeckoView 158.0.20261021001945,
  Pixel 9a / Android 17 SDK 37, personal release 0.1.2 / versionCode 3.
- Found:        2026-10-12 (owner report this session)
- Device:       Owner's Pixel 9a, Android 17 (SDK 37); installed GeckoView 158.0.20261007201254, 0.1.0-debug / `57c1957`; exact page/ad format not captured
- Repro:        Owner, 2026-10-12: on an `m.youtube.com` watch page, pressing play starts a pre-roll
                ("Sponsored · 0:05", "Visit Advertiser") before the video (owner screenshot).
- Expected:     Supported YouTube ad rules prevent ads while keeping user-started playback working.
- Actual:       Ads still appear; no claim that every YouTube ad is blocked.
- Evidence:     Owner report; agent reproduction NOT RUN.
- Files:        `tools/shield/src/`, bundled lists and generated Shield assets
- Root cause:   Established from the shipped rules and engine (2026-10-12, Claude Code session):
                (1) The bundled EasyList has **0** scriptlet (`+js`) rules; its YouTube rules are cosmetic
                (feed/shelf/companion ad slots, incl. `m.youtube.com`) plus `youtube.com/pagead/` and
                `/youtubei/v1/player/ad_break` URLs. EasyPrivacy covers ad-stats pings only.
                (2) YouTube video ads (pre-/mid-roll) are described inside the same first-party player
                response that carries the video (`/youtubei/v1/player`, inline initial player data), so
                network rules cannot remove them without breaking playback; blockers that succeed rewrite
                that data with scriptlets (e.g. uBO `json-prune`/`set-constant`) from lists such as uBlock filters.
                (3) Ghostery 2.20.1 supports scriptlets only with a resources bundle in uBlock Origin's
                `resources.json` format (its own helper downloads it from Ghostery's CDN, which we never call).
                Those scriptlets and the uBlock filters list are **GPL-3.0**; Firefox uses the "pull" path
                (content script → background → `<script>` injection at document_start).
                (4) Ghostery's Firefox path cannot work on YouTube anyway: `m.youtube.com` enforces three CSPs
                (host allowlist without `blob:`, nonce + `strict-dynamic`, Trusted Types; checked 2026-10-12),
                and the player data is inline, so a late `blob:` script is refused or too late.
- Patch script: `tools\patches\BUG-005-youtube-scriptlets.py`
- Fix:          Owner chose option A (GPL-3.0 approved). uBO resources + 39-rule YouTube subset of uBlock filters,
                pinned (Ghostery mirror, v2.20.1 commit), compiled into engine.bin at build time. Shield 0.4.0
                registers each YouTube host's scriptlets with Gecko MV2 `contentScripts.register` in the MAIN
                world at document_start (outside page CSP, before page scripts); normal browsing excludes Off
                sites, private sessions keep a separate registration; Ghostery's blob: path disabled. No video-host
                blocks, no player replacement, no new network traffic.
- Verification: automated PASS — Node 23/23 (incl. m.youtube.com scriptlets, YouTube-only scope, video data allowed);
                deterministic rebuild; lint 0 errors; units 21/21.
                device PASS (agent-observed) — `ScriptletTest` 2/2 + `verify_scriptlets.py`: under YouTube's three CSPs
                the inline ad fields were removed before the page's own script read them (video data kept); Off for
                the site → untouched; private session → removed; back On → removed. Full phone suite 22/22; panel audit
                PASS; `Watch-UidSockets.ps1` 30 s: 1 approved endpoint, 0 unapproved.
                device PASS (agent-observed) — real YouTube, signed out, `m.youtube.com`: two monetized music videos
                started straight into the content after pressing play (`0:00 / 4:42`, `0:00 / 4:23`), no Sponsored
                overlay (`logs\bug005-yt-play-*.png`, `logs\bug005-yt2-play-*.png`). Pre-roll is not served on every
                play, so two samples are encouraging, not proof. After navigating away, 0 active audio players.
                device PASS (agent-observed) — signed in (owner logged in; not visible in screenshots):
                3/3 monetized videos started straight into content after play, no Sponsored overlay.
                owner-confirmed PASS (2026-10-25): usual videos have no pre-roll; audible play/Stop work on 0.1.2.
- Commits:      `c681f75`.

### BUG-013 — A failed control channel leaves request decisions awaiting initialization forever
- Severity:     medium (startup recovery)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Final source review after `4c7d5d2`; Pixel 9a / Android 17 / GeckoView 158 / Shield 0.3.3
- Repro:        Control port cannot connect; Shield times out; explicitly choose Browse without Shield.
- Expected:     Startup fails closed; the explicit unprotected choice can release the pending page.
- Actual:       Retry limit returned without settling the configuration promise, so onBeforeRequest awaited it indefinitely even after the explicit choice.
- Evidence:     Blocking decision awaits Promise.all(engine, metadata, configuration); only INIT or invalid prefs settled configuration.
- Files:        `tools/shield/src/background.js`, `engine/BrowserEngine.kt`, `ShieldStartupFailureTest.kt`
- Root cause:   Control initialization lacked an independent deadline (a native port may also remain queued without disconnecting).
- Patch script: `tools/patches/BUG-013-shield-control-startup-timeout.py`
- Fix:          Reject initialization after 15 seconds; retain app's fail-closed navigation gate. Only an explicit unprotected choice releases it. Fault injection is guarded to debug builds.
- Verification: automated PASS — lint/build, 17 units and 16 Node checks. device PASS
                (agent-observed) — isolated fault variant 1/1 on Shield 0.3.4; server audit
                found 0 arrivals before the explicit choice, then all 3 ad/track targets and
                the allowed image arrived. Normal regression results recorded in HANDOFF.
                First combined report treated a JUnit assumption as a failure despite Gradle
                exit 0; test now explicitly checks normal startup unless fault mode is requested.
- Commits:      `2d711c1`.

### BUG-008 — Shield panel keeps the old session's protection handle after recovery
- Severity:     medium
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Source review of uncommitted Shield panel; Pixel 9a / Android 17 / GeckoView 158
- Repro:        Open a page, replace a crashed session via Reload, then inspect the panel.
- Expected:     Panel follows the new session's page, counts and site controls.
- Actual:       Initial panel integration kept a val pointing to the old session's ShieldPage.
- Evidence:     Source lifetime review; phone regression pending.
- Files:        `browser/BrowserTab.kt`, `ShieldPanelTest.kt`
- Root cause:   Session was replaced without replacing its UI protection handle.
- Patch script: `tools/patches/BUG-008-shield-page-after-session-replacement.py`
- Fix:          Unbind old session; replace observable ShieldPage with the new session's binding.
- Verification: device PASS (agent-observed) — `bug008RecoveryReplacesTheProtectionHandle`
                invokes the actual explicit recovery routine, verifies a new session/handle and receives
                real fixture blocks. Final phone suite 17/17. Actual renderer death is a separate NOT RUN check.
- Commits:      `4c7d5d2`.

### BUG-009 — Ordinary domains lose subdomain exception scope with experimental PSL flags
- Severity:     medium
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Node policy tests; uncommitted Shield panel / tldts-experimental 7.4.18
- Repro:        Resolve `https://sub.example.com/` as a site key.
- Expected:     `example.com`, with private hosting suffixes kept separate.
- Actual:       Initial code gated domain on isIcann/isPrivate, yielding the exact subdomain for ordinary TLDs.
- Evidence:     PSL test FAIL; direct package parse has domain=`evil.com` but isIcann=false for `example.co.uk.evil.com`.
- Files:        New `tools/shield/src/site-policy.js`, `policy.test.mjs`
- Root cause:   Experimental PSL compresses ordinary TLD flags; domain is authoritative.
- Patch script: Not needed — fixed in new files before their first commit.
- Fix:          Use parsed domain; reject recognized public-suffix-only input; IP/localhost exact-host fallback.
- Verification: automated PASS — PSL/co.uk/private suffix/IDNA/lookalike checks;
                device PASS (agent-observed) — `bug009OrdinaryDomainUsesTheRegistrableSiteOnDevice`
                observes the bundled extension resolve IANA's reserved `a.example.com` to `example.com`.
                Server audit also proves the normal localhost choice does not exempt the different IP site.
- Commits:      `4c7d5d2`.

### BUG-010 — Shield cannot bind per-page state without the Gecko content-messaging permission
- Severity:     medium
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a / Android 17 / GeckoView 158 / uncommitted Shield 0.3.0
- Repro:        Load the fixture and open the panel.
- Expected:     The top-level extension content script binds its actual GeckoSession to page state.
- Actual:       No page snapshot; tests time out. Gecko rejects the native message as Unexpected messaging sender.
- Evidence:     Bounded PID-scoped `logs/panel-live.txt`; GeckoViewWebExtension.sys.mjs line 208. Source docs require nativeMessagingFromContent.
- Files:        `assets/shield/manifest.json`, `shield/ShieldController.kt`
- Root cause:   nativeMessaging/geckoViewAddons allow background messaging but not content-script native messaging.
- Patch script: `tools/patches/shield-panel-hardening.py`
- Fix:          Add privileged built-in extension permission; read-only BIND handler verifies extension ID, sender environment, actual session, top frame and URL. Site control remains background-only. Bump extension to 0.3.1 so ensureBuiltIn refreshes its manifest.
- Verification: device PASS (agent-observed) — normal/private binding, panel controls and counts
                work after reinstall-over; final full suite 17/17. No web-page-to-native command bridge exposed.
- Commits:      `4c7d5d2`.

### BUG-011 — Private page counts can be lost before the native session binding arrives
- Severity:     low (diagnostic count; requests remain blocked)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a / Android 17 / GeckoView 158 / uncommitted Shield 0.3.1
- Repro:        Open a private fixture session while a normal site exception is active; wait for its three-block state.
- Expected:     Private page is protected and its ephemeral count reflects observed cancellations.
- Actual:       Private count test times out; normal page binding and recovery test pass. Fixture requests are blocked.
- Evidence:     Targeted phone suite 1/3; private fixture resources did not reach server. Native handler discards unbound private STATE events.
- Files:        `shield/ShieldController.kt`, `tools/shield/src/background.js`
- Root cause:   Content-process BIND can arrive after early STATE events; the initial BIND snapshot predates those decisions.
- Patch script: `tools/patches/BUG-011-private-count-resync.py`
- Fix:          Request a fresh background snapshot after validating/binding the real session. Keep unbound private state uncached.
- Verification: device PASS (agent-observed) — private fixture remains protected while normal is Off,
                receives its current count, and normal state stays separate; server audit: 0 private ad/track arrivals,
                allowed control arrived. Temporary metadata trace showed BIND's count 2 after an unbound count 3;
                refresh returned the current count. Later Gecko retries had distinct IDs and increased it to 5.
                The test's incorrect fixed count=3 assumption was also corrected. Final full suite 17/17.
- Commits:      `4c7d5d2`.

### BUG-012 — Shield site controls become unavailable after an SPA/fragment URL change
- Severity:     medium
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Source review of uncommitted Shield 0.3.2; Pixel 9a / Android 17 / GeckoView 158
- Repro:        Load a protected document, then change its same-origin URL with history.pushState or a fragment.
- Expected:     Panel keeps the same document count and permits a site choice without a reload.
- Actual:       BrowserTab URL changes; extension snapshot keeps the first main-frame URL; strict panel URL comparison hides the controls.
- Evidence:     Source mismatch; deterministic SPA fixture added for phone regression.
- Files:        `tools/shield/src/background.js`, new `site-policy.js`, `ShieldPanelTest.kt`
- Root cause:   State was updated on main-frame network requests only, missing same-document URL changes.
- Patch script: `tools/patches/BUG-012-shield-spa-location.py`
- Fix:          Follow browser-owned tabs.onUpdated URL events for the same origin, retain generation/counts, reject cross-origin changes in this path.
- Verification: automated PASS — same-origin URL/count preservation and cross-origin rejection;
                device PASS (agent-observed) — `bug012SpaLocationKeepsSiteControlsAndDocumentCount`
                proves history.pushState updates the visible URL and snapshot, retains generation/count and
                leaves the site controls present. Server audit: 0 ad/track arrivals, allowed control arrived.
- Commits:      `4c7d5d2`.

### BUG-007 — Search settings leave the address keyboard open
- Severity:     low (less room for settings, especially with large text)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a / Android 17 / GeckoView 158 / uncommitted search slice
- Repro:        Focus the address bar, then tap Search: DuckDuckGo.
- Expected:     Keyboard dismisses while the search settings dialog is open.
- Actual:       Address keyboard stays visible behind the dialog.
- Evidence:     Agent-observed screenshot `logs/search-options.png` (local only).
- Files:        New `ui/SearchOptions.kt`, `SearchSubmissionTest.kt`
- Root cause:   New settings control did not hide the keyboard/release address focus.
- Patch script: None needed — fixed in new files before their first implementation commit.
- Fix:          Hide keyboard and clear focus before opening the dialog.
- Verification: device PASS (agent-observed) — `searchOptionsDismissTheAddressKeyboard`
                observes IME visible before the control tap, hidden afterwards, and both provider choices present.
                Final full phone suite 12/12; lint 0 errors, unit 17/17, debug/test builds PASS.
- Commits:      `4b75f29`

### BUG-006 — Malformed separate-network addresses can fall through to search
- Severity:     high (privacy once a search provider is enabled)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Source review before DuckDuckGo integration; Pixel 9a / Android 17 / GeckoView 158 / `57c1957`
- Repro:        Submit `https://abc.onion/a b`, `abc.onion.`, or `https://abc%2eonion/` after enabling a provider.
- Expected:     Separate-network notice; no clear-web navigation/search.
- Actual:       URI parse failure or trailing/encoded dot can yield NoSearchProvider; replacing that fallback with search would disclose the input.
- Evidence:     `AddressInput.resolve` parses explicit web URLs before scanning search-like text; trailing-dot host misses the suffix check.
- Files:        `browser/AddressInput.kt`, its unit/device tests
- Root cause:   Separate-network detection runs only on parsed hosts or one whitespace branch, not before all search fallbacks.
- Patch script: `tools/patches/duckduckgo-search.py`, `tools/patches/search-network-marker-hardening.py`
- Fix:          Preflight separate-network markers before any fallback; malformed explicit web URLs get a local invalid-address notice.
- Verification: automated PASS — 17/17 units, lint 0 errors, debug/test APK build;
                device PASS (agent-observed) — `SearchSubmissionTest.bug006SeparateNetworkInputNeverChangesThePage`
                checks malformed `.onion`, trailing-dot `.onion`, encoded `.i2p` input keeps the page unchanged
                and displays the separate-network notice. Full phone suite 11/11 with APK-retention property.
                First run 10/11: unrelated prior DuckDuckGo redirect raced the unchanged-URL assertion;
                test now starts from a stable local fixture. Unicode labels/dots and invalid-percent edge cases unit-tested.
- Commits:      `4b75f29`

### BUG-004 — Outside touch mode, focus returns to the address bar after Go
- Severity:     low (accessibility: hardware keyboard, D-pad, switch access)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Shield 0.2.0, uncommitted)
- Repro:        1. Leave touch mode (any hardware key event, e.g. `adb shell input keyevent 66`;
                `dumpsys window` shows `mInTouchMode=false`). 2. Type an address, press Go/Enter.
- Expected:     Keyboard focus moves to the page.
- Actual:       Focus is cleared, Android re-assigns it to the first focusable view — the address bar.
                `AddressBarTest.goSubmitsReleasesFocusAndShowsTypedAddress` fails (it passed in touch mode).
- Evidence:     instrumented run 2026-10-12 (7/8, this test failing), `mInTouchMode=false`.
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   BUG-003's fix only cleared focus; outside touch mode Android immediately gives focus to the
                first focusable view instead of leaving it unassigned.
- Patch script: `tools\patches\BUG-004-focus-page-after-go.py`
- Fix:          A successful Go asks the tab's GeckoView to take focus (after it is composed).
- Verification: device PASS — instrumented suite 8/8 with `mInTouchMode=false` verified before and after
                the run (the same test failed in that mode before the fix); also 8/8 in touch mode.
- Commits:      `57c1957`

### BUG-003 — Address bar stays focused and empty after submitting
- Severity:     low (UX; keyboard covers the page, address not shown while loading)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Phase 1 slice 1, uncommitted)
- Repro:        1. Tap the address bar. 2. Type `localhost:8711/cold.html?run=x`. 3. Press Enter (adb `input keyevent 66`).
- Expected:     Keyboard closes; the bar shows the requested address while it loads, then the committed address.
- Actual:       Page loads, but the bar stays focused, empty (hint shown), keyboard up.
- Evidence:     `logs\vh_shot_shell3_loaded.png` (local).
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   After submit, focus was not cleared; the focus handler re-entered edit mode and copied
                the not-yet-committed (empty) address into the field.
- Patch script: `tools\patches\BUG-003-address-bar-after-submit.py`
- Fix:          A user-typed submission shows its URL immediately (page-initiated loads still wait for the
                engine's committed location, to avoid address spoofing); focus is cleared with `force = true`.
- Verification: device PASS — instrumented `AddressBarTest.goSubmitsReleasesFocusAndShowsTypedAddress`
                on the Pixel 9a (IME Go → field not focused, typed address shown). Screenshot
                `logs\vh_shot_shell4.png` shows the typed URL during load.
                Note: `adb shell input keyevent 66` is a hardware-key event that leaves touch mode; Android
                then moves focus back to the first focusable view (the address bar, URL selected). Physical
                keyboards behave the same; on-screen Go does not. Owner hand-check with the on-screen Go
                key is still welcome.
- Commits:      `3566580` (fixed before the slice's first commit; patch script included)

### BUG-002 — Address bar shows and pre-fills `about:blank`
- Severity:     low (UX; no security impact — the app refused to open it)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37), GeckoView 158.0.20261007201254, build 0.1.0-debug (Phase 1 slice 1, uncommitted)
- Repro:        1. Launch the app (new tab). 2. Observe the address bar. 3. Tap it and press Enter.
- Expected:     Empty field with the "Enter a web address" hint; focusing it lets the user type a new address.
- Actual:       Field shows `about:blank` (the fresh GeckoSession's initial location); focusing pre-fills it,
                so Enter submits `about:blank` → "only http and https addresses" notice.
- Evidence:     `logs\vh_shot_shell1.png`, `logs\vh_shot_shell2.png` (local).
- Files:        `app/src/main/java/com/voidhorizon/browser/browser/BrowserTab.kt`,
                `app/src/main/java/com/voidhorizon/browser/ui/BrowserScreen.kt`
- Root cause:   `onLocationChange` copied every location, including the initial `about:blank`, into the visible address.
- Patch script: `tools\patches\BUG-002-address-bar-about-blank.py`
- Fix:          `about:blank` is shown as an empty address; focusing the field selects all text so typing replaces it.
                The first version of the patch script was not idempotent (second run aborted, nothing written);
                fixed before commit — both runs now report "already applied".
- Verification: device PASS — after the fix the new tab shows the hint, typed text replaces it and the
                fixture loads (`logs\vh_shot_shell3_typed.png`, run `app2`: 7 requests, 0 LEAKs).
- Commits:      `3566580` (fixed before the slice's first commit; patch script included)

## Upstream / engine gaps

Engine and platform limits, kept separate from app defects. Evidence and runs:
`docs/ARCHITECTURE.md` §5.

- **GAP-WV-1 — WebView: subresource redirect hops bypass `shouldInterceptRequest`.**
  Allowed URL → 302 → blocked URL is fetched (run `wvredir1`, Pixel 9a,
  WebView 156.0.8078.25). No network-level mitigation in the WebView API.
- **GAP-WV-2 — WebView: WebSocket handshakes bypass `shouldInterceptRequest`**
  (run `wvws1`). Only a page-level document-start shim is possible.
- **GAP-WV-3 — WebView: service-worker fetches need the process-wide
  `ServiceWorkerController` client** (control run `wvswoff1` leaked; `wvswon1` blocked).
- **GAP-GK-1 — GeckoView: self-initiated traffic on first run** — 27.6 MB from
  Mozilla Remote Settings (tracking-protection lists, certificate revocation
  data, signatures) with the services that GeckoView settings expose turned off
  (run `gkfirst1`, GeckoView 158).
- **GAP-GK-2 — GeckoView: Safe Browsing v5 list update to
  `safebrowsing.googleapis.com` despite `ContentBlocking.SafeBrowsing.NONE`**
  and the v4 `browser.safebrowsing.*` prefs off (run `gkfirst1`).
  **Worked around** in the spike by also disabling
  `browser.safebrowsing.provider.google5.enabled`,
  `features.{malware,phishing,harmfuladdon}.update` and
  `downloads.remote.enabled` (`tools\patches\spike_gecko_safebrowsing_off.py`);
  device-verified 0 Google hosts in run `gkfirst2`. Must be re-checked on every
  Gecko bump (pref names can change).
- **GAP-GK-3 — GeckoView: scripted popups need a user gesture** (popup
  blocker); default browser behaviour, noted for popup tests (`gkpopup1`).
- **GAP-GK-4 — GeckoView: add-on blocklist cannot be turned off alone.**
  Owner wanted `blocklists/addons-bloomfilters` off, but
  `extensions.blocklist.enabled=false` also disables the GPU blocklist the
  owner keeps (`Blocklist.sys.mjs` `GfxBlocklistRS._ensureInitialized`).
  Approved with note: stays on; hosts are the already-approved Mozilla Remote
  Settings hosts (run `gkfirst3`).
- **GAP-GK-5 — GeckoView: password-recipes sync cannot be turned off by pref.**
  `signon.recipes.remoteRecipes.enabled=false` only stops Gecko from using the
  recipes; Remote Settings still syncs `main/password-recipes` because Gecko
  ships a dump for it (`remote-settings.sys.mjs` `_client`). Approved with
  note: same Mozilla hosts (run `gkfirst3`).
- **GAP-GK-6 — GeckoView: in-process DNS queries (HTTPS records).** With
  `network.dns.native_https_query=true` (Gecko default), a fresh profile sent
  UDP/53 from the app's own socket to the phone's configured resolver
  (fresh-profile app run, 2026-10-12; Private DNS was off). Not a third party,
  but it may **bypass Android Private DNS** when that is on — untested (needs a
  phone-settings change → owner gate). Turning the pref off would route lookups
  through the system resolver but lose HTTPS-record features (e.g. ECH hints).
  Owner decision pending.

---

- **GAP-GK-7 — GeckoView 158 exposes a session-scoped HTTP exception, not a
  one-navigation exception.** Pinned source `FIREFOX_158_0_BUILD2`:
  `GeckoSession` exposes `document.reloadWithHttpsOnlyException()` to custom error
  documents. `WindowGlobalParent.cpp:1792–1795` adds an exact-principal
  `https-only-load-insecure` permission with `LOAD_INSECURE_ALLOW_SESSION` /
  `EXPIRE_SESSION`. Public LoadFlags has no HTTPS-only exemption and the public
  ContentPermission converter omits that permission. Owner approved session scope
  2026-10-15. The phone and PermissionManager source additionally show forced sharing
  across private/container contexts. Normal-only action plus independent private
  transport guard is the implemented boundary (BUG-050). See HTTP-EXCEPTIONS.
- **GAP-GK-8 — HTTPS-only timeout detection can issue an HTTP probe.** Source
  `nsHTTPSOnlyUtils.cpp:1186–1283` creates a conditional anonymous root-origin HTTP
  request to shorten HTTPS timeouts, bypassing HTTPS upgrade. The pinned
  `StaticPrefList.yaml:5060–5070` defaults the helper on with a 2200 ms timer;
  original app prefs did not override it. Requested path is omitted. The HTTP slice
  now pins the helper false (24/24 prefs source-verified); delayed-TLS fixture audits
  observe zero root probes. No global HTTPS-only disable. See HTTP-EXCEPTIONS.
- **GAP-GK-9 — One-off stall of an out-of-process (Fission) frame.** Observed once
  (2026-10-14, GeckoView 158.0.20261007201254, BUG-035): a cross-site frame document was
  fetched (server 200) but its content was never parsed, so the page never stopped loading.
  App/Shield/freezer causes are ruled out (BUG-035). Not reproduced on 158.0.20261021001945
  in 331 targeted probe loads. Impact if it recurs: a page's progress never finishes while
  the frame stays blank (recovery behavior unobserved, since it never reproduced). `FramePageStopProbeTest` and
  `verify_frame_probe.py` run every full suite. On recurrence, capture `VHFrameProbe`
  process state and check Bugzilla before any workaround.
- **GAP-GK-10 — GeckoView 159 left the built-in Shield user-disabled after the engine
  update.** Found 2026-10-27 (BUG-073): a profile last run on 158.0.20261021001945 started
  159.0.20261022150525 with `horizon-shield@voidhorizon.browser` at `userDisabled=true`
  (`DisabledFlags.USER`); a fresh 159 profile is unaffected. No app code path disables it;
  no upstream report found. App defense (BUG-073): clear only USER/APP flags on that built-in,
  never blocklist/signature flags. Re-check on every Gecko bump (install a new engine over a
  profile from the previous one; `Shield was disabled by the engine` in logcat means it recurred).
- **GAP-SH-1 — Ghostery 2.20.1 drops uBO `$method` rules.** Found 2026-10-27 by the
  offline YouTube check: `/\.googlevideo\.com\/videoplayback\?expire=…&/$xhr,3p,method=get,domain=www.youtube.com`
  (uBO `quick-fixes.txt:95`, stale-expiry ad segments) is in the bundled subset, but
  `NetworkFilter.parse` returns null for the `method=` option, so it never loads. Affects
  `www.youtube.com` only (the phone uses `m.youtube.com`). Tracked as the `unsupported` case
  `ubo-stale-videoplayback` in `tools/shield/youtube-cases.json`, which fails when a Ghostery
  update starts loading it. Filter-engine limit, not an app bug.

## Entry format

IDs are never reused; closed entries are kept. Statuses: **Open**,
**Investigating**, **Fixed — awaiting verification**, **Verified/Closed**,
**Blocked**. Close a product bug only with device evidence.

```text
### BUG-00N — <title>
- Severity:     critical / high / medium / low
- Status:       Open
- Found:        YYYY-MM-DD
- Device:       <model>, Android <release> (SDK <n>), engine <name/version>, build <versionName / commit>
- Repro:        1. ... 2. ...
- Expected:     ...
- Actual:       ...
- Evidence:     logs\... / screenshot path (redacted; no URLs with queries, tokens, cookies)
- Files:        ...
- Root cause:   ...
- Patch script: tools\patches\BUG-00N-....py
- Fix:          ...
- Verification: <commands + labelled results>
- Commits:      <hash(es), recorded in the next docs commit>
```

## Closed bugs

### BUG-001 — Instrumented tests crash on Android 17 (Espresso 3.5.0 reflection)
- Severity:     low (test tooling only; no user-facing effect)
- Status:       Verified/Closed
- Found:        2026-10-12
- Device:       Pixel 9a, Android 17 (SDK 37, build DP11.260918.006), no engine, build 0.1.0-debug (uncommitted scaffold)
- Repro:        1. `.\gradlew.bat connectedDebugAndroidTest -Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true` on the phone.
- Expected:     `FoundationLaunchTest` runs its 3 tests.
- Actual:       All 3 fail before any assertion:
                `NoSuchMethodException: android.hardware.input.InputManager.getInstance []`
                at `androidx.test.espresso.Espresso.onIdle`, via Compose `EspressoLink.runUntilIdle`.
- Evidence:     `logs\connected-tests.txt` (local, ignored); stack trace from
                `app\build\outputs\androidTest-results\connected\...`.
- Files:        `gradle\libs.versions.toml`, `app\build.gradle.kts`
- Root cause:   Compose `ui-test-junit4` 1.12.1 resolves `espresso-core` 3.5.0 transitively.
                3.5.0 reflectively calls the hidden `InputManager.getInstance()`, removed on API 37.
                Upstream fixed it in espresso-core 3.7.0 ("Use getSystemService instead of
                reflective InputManager.getInstance").
- Patch script: `tools\patches\BUG-001-espresso-api37.py`
- Fix:          Pin `androidx.test.espresso:espresso-core:3.7.0` on the androidTest classpath
                (dependency report: `3.5.0 -> 3.7.0`).
- Verification: device PASS — `connectedDebugAndroidTest` on Pixel 9a / Android 17: 3 tests, 0 failures.
- Commits:      `22f26df` (fix landed together with the scaffold it was found in)
