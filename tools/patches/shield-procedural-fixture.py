"""Debug-only fixture rule for procedural cosmetic hiding on the phone (desktop BUG-143 parity):
`127.0.0.1##.vh-card:has-text(Sponsored)` for tools/fixtures/site_scriptlet_fixtures.py /procedural.html.
Release engines never contain fixture rules (tools/release/audit_release.py)."""
from patch_support import apply

apply([
    ("tools/shield/lists/debug-fixture-test.txt", [
        ('''127.0.0.1##+js(set, vhSiteScriptlet, true)
''', '''127.0.0.1##+js(set, vhSiteScriptlet, true)
127.0.0.1##.vh-card:has-text(Sponsored)
'''),
    ]),
])
