"""BUG-113 follow-up: recipes with EasyList switched off carry only uBlock filters' pop-up rules (about 100),
so the release audit's minimum was wrong for them. Every recipe must still have pop-up rules."""
from patch_support import apply

apply([
    ("tools/release/audit_release.py", [
        ('''        require(b"/popup-ad/" not in popup_bytes and popup.get("rules", 0) > 1000, "Pop-up rules missing or fixture rule leaked")''',
         '''        # EasyList alone brings ~2,750 pop-up rules; uBlock filters (always on) ~100.
        require(b"/popup-ad/" not in popup_bytes and popup.get("rules", 0) > 50, "Pop-up rules missing or fixture rule leaked")'''),
    ]),
])
