# Request inspector (Slice 8)

Shield panel → **Open request inspector** shows Horizon Shield's decision for each request the
current tab makes while the inspector is open. It answers "what did Shield do on this page?"
without logs, adb or a desktop tool.

## Behaviour

- **Opt-in and per tab.** Shield reports nothing until the inspector is opened, and then only
  for that one tab. Closing it, switching tabs, closing the tab or a Shield disconnect ends the
  inspection and clears the list.
- **Opening never reloads.** The list starts empty. **Reload page** reloads the tab so a page
  load can be seen from the start; the fixture audit proves opening alone sends no request.
- **Pause / Resume.** While paused nothing is recorded; Shield keeps protecting the tab exactly
  as before. **Clear** empties the list and keeps the pause state.
- **Bounded.** Newest first, at most 200 rows. Older rows are discarded and counted
  ("Older, discarded: N").
- **Private tabs** work the same way. The list exists only in memory and is cleared when the
  private tab closes.
- Each row: local time (HH:mm:ss), the decision, request type, first-/third-party, and the
  redacted target.

| Decision | Meaning |
| --- | --- |
| Blocked | Shield cancelled the request; it never left the phone. |
| Replaced with a neutral stand-in | Shield redirected it to a bundled neutral resource. |
| Allowed | Shield let it through. **Not** proof the server answered or the page used it. |
| Not filtered: Shield is off for this site | The tab's site has **Off for this site**. |
| Private tab: upgraded to HTTPS / insecure request blocked | Private-tab transport policy. |
| Not filtered: Shield rules unavailable | Shield's engine failed; navigation stays gated. |

## Redaction

The background script reduces every address before it leaves `inspector.js`:

- `scheme://registrable-domain` (for example `https://example.com`). No subdomain, user,
  password, port, path, query or fragment.
- Generic labels instead of a site: `· IP address`, `· local name` (single-label hosts such as
  `localhost`), `· separate network` (`.onion`, `.i2p`), `· unlisted site`; `data`, `blob`,
  `other scheme`, `unreadable address`.
- Party uses the same site key as Shield's site controls, relative to the tab's page; `party
  unknown` when either side cannot be read.

The app accepts only this closed vocabulary (`InspectorBuffer.parse`); anything else is
dropped, never shown. Nothing is written to disk, logged, sent anywhere or kept after closing.

## Limits

- No rule attribution: rows do not say which list or filter matched.
- Cosmetic hiding and scriptlets are not requests and are not listed.
- Requests Gecko does not tie to a tab (tab ID −1: service workers, engine self-traffic) are
  not listed.
- Gecko's own protections (tracking protection, HTTPS-only, mixed content, CSP) act separately
  and are not listed; an Allowed request can still be stopped by them.
- Only `webRequest` decisions are shown, so the list reflects what Shield saw, not what the
  page rendered.

## Code

| Part | File |
| --- | --- |
| Redaction, inspection state, event | `tools/shield/src/inspector.js` (bundled into `app/src/main/assets/shield/background.js`) |
| Decision hooks, `INSPECT` command, stop on disconnect/tab close | `tools/shield/src/background.js` (patch `tools/patches/slice8-request-inspector-shield.py`) |
| Validation, cap, state | `app/src/main/java/com/voidhorizon/browser/shield/RequestInspector.kt` |
| Sheet | `app/src/main/java/com/voidhorizon/browser/ui/RequestInspectorSheet.kt` |
| Panel entry, port routing, strings | patch `tools/patches/slice8-request-inspector-app.py` |
| Server audit | `tools/fixtures/verify_request_inspector.py` (phone-suite audit `request_inspector`) |

No network request, dependency, permission or manifest change.

## Verification

The fixture server is the evidence. `cold.html?run=<marker>` loads blocked `/ads/` and
`/track/` resources and allowed `/ok/` script, image, frame, fetch and XHR from a different
site (`127.0.0.1:8712`).

- Phone: `RequestInspectorTest` (2 tests). Opening without reload records no document;
  Reload page records the expected blocked/allowed rows; all targets are redacted; pause,
  clear, resume, close; a load after closing is not recorded; a tab switch ends the inspection;
  a private tab's list is cleared when it closes.
- Server audit, per run marker: exact document count (`insp-cold` 2, `insp-paused` 2,
  `insp-closed` 1, `insp-switch` 1, `insp-private` 2), every `/ok/` resource arrives once per
  document, no `/ads/` or `/track/` request ever arrives, and no other `insp-` run exists.
  `python tools\fixtures\verify_request_inspector.py --since-file <run>\start.txt`
- Shield: `tools/shield/inspector.test.mjs` (redaction, single-tab state, closed vocabulary).
- JVM: `InspectorBufferTest` (cap, discarded count, rejection of unredacted input).
- Host: `python -m unittest tools\release\test_request_inspector_audit.py`.
- Layout: checked in landscape on the Pixel 9a; the sheet is one scrolling list so rows keep
  their room.
- Owner (optional): real sites, and TalkBack reading each row as one item.
