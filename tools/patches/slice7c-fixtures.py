"""Register list-selection fixture and audits; keep existing Strict audit exact."""
from patch_support import apply
apply([
    ('tools/fixtures/list_update_server.py', [
        ('        if parts.path == "/marker.html":', '''        if parts.path == "/selection.html":
            from list_selection_fixture import page
            return self.reply(200, "text/html; charset=utf-8", page(parts.query))
        if parts.path == "/marker.html":'''),
    ]),
    ('tools/release/run_phone_suite.py', [
        ("'link_menu','page_share','reopen_tabs')", "'link_menu','page_share','reopen_tabs','list_selection')"),
    ]),
    ('tools/fixtures/verify_filter_updates.py', [
        ('strict_scenarios = {"ok-209901010013"}', 'strict_scenarios = {"ok-209901010013", "ok-209901010023"}'),
    ]),
])
