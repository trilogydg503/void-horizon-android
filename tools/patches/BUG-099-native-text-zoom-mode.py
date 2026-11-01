"""Make the public font-size factor perform text zoom, as the browser control promises."""
from patch_support import apply

apply([("app/src/main/assets/gecko/engine-prefs.json", [
    ('  "prefs": [\n', '''  "prefs": [
    {
      "name": "browser.display.os-zoom-behavior",
      "value": 2,
      "why": "GeckoRuntimeSettings.fontSizeFactor feeds the native TextScaleFactor. Firefox 159 defaults to mode 1 (full-page zoom); mode 2 makes Page text percentages scale text only (BUG-099). No automatic reload or network behavior is added.",
      "defined_in": ["modules/libpref/init/StaticPrefList.yaml"]
    },
'''),
])])
