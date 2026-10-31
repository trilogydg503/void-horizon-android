# Long-press menu for links and images (desktop-parity Slice 2)

## Before this slice

Checked on the phone first (Pixel 9a / Android 17, debug build of `9a350d0`, GeckoView 159):

- **Text selection already worked.** GeckoView installs its own selection toolbar when a
  session is shown. It offers **Copy**, **Select all**, Android's text actions (for example
  *Ask Gemini*) and an overflow menu. In fields it also offers Cut and Paste. A page that reads
  the clipboard (`navigator.clipboard.readText()`) gets a **Paste** chip and waits for your tap.
  None of that changes here.
- **A long-press on a link or image did nothing.** The page received its `contextmenu` event,
  but the app set no `ContentDelegate.onContextMenu`, so no menu appeared and nothing could be
  opened in a new tab or copied.

**Private tabs (owner decision 2026-10-29):** the selection toolbar shows no other apps' text
actions there (`ACTION_PROCESS_TEXT`, such as *Ask Gemini*). Copy, Cut, Paste and Select all
stay. Normal tabs keep them. Tested by
`PageContextMenuTest#privateTabsOfferNoAndroidTextActionsAndNormalTabsKeepThem`. Private tabs
block screenshots, so seeing the toolbar itself is an owner check.

## What the menu offers

| Long-press on | Normal tab | Private tab |
| --- | --- | --- |
| web link (`http`/`https`) | Open in new tab · Open in private tab · Copy link · Copy link text | Open in new private tab · Copy link · Copy link text |
| image (`http`/`https`) | Open image in new tab · Download image · Copy image · Copy image address | Open image in new private tab · Download image · Copy image · Copy image address |
| image inside a link | both sets | both sets (private only) |
| `mailto:` / `tel:` link | Copy email address / Copy phone number | the same |
| `.onion` / `.i2p` link | Copy link, plus the separate-network message; never opened | the same |
| `javascript:`, `data:`, `blob:`, `file:`, `about:`, `intent:` … | no menu | no menu |
| a page that cancels `contextmenu` | no menu (GeckoView does not ask the app) | the same |

**Copy link text** appears only when the link has visible text. **Cancel**, Back or a tap
outside closes the menu. Switching tabs, navigating, a crash or closing the tab also closes it.

## Rules

- **The app names the target.** The heading is the link's `host[:port]`, or *Email address*,
  *Phone number* or *Image*, from the app's own parse. Credentials in a link
  (`http://bank.example@evil.example/`) never appear in the heading, and are dropped from the
  address that opens. The full address (up to 500 characters) and the link text (up to 300)
  are shown as bounded plain text. Controls, bidi overrides and zero-width characters are
  removed. Addresses over 8 KiB are neither opened nor copied.
- **Opening goes through the address rules.** Only `http`/`https` links that the address bar
  itself would open can be opened (`LinkMenu.from` → `AddressInput.resolve`).
- **A new tab loads only when you select it.** It is added right after the current tab, and
  the current tab stays selected. A notice says *Opened in a new tab. It loads when you switch
  to it.*, with **Switch**, and goes away by itself after 8 s. Until you switch, the new tab
  sends nothing, plays nothing and adds nothing to History, the same as a restored tab. It
  sends no Referer. Back from its first page closes it and returns to the page it came from.
- **Private stays private.** A private tab's menu opens only private tabs. *Open in private
  tab* from a normal tab uses the private session, so the normal tab's cookies are not sent.
- **Copying happens only on your tap** and puts plain text on the Android clipboard. In a
  private tab the menu says the clipboard is shared with other apps, and the copy is marked
  sensitive (Android 13+), so the system's clipboard preview hides it. Android 13+ confirms a
  copy itself; older versions show a short *Copied*.
- **Audio is King.** The menu and a background open never pause the page's media. A
  background tab cannot start playback, because it doesn't load until selected.
- At the 32-tab limit an open shows *No more tabs can be opened* and nothing is added.

## Not included

- ~~**Download image** and **Copy image**~~: delivered in Slice 10a, through a fetch that
  Horizon Shield decides first. See [`IMAGE-ACTIONS.md`](IMAGE-ACTIONS.md).
- **Share link** (Slice 3).
- Video and audio elements get no menu of their own unless they are inside a link.

## Verification

Fixture: `python tools\fixtures\context_server.py` on port **8724**, with origins
`localhost:8724` and `127.0.0.1:8724`; map it with `adb reverse tcp:8724 tcp:8724`. Pages
report what they observed in their title and to `logs/fixtures/context.jsonl`, together with
`Sec-Fetch-Dest` and whether a Referer and the fixture cookie arrived.

```powershell
Get-Date -Format o | Set-Content -Encoding utf8 "logs\context-start.txt"
.\gradlew.bat :app:connectedDebugAndroidTest "-Pandroid.injected.androidTest.leaveApksInstalledAfterRun=true" "-Pandroid.testInstrumentationRunnerArguments.class=com.voidhorizon.browser.PageContextMenuTest"
python tools\fixtures\verify_link_menu.py --since-file logs\context-start.txt
```

Long-presses are real touches. The copy tests save the phone's clipboard first and put it back
afterwards. `tools\release\run_phone_suite.py` starts the fixture, maps 8724 and runs the audit
in full runs.

Results and dates: HANDOFF §4.
