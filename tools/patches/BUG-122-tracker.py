"""Bug Tracker entries for BUG-122 (tools, several phones) and BUG-123 (page share button)."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("**Next free ID:** `BUG-122`\n\n**Open:** none. BUG-120",
         "**Next free ID:** `BUG-124`\n\n**Open:** BUG-123 (Investigating). BUG-122 (device tooling) Verified/Closed 2026-12-25. BUG-120"),
        ("### BUG-121 — YouTube Layer 1", '''### BUG-123 — A page's own Share button does nothing (YouTube)
- Found 2026-12-25 (owner: "you press the share button on youtube and it does nothing"); medium.
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19 and 0.1.19-debug, GeckoView 162.0.20261218144139.
- Status: **Investigating**.
- Repro: open a video on m.youtube.com, tap **Share** under the video.
- Expected: Android's share sheet opens with the video's link.
- Actual: nothing happens.
- Root cause: GeckoView offers pages `navigator.share`, but `PagePrompts` did not override `onSharePrompt`. Its default
  returns null, which the engine answers as dismissed, so the page sees a share the user cancelled and shows nothing.
  Web Share was listed as not handled in `docs/PAGE-PROMPTS.md` (BUG-078, 2026-10-28) and never followed up.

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
  debug tools refused while the Pixel 10 was selected.

### BUG-121 — YouTube Layer 1'''),
    ]),
])
