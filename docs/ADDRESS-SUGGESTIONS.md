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

The desktop shows one inline completion. Slice 5 showed the ranking as rows only, because
rewriting the field while the keyboard composes is fragile with Gboard. Since 2026-11-26 the
address bar also completes inline (below), with the Gboard cases handled and tested.

## Inline completion (owner request 2026-11-26: "match Brave")

Typing `yo` fills in `youtube.com`, with the added part highlighted, as in Brave's address bar.

**Trivial prefixes (BUG-109):** like Brave/Chromium, matching skips a leading `www.` or mobile `m.`
(when the rest is still a domain), so `you` finds `m.youtube.com` in the rows and the completion. The
row shows the real host and Go opens the saved address.

- **Go opens the completion**: exactly the address of the matching bookmark or history entry
  (e.g. `https://www.youtube.com/`), not a search for what you typed.
- **Type over it** to ignore it: a character that matches keeps the completion, any other
  replaces the highlight. **Backspace** removes only the highlight and does not bring it back
  until you type again. Moving the caret keeps the text; Go still opens that address.
- The completion is the **first suggestion row** (same rules: bookmarks first, then 90 days of
  history, site first, addresses only, host without case and the rest exactly). The rows keep
  following what you typed, so the completed page is still listed as a row.
- It completes **only while you type one character at the end**. A paste, a word committed at
  once (swipe), the `.com` key, a deletion or an edit in the middle is taken as it is, as
  Brave/Chrome do for pastes.
- **Gboard:** while composing, Gboard may rewrite its word and leave the old highlighted tail
  after the caret. That stale tail is dropped and the completion recomputed, so the address
  never doubles up.
- **Never in private tabs.** Switch: **Search options → Complete addresses as you type**, on by
  default as in Brave, saved locally (`inlineAutocomplete`), independent of the rows switch.
- Nothing is sent while typing or completing; only Go loads a page (server audit below).

| Part | File |
| --- | --- |
| Pure rules (`completion`, `edit` with the Gboard cases) | `browser/InlineAutocomplete.kt` |
| Field wiring, Go, rows from the typed part | `ui/BrowserScreen.kt` `Toolbar` |
| Setting and switch | `browser/SearchSettings.kt`, `ui/SearchOptions.kt` |
| Patches | `tools/patches/inline-autocomplete.py`, `inline-autocomplete-phone-audit.py` |

- `InlineAutocompleteTest` (JVM, 12): forms with and without `www.`/scheme, path exactness,
  bookmarks first, nothing for searches/exact/scheme-only/old/`.onion`, typing over the whole
  selected address, keep/drop on the next character, Backspace, paste and middle edits, both
  Gboard composing patterns, caret moves, switch off.
- `InlineAutocompletePhoneTest` (phone, 3): keys go through the field's real `InputConnection`.
  Committed characters complete and Go opens the completed page; a Gboard-style composing word
  completes without doubling, Backspace removes the highlight and Go opens the typed address,
  a paste is not completed; the switch (saved) and private tabs never complete, with a
  normal-tab control. The owner's search settings are put back afterwards.
- `verify_inline_autocomplete.py` (in full runs): seeded pages and the two Go loads arrive as
  documents the expected number of times; the typed prefix `ia-s` and the pasted `ia-gb` never
  reach the server.

Real Gboard typing (including swipe and the suggestion strip) and TalkBack reading the
highlighted completion are owner checks.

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
