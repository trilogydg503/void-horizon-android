"""Horizon Shield 0.7.1: Ghostery adblocker 2.20.3, uBlock filters at uAssets 00e7663ed6f1, and BUG-115's
separate-network cancel for page-opened windows."""
from patch_support import apply

OLD = '''  "version": "0.7.0",'''
NEW = '''  "version": "0.7.1",'''

apply([
    ("app/src/main/assets/shield/manifest.json", [(OLD, NEW)]),
    ("app/src/debug/assets/shield/manifest.json", [(OLD, NEW)]),
])
