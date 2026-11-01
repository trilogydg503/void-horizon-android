"""Respect attachment headers through downloads; strict navigation policy is unchanged."""
from patch_support import apply

apply([
    ("app/src/main/assets/gecko/engine-prefs.json", [
        ('  "prefs": [\n', '''  "prefs": [
    {
      "name": "browser.download.open_pdf_attachments_inline",
      "value": false,
      "why": "PDFs served inline use the bundled viewer; explicit attachment headers use the existing confirmed download flow. GeckoView 159 attachment conversion emits scheme-less navigation requests (BUG-097); do not weaken navigation policy to permit them.",
      "defined_in": ["mobile/android/app/geckoview-prefs.js"]
    },
'''),
    ]),
])
