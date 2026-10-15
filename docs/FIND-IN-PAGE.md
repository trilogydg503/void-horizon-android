# Find in page

Phase 3 slice (2026-10-14). **Find** (next to Permissions) opens a bar under the browser
controls. It has a search field, a "3 of 12" count, ↑ previous, ↓ next (or the keyboard's
Search key), **Aa** match case and ✕ close.

- Gecko's own finder (`GeckoSession.getFinder()`, `SessionFinder.find`) searches as you
  type. All matches are highlighted and the current one is selected and scrolled into view.
  The same text again moves to the next/previous match and wraps at the end.
- Matches in frames count too, including cross-origin frames (Gecko 158, device-verified:
  page 5 + same-origin frame 1 + cross-origin frame 1 = 7).
- **Local only.** The query never leaves the phone, is never stored, and is bounded to 256
  characters. Works the same in private tabs.
- **Closes** (and clears the highlights) when the page navigates or reloads, when you switch
  or open tabs, when the tab closes or crashes, and with Back. Back closes the bar before it
  would leave the page. A result that arrives after a newer search, a close or a session
  change is ignored.
- No page reload, no script injection, no Shield interaction; media keeps playing.

Files: `browser/FindInPage.kt` (state, generation guard), `ui/FindBar.kt`, wiring in
`BrowserTab`/`TabManager`/`BrowserScreen`. Fixture: `tools/fixtures/find_fixtures.py`
(`localhost:8711/find.html`, cross-origin frame `127.0.0.1:8712/ok/find-frame.html`).
Test: `FindInPageTest` (counts with frames, wrap, previous, match case, no matches, bounded
query, private tab, Back/reload/tab switch close, late result ignored).
