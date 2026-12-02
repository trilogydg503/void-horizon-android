"""YouTube Layer 1 after the uAssets refresh to 00e7663ed6f1 (owner: "yes, do the refresh", 2026-12-01).

The four uBO YouTube rules the cases name are unchanged; uAssets moved them, so the recorded source lines
follow (checked by exact text in tools/shield/lists/ubo):
  ||m.youtube.com/*/ad.js$script                filters-2021.txt 2242 -> 2234
  googlevideo videoplayback expire $method rule quick-fixes.txt  106  -> 108  (GAP-SH-1)
  json-prune-fetch-response /player rule        quick-fixes.txt   59  -> 61
  json-prune-xhr-response /player rule          quick-fixes.txt   67  -> 69"""
from patch_support import apply

apply([
    ("tools/shield/youtube-cases.json", [
        ('''"origin": "filters-2021.txt:2242"''', '''"origin": "filters-2021.txt:2234"'''),
        ('''"origin": "quick-fixes.txt:106"''', '''"origin": "quick-fixes.txt:108"'''),
        ('''"origin": "quick-fixes.txt:59"''', '''"origin": "quick-fixes.txt:61"'''),
        ('''"origin": "quick-fixes.txt:67"''', '''"origin": "quick-fixes.txt:69"'''),
    ]),
])
