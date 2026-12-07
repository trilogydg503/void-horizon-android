"""Horizon Shield 0.7.2: uBlock filters refreshed to uAssets a8a93908669f (owner: "let's do the uBlock filter
update next", 2026-12-07). YouTube rules unchanged (49, +0/-0) and the compiled engines byte-identical; the
version bump makes GeckoView reinstall the built-in extension so its provenance (engine-info, YouTube subset
source) matches."""
from patch_support import apply

OLD = '''  "version": "0.7.1",'''
NEW = '''  "version": "0.7.2",'''

apply([
    ("app/src/main/assets/shield/manifest.json", [(OLD, NEW)]),
    ("app/src/debug/assets/shield/manifest.json", [(OLD, NEW)]),
])
