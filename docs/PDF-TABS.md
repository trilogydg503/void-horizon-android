# PDF in a tab — Slice 11

Owner decision, 2026-10-31: **open PDFs in the tab**, using GeckoView's bundled
viewer and an explicit Download action. No separate viewer dependency, cloud
conversion service, WebView, account, permission or self-initiated endpoint.

## Behavior and boundaries

- An inline `application/pdf` response uses the PDF.js already packaged in
  GeckoView 159. The original HTTP(S) address stays visible. The normal engine
  navigation, authentication, transport and private-session policies still apply.
- The native viewer supplies scrolling, zoom and its Download control. A download
  goes through the browser's existing confirmation, downloads list and optional
  **Ask where to save each file** flow. Viewing alone does not save a public file.
  Explicit `Content-Disposition: attachment` responses keep the existing download
  confirmation. The supported `browser.download.open_pdf_attachments_inline=false`
  preference avoids GeckoView 159's scheme-less attachment-conversion navigation
  (BUG-097). No broad empty/unknown-scheme exception is added to navigation policy.
- Normal tabs use existing History/session restore. Private PDFs use the native
  private session; no private tab/history entry is saved by the app. Saving a copy
  is a deliberate download with the existing private-download warning/behavior.
- Native `GeckoSession.isPdfJs()` recognizes the viewer. A filename, URL suffix,
  page title or page message cannot turn on trusted PDF UI. Recognition is bounded
  to four event-driven checks per document and protected by navigation/session
  identity and generation checks. There is no persistent polling or page bridge.
- The strip identifies the PDF viewer instead of waiting indefinitely for an
  ordinary HTML page binding (BUG-095). It states that document contents are not
  inspected. Horizon Shield still decides network requests it receives; PDF text,
  embedded content and the privileged viewer are not ordinary cosmetic-filtered
  HTML. Ordinary per-page controls stay unavailable when no HTML binding exists.

This uses the existing engine's PDF implementation and sandbox. It does not add
PDF editing, signing, forms support, printing web pages to PDF, a local-file
picker, or a claim that every PDF is supported. Only the attachment-handling
preference changes; transport policy and URL validation remain unchanged. New engine
security releases also update this bundled viewer.

## Capability evidence and implementation

The `geckoview-arm64-v8a:159.0.20261022150525` AAR pinned for Slice 11 contains the viewer,
worker, sandbox and `PdfJs`/`PdfStreamConverter` modules. Its Java API exposes
`GeckoSession.isPdfJs()` and `SessionPdfFileSaver.save()`; compilation uses this
pinned artifact rather than assuming the newer central documentation is identical.
Mozilla's [GeckoView preferences at Firefox 159](https://github.com/mozilla-firefox/firefox/blob/FIREFOX_159_0_RELEASE/mobile/android/app/geckoview-prefs.js)
also describe inline PDF handling. Source/API availability alone is not a phone PASS.

| Part | Source |
| --- | --- |
| Native recognition lifecycle | `browser/PdfDocumentState.kt`, `BrowserTab.kt` |
| Truthful status/notice | `ui/BrowserScreen.kt`, `ui/PdfDocumentNotice.kt`, string resources |
| Native Download response handling | existing `BrowserTab.Content.onExternalResponse`, `DownloadController` |
| Inert PDF and loopback routes | `tools/fixtures/data/native-viewer.pdf`, `pdf_fixtures.py` |
| Phone scenarios | `PdfViewerTest`, `PdfActionsTest` |
| Server evidence | `tools/fixtures/verify_pdf_viewer.py` |

The two-page fixture has only standard text, colored rendering controls and a
fixture link; `pdfinfo` reports no JavaScript. Both pages were rendered with Poppler
and inspected. `make_pdf_fixture.py` uses host-only ReportLab (4.4.9 in the bundled
runtime); it is not an application dependency. The PDF is committed, so regeneration
is not required to build or run the browser.

## Verification

- Initial native capability probe: first immediate `isPdfJs()` check was too early.
  With a bounded readiness wait, **1/1 device PASS** (`codex-slice11-probe-ready`):
  native viewer identity plus painted PDF marker, no download offer, original URL.
  Local screenshot shows both fixture pages and the native Download control.
- JVM: navigation/replacement invalidates stale answers; false results cannot
  invent a PDF; repeated title events have a fixed query budget.
- Host: missing/duplicate/failed PDF fetches, blocked arrivals, unknown scenarios
  and missing playback ticks are rejected by the PDF audit.
- Focused PDF actions: **6/6 device PASS**, plus strict server audit PASS
  (`codex-slice11-attachment-policy`): byte-identical native Download, private Cancel,
  Find/Back, attachment confirmation, Shield request prevention and continuing media
  ticks. Protected profile unchanged.
- Local lint/JVM/debug build PASS (143 JVM tests); host 184/184, Shield 17 + 91,
  merged-release input audit PASS. All 25 engine prefs verified against Firefox 159.
  Intermediate failed runs remain separate and are not accepted as verification.
- Final **device PASS (agent-observed)** at `df7a8de`: `logs/codex-slice11-full`,
  **251/251 tests, 29/29 server audits**, separate restart **1/1 + audit PASS**.
  No failures/errors/skips. The PDF audit proves one arrival per viewed document,
  no extra fetch when saving, no blocked-PDF arrival and continuing playback ticks.
  Four protected profile files unchanged; project fixture mappings removed.
  BUG-094/095/097 Verified/Closed; personal release 0.1.6 unchanged.
- Pending owner checks: real PDFs, pinch zoom/text selection, TalkBack, encrypted/
  malformed/large documents and sensory media continuity. No signed release or R8
  runtime claim is made by this debug slice.

Run a focused batch using the profile-preserving runner:

```powershell
python tools\release\run_phone_suite.py --output logs\phone-pdf-new --class-name com.voidhorizon.browser.PdfActionsTest
python tools\fixtures\verify_pdf_viewer.py --since-file logs\phone-pdf-new\start.txt --focused-actions
```

The full runner requires the PDF audit along with the existing audits and keeps
restart evidence separate. Fixtures use only its existing project-owned loopback
ports; only the runner's own mappings/processes are removed.
