# Page sharing — Slice 3 of 12

Two ways to share: **Tools → Share** below, and a page's own Share button such as YouTube's (BUG-123), which opens
Android's share sheet directly with the text and link the page supplies. Rules for the second are in
[PAGE-PROMPTS.md](PAGE-PROMPTS.md); its links are not cleaned (YouTube adds a `si=` identifier). Use **Tools → Share →
Copy clean link** for a link without it.

Tools → Share acts on a loaded, committed HTTP(S) page. Blank, dormant, loading,
crashed and error tabs cannot share; credential-bearing and separate-network URLs
are refused. Switching tabs or changing the address closes the panel.

- **Share via Android…** opens the system chooser with text/plain, the original
  address and a sanitized subject. No recipient is selected. Email apps can be
  chosen there. Cancelling the chooser returns to the same document.
- **Copy link** keeps the original parameters.
- **Copy clean link** removes reviewed `utm_*` and click identifiers, plus
  `si`/`pp`/`feature` on real YouTube hosts. Reviewed Amazon product URLs become
  `/dp/<ASIN>`. Unknown query bytes, ordering, duplicate keys and fragments remain
  intact outside Amazon canonicalization. The action is disabled when unchanged.
- **Copy title + link** uses a plain title of at most 200 characters.

Cleaning is local and optional: it can affect signed links and product selections.
It never navigates, reloads, probes the result or changes the current page.
Private tabs disclose that sharing leaves the browser and the clipboard is shared;
copies are marked sensitive on Android 13+. Android's sharesheet may expose its
preview to the OS and chosen app after the explicit Share tap.

No new dependency, backend, permission, endpoint or QR generator. QR remains a
later owner decision. This slice shares pages; long-press link sharing is deferred.

Implementation: `browser/PageShare.kt`, `ui/PageShareButton.kt`, with integration
through `tools/patches/slice3-page-share.py`. Desktop rules were reviewed read-only
in `C:\Void Horizon\src\main\page-share.ts`; Android retains raw query bytes more
conservatively than URLSearchParams serialization.

Verification uses `PageShareTest` (JVM) and `com.voidhorizon.browser.PageShareTest`
(phone). Phone tests use the existing 8724 fixture, preserve the clipboard, exercise
copies/private flags, inspect the chooser payload and open/cancel the actual chooser
while a fixture tone plays. No recipient action or real message is automated.
`verify_page_share.py` checks one document per copy/private/media fixture and
continued playback from the server log; it refuses missing data, reloads and pauses.
It is registered for subsequent full runs. Results are recorded in HANDOFF.
Sharing into an actual destination is owner-only.
