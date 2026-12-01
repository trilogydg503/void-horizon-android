"""BUG-113 release side: Horizon Shield 0.7.0 (pop-up rules), and the release audit checks every
recipe's pop-up rule file (name, SHA-256, identical to the main asset, no debug fixture rule)."""
from patch_support import apply

DESCRIPTION_OLD = '''  "version": "0.6.0",'''
DESCRIPTION_NEW = '''  "version": "0.7.0",'''

apply([
    ("app/src/main/assets/shield/manifest.json", [(DESCRIPTION_OLD, DESCRIPTION_NEW)]),
    ("app/src/debug/assets/shield/manifest.json", [(DESCRIPTION_OLD, DESCRIPTION_NEW)]),
    ("tools/release/audit_release.py", [
        ('''import hashlib
import json
''', '''import hashlib
import json
import re
'''),
        ('''        require(payload == (ROOT / "app/src/main/assets/shield" / name).read_bytes(), "Recipe release overlay mismatch")''',
         '''        require(payload == (ROOT / "app/src/main/assets/shield" / name).read_bytes(), "Recipe release overlay mismatch")
        # BUG-113: each recipe's pop-up rules, hash-checked, identical to main, no debug fixture rule.
        popup = recipe.get("popup") or {}
        popup_name = popup.get("file", "")
        require(re.fullmatch(r"popup(-[a-z0-9]+)*\\.txt", popup_name) is not None, "Unexpected pop-up rule filename")
        popup_bytes = (shield / popup_name).read_bytes()
        require(hashlib.sha256(popup_bytes).hexdigest() == popup.get("sha256"), "Pop-up rule digest mismatch")
        require(popup_bytes == (ROOT / "app/src/main/assets/shield" / popup_name).read_bytes(), "Pop-up rule overlay mismatch")
        require(b"/popup-ad/" not in popup_bytes and popup.get("rules", 0) > 1000, "Pop-up rules missing or fixture rule leaked")'''),
        ('''    print("PASS merged release assets: 6 recipe hashes/overlays, live list sources, offline notices/prefs, no fixture inputs")''',
         '''    print("PASS merged release assets: 6 recipe hashes/overlays (engines and pop-up rules), live list sources, "
          "offline notices/prefs, no fixture inputs")'''),
    ]),
])
