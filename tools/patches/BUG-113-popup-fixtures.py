"""BUG-113 phone evidence: the fixture server serves tools/fixtures/popup_fixtures.py (with the
query, which the redirect hop needs) and the phone-suite runner adds the verify_popup_rules audit."""
from patch_support import apply

apply([
    ("tools/fixtures/shield_fixture_server.py", [
        ('''        from site_scriptlet_fixtures import response as site_scriptlet_response
        site_scriptlet = site_scriptlet_response(p)
        if site_scriptlet is not None:
            return self.send(*site_scriptlet)
''', '''        from site_scriptlet_fixtures import response as site_scriptlet_response
        site_scriptlet = site_scriptlet_response(p)
        if site_scriptlet is not None:
            return self.send(*site_scriptlet)

        from popup_fixtures import response as popup_response
        popup = popup_response(self.path)
        if popup is not None:
            return self.send(*popup)
'''),
    ]),
    ("tools/release/run_phone_suite.py", [
        (''''pdf_viewer','page_display')''', ''''pdf_viewer','page_display','popup_rules')'''),
    ]),
])
