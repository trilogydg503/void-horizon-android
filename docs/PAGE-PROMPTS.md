# Page dialogs and form pickers (BUG-078, desktop-parity Slice 1)

Before this slice, GeckoView answered every page prompt as **dismissed**, because the app set no
`GeckoSession.PromptDelegate` (GeckoView 159 `PromptController.handleEvent` →
`sendSuccess(null)`). Pages saw `alert()` return at once, `confirm()` → `false`, `prompt()` →
`null`. Selects, date/time/colour fields and file inputs never opened, and HTTP sign-in was refused.

## What works now

| Page asks for | VOID HORIZON shows | Back / outside tap |
| --- | --- | --- |
| `alert()` | Message from the page, **OK** | OK |
| `confirm()` | Message, **Cancel / OK** | Cancel (`false`) |
| `prompt()` | Message, text field (default filled), **Cancel / OK** | Cancel (`null`) |
| `<select>` | Choice list with groups, separators, disabled options | Cancel (unchanged) |
| `<select multiple>` | Checkbox list, **OK** | Cancel |
| date, month, week | Material date picker in the field's min/max range, **Clear / Cancel / OK**; the calendar scrolls when the phone is sideways (BUG-124) | Cancel |
| time | Time picker (follows the phone's 12/24-hour setting), **Clear / Cancel / OK** | Cancel |
| datetime-local | Date picker, **Next**, then time picker | Cancel |
| colour | Palette, the page's suggested colours, `#rrggbb` field | Cancel |
| file upload | Android's system file picker (single or multiple; the page's MIME types) | the page gets `cancel` |
| leave warning (`beforeunload`) | **Leave this page?** **Stay / Leave** | Stay |
| reload of a form result | **Send the form again?** **Cancel / Send again** | Cancel |
| HTTP sign-in (Basic/Digest) | **Sign in to `host`**, username and password | Cancel |
| share (`navigator.share`, for example YouTube's **Share**) | Android's share sheet, straight away (BUG-123) | Nothing is shared |

Values are returned in the exact HTML formats (`2026-10-29`, `2026-10`, `2026-W44`, `09:30`,
`2026-10-29T09:30`, `#12ab34`); `PromptValues` holds these rules with JVM tests.

## Trust and safety rules

- **The app names the site.** Each dialog says `From <host[:port]>`, taken from the tab's
  committed address. Page-supplied titles, the HTTP realm and Gecko's auth message are never
  shown. Page text is plain text, at most 4,000 characters (scrolls). Controls, bidi
  overrides and zero-width characters are removed. A dialog from a cross-origin frame
  names the tab's site.
- **One prompt at a time per tab.** A second prompt while one is open is dismissed, so a
  page cannot stack dialogs.
- **Repeated dialogs can be blocked.** From the second `alert`/`confirm`/`prompt` of a document
  the dialog offers **Don't allow more dialogs from this page**. Further ones are then
  answered as dismissed until a new page starts in that tab.
- **Background tabs never interrupt.** Only the selected tab's prompt is shown. A background
  tab's prompt waits until you select that tab. Nothing switches tabs, steals focus or
  touches media. Android may also hold a background tab's engine process, so its prompt can
  arrive only when the tab returns.
- **Audio is King.** Dialogs never pause playback, including in their own tab (phone test:
  audio advances for the whole time a dialog is open).
- **HTTP sign-in:** the dialog shows only the engine's target host. It warns when the
  connection is not encrypted and when an earlier attempt failed. Proxy requests and
  cross-site embedded resources get no dialog. VOID HORIZON stores no credentials. Gecko's
  in-memory sign-in cache lasts for the app process; private tabs have their own and never
  inherit a normal tab's sign-in.
- **File upload:** the page receives only the files you pick. GeckoView would turn a picked
  document into a storage path this app has no permission to read, so each pick is copied
  into the app's own cache (`cache/vh-upload/`) and the page gets that copy. The copy keeps
  the file's name, sanitized. Copies are removed after the next page in that tab finishes
  loading, when the tab closes (private tabs too) and at the next app start. A pick that
  cannot be read, or would leave the phone with less than 256 MiB free, fails visibly and
  gives the page nothing. Up to 20 files per pick.
- **Sharing from a page:** only after a tap on the page (Gecko enforces this), and only plain text: the page's
  text and link, never files. The link is handed over as the page gave it. Links with credentials, non-web
  schemes and `.onion`/`.i2p` are refused with a short message. If you leave the tab before the page asks, the
  request is dropped after 5 seconds, so no share sheet pops up later. The page is told that its request was
  handed over, never which app you chose or whether you cancelled.
- Private tabs get the same dialogs; nothing about them is saved.

## Not included (GeckoView defaults stay)

Folder upload (the page sees a cancel), `capture` camera shortcuts (the picker still offers
photos/files), popup-blocker prompts, sharing files from a page, saved
logins/cards/addresses, client certificates and WebAuthn/identity prompts. Closing a tab does
not show a leave warning (GeckoView has no permit-unload call for a tab close).

## Verification

Fixture: `python tools\fixtures\prompt_server.py` on port **8723**, with origins
`localhost:8723` and `127.0.0.1:8723`; map it with `adb reverse tcp:8723 tcp:8723`. Pages report
what they observed in their title and to `logs/fixtures/prompts.jsonl`.

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\prompts-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.PagePromptsTest"
python tools\fixtures\verify_page_prompts.py --since-file logs\prompts-start.txt
```

`tools\release\run_phone_suite.py` starts the fixture, maps 8723 and runs the audit in full
runs. The audit checks the server's view. Stay sent no request and Leave one. Cancel on
resend sent no POST. Credentials arrived only after the dialog. The private tab sent no
credentials. Audio advanced while a dialog was open.

The system file picker belongs to another app, so phone tests answer it through a debug-only
seam (`PagePrompts.pickerForTesting`, ignored in release). Picking a real file from the Android
picker is an **owner check**.

Results and dates: see HANDOFF §4 and the BUG-078 entry in `Bug Tracker.md`.
