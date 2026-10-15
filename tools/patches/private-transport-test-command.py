"""Keep the private transport regression in the standard Shield test command."""
from patch_support import apply

apply([("tools/shield/package.json", [
    ('node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs update.test.mjs',
     'node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs update.test.mjs private-transport.test.mjs'),
])])
