# Download image and Copy image (desktop-parity Slice 10a)

Long-press a picture on a web page. Next to **Open image in new tab** and **Copy image
address** (Slice 2), the menu now offers:

- **Download image**: an ordinary download. You get the same confirmation (name, size, site,
  app-file warning) and the same Download folder and Downloads list as any other file. Nothing
  is saved until you tap Download.
- **Copy image**: puts the picture itself on the Android clipboard, so you can paste it into
  another app. PNG, JPEG, GIF and WebP pictures up to 10 MB can be copied. Larger pictures and
  other types (for example SVG) show a message and can still be downloaded.

Both appear in normal and private tabs.

## Why the picture is fetched again

GeckoView has no "save this image" call, and the page's copy of the picture is not available
to the app. So the app fetches the picture once more, through Gecko's own network stack
(`GeckoWebExecutor`). That fetch belongs to no tab, so **Horizon Shield decides it first**:

1. The app sends Shield a `CHECK` for the address, naming the tab's page (Shield's tab id and
   document generation). If the page changed in the meantime, nothing is fetched.
2. Shield (`tools/shield/src/fetch-check.js`) applies exactly what the page's own image request
   would get. That means the private-tab HTTPS rules, the site's **Off for this site** choice
   (never in private tabs), and then the active filter lists (Balanced or Strict) with the page
   as the source. A `$redirect` substitute counts as blocked. With no rules loaded, nothing is
   fetched.
3. Only then does the app fetch. Redirects are not followed automatically. Each hop is checked
   by Shield again, up to 5 redirects.

## Privacy rules (owner decisions 2026-10-31)

- **No cookies and no Referer.** The fetch is anonymous. Gecko could not apply the tab's
  per-site cookie isolation to a fetch outside the page, and a third-party image host could
  otherwise see its cookies. A picture that needs you to be signed in fails with a message
  saying so ("Images are fetched without your cookies or sign-in").
- **No downgrade to plain HTTP.** HTTPS always. Plain HTTP is used only for this device
  (`localhost`) or when the page itself is plain HTTP on the same host, which means you
  already accepted an HTTP exception for that site.
- **Private tabs** use Gecko's private storage for the fetch (no disk cache). A private
  download behaves like any private download (BUG-047 rules). A private **Copy image** is
  marked sensitive (Android 13+ hides it in the clipboard preview). The menu says that the
  clipboard is shared with other apps. The copied file is **deleted when the last private tab
  closes**, so pasting it after that fails. It never survives the app process.
- **Copying shares only that one picture.** It is stored in the app cache
  (`cache/copied-images/`) under a new random name, and is offered through a non-exported
  `FileProvider` (`<applicationId>.images`). Android grants the app that pastes it read access
  to that one address only. A new copy replaces the previous one, so an old clipboard entry
  never shows a newer picture.
- **One fetch at a time** (45 s overall limit). The menu, the fetch and the clipboard never
  touch the page or its media.

## Messages

Getting the image… · Horizon Shield blocks this image, so it was not fetched · Horizon Shield
could not check this image · The page changed. Long-press the image again · This image can only
be fetched over a secure (HTTPS) connection · The site did not send the image (HTTP n) · Could
not get the image · Only PNG, JPEG, GIF and WebP images can be copied · This image is larger
than 10 MB · Another image is still being fetched · Answer the download that is waiting first.
Android 13+ confirms a copy itself; older versions show *Image copied.*

## Not included

- The request inspector (Slice 8) lists page requests only. An app image fetch is not listed.
- Video and audio elements still get no menu of their own.
- **Ask where to save each file** is planned as Slice 10b (optional, off by default).

## Code

- Shield: `tools/shield/src/fetch-check.js` and `CHECK` / `CHECK_RESULT` in `background.js`.
  Tests: `tools/shield/fetch-check.test.mjs`, run against the shipped release and debug engines.
- App: `shield/FetchCheck.kt` (closed vocabulary; only the asked address or its HTTPS upgrade
  is accepted), `ShieldController.check`, `download/ImageRules.kt` (schemes, redirects,
  first-byte sniffing, bounded read), `download/ImageFetch.kt`, `download/CopiedImages.kt`,
  `res/xml/copied_images.xml`, the manifest `<provider>`, and menu entries in `LinkMenu` /
  `LinkMenuDialog`.
- Patches: `tools/patches/slice10a-image-check-shield.py`, `slice10a-image-actions-app.py`,
  `slice10a-image-fixtures.py`, `slice10a-image-audit-runner.py`.
- JVM: `ImageRulesTest`, `FetchCheckTest`, `LinkMenuTest`. Host: `test_image_actions_audit.py`.

## Verification

Fixture: `tools/fixtures/context_server.py` (port 8724, origins `localhost:8724` and
`127.0.0.1:8724`) with the `/pic/…` targets and `/beacon.js`, which the debug engine blocks as a
third-party image (EasyPrivacy). The server log records, for each arrival, whether the fixture
cookie and a Referer came with it.

```powershell
python tools\release\run_phone_suite.py --output logs\<new-folder> --class-name com.voidhorizon.browser.ImageActionsTest
python tools\fixtures\verify_image_actions.py --since-file logs\<new-folder>\start.txt
```

`ImageActionsTest` covers the following:

- a real long-press Download image, saved with the picture's own bytes;
- a real long-press Copy image, read back through the content URI, after which a second copy
  makes the first unreadable;
- a private Copy image that is marked sensitive and gone after the last private tab closes;
- direct cases: blocked, redirect to a blocked image, a followed redirect, a redirect loop,
  HTTP 401, SVG, oversized, plain-HTTP refusal, an extensionless JPEG named `photo.jpg`, one
  offer at a time, and one fetch at a time.

The audit checks that every app fetch arrived once with no cookie or Referer, while the page's
own load of the same picture did carry the cookie. It also checks that blocked targets never
arrived, the loop stopped after 5 redirects, and the refused fetches were never requested.
The full phone run includes this as its 26th audit (`image_actions`).

Results and dates: HANDOFF §4.
