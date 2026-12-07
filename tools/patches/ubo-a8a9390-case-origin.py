"""YouTube Layer 1: uAssets a8a93908669f moved `||m.youtube.com/*/ad.js$script` from filters-2021.txt:2234 to
:2166 (rule unchanged; ubo-youtube-subset.txt shows the new origin). The case names its origin line."""
from patch_support import apply

apply([
    ("tools/shield/youtube-cases.json", [
        ('''"origin": "filters-2021.txt:2234", "rule": "||m.youtube.com/*/ad.js$script"''',
         '''"origin": "filters-2021.txt:2166", "rule": "||m.youtube.com/*/ad.js$script"'''),
    ]),
])
