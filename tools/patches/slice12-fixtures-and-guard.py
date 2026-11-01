"""Integrate page-display fixtures and recoverable owner preference isolation."""
from patch_support import apply

apply([
    ("app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt", [
        ('        OwnerDownloadSettingGuard.snapshot()\n', '        OwnerDownloadSettingGuard.snapshot()\n        OwnerPageDisplayGuard.snapshot()\n'),
        ('        OwnerDownloadSettingGuard.restore()\n', '        OwnerDownloadSettingGuard.restore()\n        OwnerPageDisplayGuard.restore()\n'),
    ]),
    ("tools/fixtures/shield_fixture_server.py", [
        ('        from pdf_fixtures import response as pdf_response\n',
         '        from page_display_fixtures import response as display_response\n'
         '        display = display_response(p)\n'
         '        if display is not None:\n            return self.send(*display)\n\n'
         '        from pdf_fixtures import response as pdf_response\n'),
    ]),
])
