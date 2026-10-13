"""Debug YouTube-controls fixture: drop the port from the content-script match pattern.

Firefox/Gecko match patterns cannot contain a port (MDN "Match patterns", Firefox
bugs 1362809 and 1468162), so `http://localhost:8711/youtube-controls.html*` never
matched and the shipped MAIN-world fallback was never injected into the fixture
page (YouTubeMediaControlsTest: seek actions never appeared, 2026-10-13). A
port-less pattern matches localhost on any port; the path keeps it to the one
fixture page. Debug manifest only; the release registration is unchanged.
"""
from patch_support import apply

OLD = "http://localhost:8711/youtube-controls.html*"
NEW = "http://localhost/youtube-controls.html*"

apply([
    ("app/src/debug/assets/shield/manifest.json", [
        (f'        "{OLD}"\n', f'        "{NEW}"\n'),
    ]),
    ("tools/shield/youtube-media-controls.test.mjs", [
        (f'  assert.equal(testEntry.matches.pop(), "{OLD}");\n',
         "  // Gecko match patterns cannot carry a port: a pattern with one never matches.\n"
         "  for (const m of [...main.content_scripts, ...debug.content_scripts].flatMap((s) => s.matches)) {\n"
         "    assert.doesNotMatch(m, /^[^/]*\\/\\/[^/]*:\\d+\\//, `port in match pattern ${m}`);\n"
         "  }\n"
         f'  assert.equal(testEntry.matches.pop(), "{NEW}");\n'),
    ]),
    ("docs/MEDIA-CONTROLS.md", [
        (f"`{OLD}`. Its video fixture declares only\n",
         f"`{NEW}` (Gecko match patterns cannot hold a port).\nIts video fixture declares only\n"),
    ]),
])
