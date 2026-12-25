"""BUG-123 fixed and proven on the phone; BUG-124 (landscape date picker) logged."""
from patch_support import apply

apply([
    ("Bug Tracker.md", [
        ("**Next free ID:** `BUG-124`", "**Next free ID:** `BUG-125`"),
        ("**Open:** BUG-123 (Investigating). BUG-122",
         "**Open:** BUG-124 (low). BUG-123 Fixed — awaiting verification (owner; device PASS). BUG-122"),
        ('''### BUG-123 — A page's own Share button does nothing (YouTube)
''', '''### BUG-124 — Date picker cuts off the last week when the phone is sideways
- Found 2026-12-25 (Claude Code, phone suite run with the Pixel 9a in landscape); low.
- Device/build: Pixel 9a / Android 17 / SDK 37, 0.1.19-debug, GeckoView 162.0.20261218144139.
- Status: **Open**. Older than BUG-123 and unrelated to it.
- Repro: turn the phone sideways, open a page with a date field, tap the field, look at a month with five or more weeks.
- Expected: every day can be tapped, by scrolling if needed.
- Actual: the last week (25–31 October in the test) is hidden behind **Clear / Cancel / OK**.
- Evidence: `PagePromptsTest#dateTimeAndColorPickersReturnExactInputValues` failed twice in landscape
  (`logs/green-prompts`, `logs/date-again`; screenshot `logs/date-picker.png`, local only) and passes upright.
  Text size ruled out.
- Affected: the date dialog in `ui/PagePromptDialog.kt`.
- Workaround: hold the phone upright. Run the phone suite upright until this is fixed.

### BUG-123 — A page's own Share button does nothing (YouTube)
'''),
        ("0.1.19 and 0.1.19-debug, GeckoView 162.0.20261218144139.\n- Status: **Investigating**.",
         "0.1.19 and 0.1.19-debug, GeckoView 162.0.20261218144139.\n- Status: **Fixed — awaiting verification** (owner: share a video to a real app). Not in daily 0.1.19."),
        ('''  Web Share was listed as not handled in `docs/PAGE-PROMPTS.md` (BUG-078, 2026-10-28) and never followed up.
''', '''  Web Share was listed as not handled in `docs/PAGE-PROMPTS.md` (BUG-078, 2026-10-28) and never followed up.
- Fix (`tools/patches/BUG-123.py`, tests `BUG-123-tests.py`): `onSharePrompt` opens Android's share sheet with the page's
  text and link. Unsafe links (credentials, non-web schemes, `.onion`/`.i2p`) are refused with a short message; a
  request older than 5 seconds is dropped. The page learns only that its request was handed over.
- Files: `prompts/PagePrompts.kt`, `browser/PageShare.kt`, `ui/PagePromptDialog.kt`, `ui/PageShareButton.kt`.
- Verification: before the fix the fixture page got `AbortError` (test failed, `logs/red-share`). After it: automated
  PASS — JVM 193/193, lint 0 errors; device PASS (agent-observed, Pixel 9a debug) — 4 new phone tests and their server
  audits, and on real YouTube **Share** opened Android's sheet with the video's `youtu.be` link. Nothing was sent.
- Limit: the link is not cleaned; YouTube's own link carries a `si=` identifier. **Tools → Share → Copy clean link**
  gives one without it.
'''),
        ("  phones connected — debug tools read the Pixel 9a, daily-app tools asked for a choice and then read the Pixel 10, and\n  debug tools refused while the Pixel 10 was selected.\n",
         "  phones connected — debug tools read the Pixel 9a, daily-app tools asked for a choice and then read the Pixel 10, and\n  debug tools refused while the Pixel 10 was selected. Fix commit `846227f`.\n"),
    ]),
])
