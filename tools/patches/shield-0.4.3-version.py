"""Horizon Shield 0.4.3: the debug manifest's content-script match changed (port removed).

ensureBuiltIn with an unchanged version may keep the manifest Gecko already parsed
for the installed add-on, so phones holding 0.4.2 would keep the broken match.
Release and debug manifests must stay identical apart from the fixture match
(youtube-media-controls.test.mjs), so both get the new version.
"""
from patch_support import apply

apply([
    (path, [('  "version": "0.4.2",\n', '  "version": "0.4.3",\n')])
    for path in ("app/src/main/assets/shield/manifest.json", "app/src/debug/assets/shield/manifest.json")
])
