"""BUG-061: landscape fixture moves to 8720; 8719 stays never-listened for refused-connection tests."""
from patch_support import apply

apply([
    ("tools/fixtures/landscape_server.py", [
        ('''"""Loopback-only scroll fixture on 8719; requests stay in ignored local logs."""
''', '''"""Loopback-only scroll fixture on 8720; requests stay in ignored local logs.

BUG-061: 8719 is reserved as never-listened (LoadErrorTest, HistoryTest refused connections).
"""
'''),
        ('''    print("Landscape fixture: loopback port 8719", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8719), Handler).serve_forever()
''', '''    print("Landscape fixture: loopback port 8720", flush=True)
    ThreadingHTTPServer(("127.0.0.1", 8720), Handler).serve_forever()
'''),
    ]),
    ("app/src/androidTest/java/com/voidhorizon/browser/LandscapeLayoutTest.kt", [
        ('''        compose.runOnIdle { tab.submit("http://localhost:8719/landscape.html") }
''', '''        // BUG-061: 8720, not 8719 — LoadErrorTest/HistoryTest need 8719 to refuse connections.
        compose.runOnIdle { tab.submit("http://localhost:8720/landscape.html") }
'''),
    ]),
])
