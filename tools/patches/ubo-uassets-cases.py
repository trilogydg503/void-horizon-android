"""Layer 1 cases follow the uAssets refresh (uAssets 54f9fa9ce2a5, 2026-10-31).

The uBO case rules are unchanged except one: uAssets now limits the desktop
json-prune-fetch-response rule to `/\\/player(\\?|$)/` instead of `/player?`. Every uBO case's
upstream `file:line` moved. The committed subset is 49 rules (51 YouTube rules minus the two
`replace=` rules that need HTML filtering).
"""
from patch_support import apply

CASES = "tools/shield/youtube-cases.json"
FRESH_TEST = "tools/shield/ubo-freshness.test.mjs"

ORIGINS = [
    ('"origin": "filters-2021.txt:1819"', '"origin": "filters-2021.txt:2242"'),
    ('"origin": "quick-fixes.txt:95"', '"origin": "quick-fixes.txt:106"'),
    ('"origin": "filters.txt:45"', '"origin": "filters.txt:35"'),
    ('"origin": "filters.txt:46"', '"origin": "filters.txt:36"'),
    ('"origin": "filters.txt:47"', '"origin": "filters.txt:37"'),
    ('"origin": "filters.txt:50"', '"origin": "filters.txt:40"'),
    ('"origin": "quick-fixes.txt:18"', '"origin": "quick-fixes.txt:21"'),
    ('"origin": "quick-fixes.txt:57"', '"origin": "quick-fixes.txt:67"'),
]

PRUNE_FETCH = (
    '''"origin": "quick-fixes.txt:51",
      "rule": "www.youtube.com##+js(json-prune-fetch-response, adPlacements%20adSlots%20playerResponse.adPlacements%20playerResponse.adSlots%20%5B%5D.playerResponse.adPlacements%20%5B%5D.playerResponse.adSlots, , propsToMatch, %2Fplayer%3F)" },''',
    '''"origin": "quick-fixes.txt:59",
      "rule": "www.youtube.com##+js(json-prune-fetch-response, adPlacements%20adSlots%20playerResponse.adPlacements%20playerResponse.adSlots%20%5B%5D.playerResponse.adPlacements%20%5B%5D.playerResponse.adSlots, , propsToMatch, %2F%5C%2Fplayer(%5C%3F%7C%24)%2F)" },''',
)

apply([
    (CASES, ORIGINS + [PRUNE_FETCH]),
    (FRESH_TEST, [
        ("  assert.equal(rules.length, 39);\n", "  assert.equal(rules.length, 49);\n"),
    ]),
])
