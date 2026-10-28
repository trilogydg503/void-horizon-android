"""Canary build type for the YouTube live canary (owner-approved 2026-10-27).

`canary` = debug-signed, debuggable, own package (com.voidhorizon.browser.canary) and data,
main assets (the release Shield rules) plus src/canary (probe extension + VariantHooks).
BrowserEngine calls VariantHooks.onEngine, which is a no-op in debug and release.
"""
from patch_support import apply
apply([
    ('app/build.gradle.kts', [(
        '            versionNameSuffix = "-debug"\n        }\n        release {\n',
        '            versionNameSuffix = "-debug"\n        }\n'
        '        // YouTube live canary (tools/canary): own package and throwaway data next to the owner\'s\n'
        '        // apps; release Shield rules (main assets) plus the test-only probe in src/canary.\n'
        '        create("canary") {\n'
        '            initWith(getByName("debug"))\n'
        '            applicationIdSuffix = ".canary"\n'
        '            versionNameSuffix = "-canary"\n'
        '            matchingFallbacks += "debug"\n'
        '        }\n'
        '        release {\n',
    )]),
    ('app/src/main/java/com/voidhorizon/browser/engine/BrowserEngine.kt', [(
        '                it.installShield()\n                it.clearStoredPermissions()\n            }\n',
        '                it.installShield()\n                it.clearStoredPermissions()\n'
        '                // No-op in debug and release; the canary build type installs its test probe.\n'
        '                com.voidhorizon.browser.variant.VariantHooks.onEngine(app, it)\n            }\n',
    )]),
])
