# Address-bar suggestions and Bing search (desktop-parity Slice 5)

Owner decisions 2026-10-30: local suggestions are **on by default**; **Bing** is added as a
search choice next to DuckDuckGo (still the default) and Disabled.

## What you see

While you edit the address bar in a normal tab, up to five rows appear under it. Each row
shows the page title (when known) and the address; ★ marks a bookmark. A tap opens that
address in the current tab, exactly like typing it and pressing Go. Pressing Go yourself
still opens or searches what you typed: a suggestion is never taken unless you tap it.

- **Bookmarks first** (HTTPS before HTTP, then the shorter address), then **history**, newest
  first, from the last **90 days** of normal-tab history.
- **Site first** (desktop rule): until you type past the host, history offers site roots
  only, so `you` offers `youtube.com` even if you only visited a video there. Once you type
  a `/` and more, full addresses match.
- **Addresses only.** Titles are shown but never matched, so a page cannot win a row by
  choosing a title. The host part matches without case; the rest of the address exactly.
- A row for the address you already typed is not shown. Text with spaces (a search) gets
  no rows. Long addresses wrap to two lines.

## Privacy rules

- Matching happens on the phone, on the bookmark and history lists already in memory. No
  network request, prefetch or preconnect is made while typing. The audit below checks this
  at the server.
- **Never in private tabs**, not even from normal history.
- Removing a history entry or clearing history removes its suggestions at once (the rows are
  computed from the live lists).
- **Search options → Suggest from bookmarks and history** turns rows off; the choice is
  saved locally with the search engine.
- `.onion`/`.i2p`, addresses with credentials and non-web schemes never become rows.
- Bing receives your search text only when Bing is chosen and you press Go
  (`https://www.bing.com/search?q=…`). Its result page is filtered by Horizon Shield like any
  other page. Nothing contacts Bing otherwise.

## Implementation

| Part | File |
| --- | --- |
| Pure rules (desktop `completeBookmark` + `History.complete`, as a list) | `browser/AddressSuggestions.kt` |
| Rows under the address bar | `ui/AddressSuggestionRows.kt`, shown from `BrowserScreen` `Toolbar` |
| Setting (`localSuggestions`, default true) and Bing | `browser/SearchSettings.kt`, `browser/SearchProvider.kt`, `ui/SearchOptions.kt` |
| Patches | `tools/patches/slice5-address-suggestions.py`, `slice5-phone-suite-audit.py` |

The desktop shows one inline completion. On Android the same ranking is shown as rows
instead: rewriting the text field while the keyboard is composing is fragile with Gboard,
and a row shows the full address before anything opens.

## Verification

```powershell
.\gradlew.bat lintDebug testDebugUnitTest assembleDebug
python -m unittest discover -s tools\release -p "test_*.py"
python tools\release\run_phone_suite.py --output logs\phone-NEW --class-name com.voidhorizon.browser.AddressSuggestionPhoneTest
python tools\fixtures\verify_address_suggestions.py --since-file logs\phone-NEW\start.txt
```

- `AddressSuggestionsTest` (JVM, 12): site first, bookmark/history order and dedupe, HTTPS
  preference, 90-day window, five rows, host case, scheme alone, exact/unsafe input, titles
  never matched and cleaned, `.onion`/credentials skipped, ports, Bing URL encoding.
- `AddressSuggestionPhoneTest` (phone, 2): rows from history, site first, nothing loads
  while typing, a tap loads the page; no rows in a private tab, with the switch off, or for
  a removed history entry; the switch and Bing choice are saved. The owner's search
  settings are put back afterwards.
- `verify_address_suggestions.py` (in full runs): each seeded page arrives the expected
  number of times as a document, and none of the typed-only markers (`sg-typed`,
  `sg-private`, `sg-off`, `sg-seed2x`) ever reaches the server.

Pixel 9a / Android 17, 2026-10-30, implementation `5b7467f`: focused 2/2 + audit 8/8 PASS;
full suite 203/203 with 22/22 audits, restart 1/1, owner profile unchanged. Typing with Gboard
on real sites, TalkBack and a real Bing search are owner checks. Details: HANDOFF §4.
