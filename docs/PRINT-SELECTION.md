# Print selected text

Owner request 2026-12-05: "Highlighted text, and option to print the text."

## What it does

Long-press text on a page to select (highlight) it; drag the handles to change the selection.
The selection toolbar now reads **Copy · Select all · Print · ⋮** (in a field also Cut and
Paste). **Print** opens Android's own print dialog with the selected text: pick a printer, or
**Save as PDF**, and choose paper size, copies and pages there. Nothing prints until you tap
Print in that dialog; Cancel or Back closes it.

- **Plain text only.** The PDF holds the selected words: black 11 pt text on white, half-inch
  margins (larger if the printer needs it), line breaks kept, page numbers when there is more
  than one page. No page styles, images, links, address or title. Printing a whole page as it
  looks on screen is a separate feature that is not built yet.
- **Long selections** (over 100,000 characters, about 30 A4 pages) print their start and say
  so on the last page: "[Selection shortened: only its first 100,000 characters are printed.]"
- **Private tabs have Print too** (owner decision 2026-12-05: "Yes, make it print in a private
  tab"). They still show no other apps' text actions (owner decision 2026-10-29). The print job
  has the same generic name ("VOID HORIZON selected text"), never the page's title or address.
  Android's print spooler holds the text while the job is open or printing, outside the private
  session; a Save as PDF file is kept where you saved it after the private tabs close.
- **Not offered** for password fields, for an empty caret, or where the page or Gecko does not
  allow Copy.
- **Audio is King:** page audio keeps playing while the print dialog is open and after it
  closes (tested with a playing tone).

## How it works

- `print/PrintSelectionDelegate.kt` extends GeckoView's `BasicSelectionActionDelegate` (the
  toolbar GeckoView shows by itself) and adds one action, right after Select all. The GeckoView
  host in `ui/BrowserScreen.kt` puts it on the session it shows and takes it off again on tab
  switch and release, so no background session keeps a reference to the activity. Other apps'
  text actions and their private-tab rule are unchanged; Print does not depend on that switch.
- Only a tap on the toolbar starts it. The text is the selection GeckoView already gives the
  toolbar; the page is not asked for anything and cannot start printing through this.
- `print/TextPrintAdapter.kt` is a `PrintDocumentAdapter`: it lays the text out with
  `StaticLayout` and writes a PDF with `PdfDocument`, on one worker thread, so a long selection
  never blocks the screen. It writes only the pages the dialog asks for and honours cancel.
- `print/SelectionPrint.kt` holds the rules (where Print goes, when it is offered, text
  clean-up, the length limit, page geometry, pagination) as plain code with unit tests.
- **Network:** the app opens no connection for this. Reaching a network printer is done by
  Android's print service after you choose that printer, as for any app.
- **Nothing stored by the app:** the text lives in memory until the dialog closes. Android's
  print spooler holds the job while it prints; Save as PDF writes where you choose.

## Verification (2026-12-05, Pixel 9a / Android 17 / SDK 37, debug build, GeckoView 161.0.1)

- **automated PASS:** `SelectionPrintTest` 9/9 (JVM): order, when offered, text clean-up,
  the 100,000-character limit without splitting an emoji, page geometry, pagination (also for a
  line taller than a page), requested pages.
- **device PASS** `PrintSelectionTest` 5/5 with real long-presses on
  `tools/fixtures/context_server.py` (port 8724):
  - Print sits right after Select all and opens Android's print dialog. The toolbar closes
    first, and Back cancels the job with nothing printed. The tab stays on its page.
  - Private tab: Copy and Print present, still no other apps' text actions. Print opens the dialog
    there too; Back cancels it, and the private tab stays on its page. This changed with the owner's
    2026-12-05 decision: the first version tested "no Print" there.
  - Password field: no Print.
  - Audio keeps playing behind the dialog and after it closes.
  - The adapter's PDF has the expected A4 page count and size, with text inside the margins and
    none in them. A page subset writes only those pages, cancel writes nothing, and landscape
    lays out again.
- **device PASS (Claude-observed screenshot):** the toolbar on the phone shows
  **Copy · Select all · Print · ⋮**, with Print in the main bar. The dialog opened with the
  phone's saved network printer, which was offline at the time, so it showed no preview. The
  dialog is not captured by the test because it shows the phone's saved printers.
- **Regression (device PASS):** `PageContextMenuTest` 10/10, with its server audit
  `verify_link_menu.py` PASS. That class covers the selection toolbar's private-tab rule and
  audio during the menu. Also `TabsTest` 4/4 and `PrivateTabsTest` 7/7. The protected debug
  profile was unchanged after every run. After the private-tab change: `PrintSelectionTest` 5/5,
  `PageContextMenuTest` 10/10 + audit, `PrivateTabsTest` 7/7. The full suite ran in the release
  gate for daily 0.1.16 (see `docs/PERSONAL-APK.md`).
- **owner-confirmed PASS** (2026-12-05, debug app, before the private-tab change): "Print and save
  to .PDF and reading it works well!"
- **BUG-117 (test tooling):** a job left in Android's spooler from manual use made every test
  fail. The test now ignores jobs it did not create.

Run the phone test:

```powershell
python tools\release\run_phone_suite.py --output logs\print-selection --class-name com.voidhorizon.browser.PrintSelectionTest
```
