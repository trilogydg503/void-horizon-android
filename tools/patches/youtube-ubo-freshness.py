"""YouTube Y3: npm test also runs the pure checks of tools/shield/ubo-freshness.mjs."""
from patch_support import apply

apply([
    ("tools/shield/package.json", [
        ("list-selection.test.mjs youtube-ads.test.mjs\"",
         "list-selection.test.mjs youtube-ads.test.mjs ubo-freshness.test.mjs\""),
    ]),
])
