"""BUG-123 documentation: a page's own Share button opens Android's share sheet."""
from patch_support import apply

apply([
    ("docs/PAGE-PROMPTS.md", [
        ('''| HTTP sign-in (Basic/Digest) | **Sign in to `host`**, username and password | Cancel |
''', '''| HTTP sign-in (Basic/Digest) | **Sign in to `host`**, username and password | Cancel |
| share (`navigator.share`, for example YouTube's **Share**) | Android's share sheet, straight away (BUG-123) | Nothing is shared |
'''),
        ('''- Private tabs get the same dialogs; nothing about them is saved.
''', '''- **Sharing from a page:** only after a tap on the page (Gecko enforces this), and only plain text: the page's
  text and link, never files. The link is handed over as the page gave it. Links with credentials, non-web
  schemes and `.onion`/`.i2p` are refused with a short message. If you leave the tab before the page asks, the
  request is dropped after 5 seconds, so no share sheet pops up later. The page is told that its request was
  handed over, never which app you chose or whether you cancelled.
- Private tabs get the same dialogs; nothing about them is saved.
'''),
        ("photos/files), popup-blocker prompts, Web Share (`navigator.share`, Slice 3), saved\nlogins",
         "photos/files), popup-blocker prompts, sharing files from a page, saved\nlogins"),
    ]),
    ("docs/PAGE-SHARING.md", [
        ("# Page sharing — Slice 3 of 12\n", '''# Page sharing — Slice 3 of 12

Two ways to share: **Tools → Share** below, and a page's own Share button such as YouTube's (BUG-123), which opens
Android's share sheet directly with the text and link the page supplies. Rules for the second are in
[PAGE-PROMPTS.md](PAGE-PROMPTS.md); its links are not cleaned (YouTube adds a `si=` identifier). Use **Tools → Share →
Copy clean link** for a link without it.
'''),
    ]),
    ("README.md", [
        ('''- **Everyday browsing:** tabs, bookmarks, history, session restore, find in page, downloads, a PDF viewer, printing
  selected text, dark and light themes.
''', '''- **Everyday browsing:** tabs, bookmarks, history, session restore, find in page, downloads, a PDF viewer, sharing
  pages and videos, printing selected text, dark and light themes.
'''),
        ('''## Current state — browser and release preflight
''', '''## Current state — browser and release preflight

**2026-12-25 Share buttons on pages work (BUG-123, debug app only so far):** tapping **Share** on YouTube, or on any page
that uses the browser's share function, now opens Android's share sheet with that page's link. Before, nothing
happened. Not in daily 0.1.19. Details: [`docs/PAGE-PROMPTS.md`](docs/PAGE-PROMPTS.md).

**2026-12-25 several phones at once (BUG-122, tools only):** the device tools pick their phone by model, so both phones
can stay plugged in. Debug and canary tools only use the test phone. See [Build, test, install](#build-test-install).
'''),
    ]),
])
