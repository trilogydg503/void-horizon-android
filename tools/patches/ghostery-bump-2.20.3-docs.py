"""Docs for the Ghostery adblocker 2.20.3 bump: the current-version statements only. Dated historical records
(NPM-SOURCE-ACQUISITION.md, RELEASE-PREPARATION.md, older HANDOFF/PERSONAL-APK entries, canary rows) keep the
version they recorded."""
from patch_support import apply

apply([
    ("docs/THIRD-PARTY.md", [
        ('''| `@ghostery/adblocker` | 2.20.1 |''', '''| `@ghostery/adblocker` | 2.20.3 |'''),
        ('''| `@ghostery/adblocker-webextension` | 2.20.1 |''', '''| `@ghostery/adblocker-webextension` | 2.20.3 |'''),
        ('''| `@ghostery/adblocker-webextension-cosmetics` | 2.20.1 |''', '''| `@ghostery/adblocker-webextension-cosmetics` | 2.20.3 |'''),
        ('''| `@ghostery/adblocker-content`, `@ghostery/adblocker-extended-selectors` | 2.20.1 |''',
         '''| `@ghostery/adblocker-content`, `@ghostery/adblocker-extended-selectors` | 2.20.3 |'''),
        ('''(v2.20.1 release commit)''', '''(v2.20.3 release commit)'''),
    ]),
    ("docs/FILTER-ENGINE.md", [
        ('''| Version / last release | 2.20.1 / 2026-10-09 |''', '''| Version / last release | 2.20.3 / 2026-10-28 (in use since 2026-12-01) |'''),
        ('''  at the **v2.20.1 release commit**, the same version as the engine, and, since''',
         '''  at the **v2.20.3 release commit**, the same version as the engine, and, since'''),
    ]),
    ("docs/ARCHITECTURE.md", [
        ('''Ghostery 2.20.1 + bundled EasyList/EasyPrivacy''', '''Ghostery 2.20.3 (since 2026-12-01) + bundled EasyList/EasyPrivacy'''),
    ]),
])
