"""BUG-052: Shield 0.5.1, so ensureBuiltIn re-registers the changed private transport guard.

Storage (downloaded lists, settings) survives the version upgrade, as for 0.4.3 -> 0.5.0.
"""
from patch_support import apply

apply([
    ("app/src/main/assets/shield/manifest.json", [('  "version": "0.5.0",\n', '  "version": "0.5.1",\n')]),
    ("app/src/debug/assets/shield/manifest.json", [('  "version": "0.5.0",\n', '  "version": "0.5.1",\n')]),
])
