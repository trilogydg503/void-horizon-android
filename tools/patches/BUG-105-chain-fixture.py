"""Register the hidden next-track regression fixture in debug only."""
from patch_support import apply

apply([
    ("tools/fixtures/shield_fixture_server.py", [(
        '            from youtube_controls_fixtures import response as youtube_controls_response\n',
        '            if p == "/youtube-chain.html":\n'
        '                from youtube_chain_fixtures import response as chain_response\n'
        '                return self.send(*chain_response(run, THIRD))\n'
        '            from youtube_controls_fixtures import response as youtube_controls_response\n',
    )]),
    ("app/src/debug/assets/shield/manifest.json", [(
        '        "*://youtubekids.com/*", "*://*.youtubekids.com/*"\n'
        '      ],\n      "js": ["youtube-background.js"]',
        '        "*://youtubekids.com/*", "*://*.youtubekids.com/*",\n'
        '        "http://localhost/youtube-chain.html*"\n'
        '      ],\n      "js": ["youtube-background.js"]',
    )]),
    ("tools/shield/youtube-media-controls.test.mjs", [(
        '  assert.deepEqual(debug, main);\n',
        '  const background = debug.content_scripts.find((s) => s.js.includes("youtube-background.js"));\n'
        '  assert.equal(background.matches.pop(), "http://localhost/youtube-chain.html*");\n'
        '  assert.deepEqual(debug, main);\n',
    )]),
])
