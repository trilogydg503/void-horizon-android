"""YouTube lock-screen skip/seek (owner approved 2026-10-13, option A).

New files (created directly): app/src/main/assets/shield/youtube-media-controls.js,
tools/shield/youtube-media-controls.test.mjs. This registers the script as a
YouTube-only, top-frame, MAIN-world content script, bumps the built-in extension
version so GeckoView reloads its manifest, and adds the test to `npm test`.
"""
from patch_support import apply

apply([
    ("app/src/main/assets/shield/manifest.json", [
        ('  "version": "0.4.1",\n', '  "version": "0.4.2",\n'),
        ('      "js": ["youtube-background.js"],\n'
         '      "run_at": "document_start",\n'
         '      "all_frames": true,\n'
         '      "world": "MAIN"\n'
         '    }\n'
         '  ],\n',
         '      "js": ["youtube-background.js"],\n'
         '      "run_at": "document_start",\n'
         '      "all_frames": true,\n'
         '      "world": "MAIN"\n'
         '    },\n'
         '    {\n'
         '      "matches": [\n'
         '        "*://youtube.com/*", "*://*.youtube.com/*",\n'
         '        "*://youtube-nocookie.com/*", "*://*.youtube-nocookie.com/*",\n'
         '        "*://youtubekids.com/*", "*://*.youtubekids.com/*"\n'
         '      ],\n'
         '      "js": ["youtube-media-controls.js"],\n'
         '      "run_at": "document_start",\n'
         '      "all_frames": false,\n'
         '      "world": "MAIN"\n'
         '    }\n'
         '  ],\n'),
    ]),
    ("tools/shield/package.json", [
        ('"test": "node test.mjs && node --test policy.test.mjs"',
         '"test": "node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs"'),
    ]),
])
