"""Layer 1 YouTube regression check joins `npm test`; canary output stays out of Git."""
from patch_support import apply
apply([
    ('tools/shield/package.json', [(
        '"test": "node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs update.test.mjs private-transport.test.mjs"',
        '"test": "node test.mjs && node --test policy.test.mjs youtube-media-controls.test.mjs update.test.mjs private-transport.test.mjs youtube-regression.test.mjs"',
    )]),
    ('.gitignore', [(
        '# Device logs, screenshots, heap dumps\nlogs/\n',
        '# Device logs, screenshots, heap dumps\nlogs/\n# YouTube canary results and list cache (tools/canary)\ntest-results/\n',
    )]),
])
