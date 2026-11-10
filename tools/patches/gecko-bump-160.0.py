"""Pin GeckoView 160.0 (MFSA 2026-125, impact High); POM: androidx.collection 1.7.0, kotlin-stdlib 2.4.21.

Firefox 160 moved network.captive-portal-service.enabled from all.js to StaticPrefList.yaml
(same name, default false); the pref check's source file follows it.
"""
from patch_support import apply
apply([
    ('gradle/libs.versions.toml', [('geckoview = "159.0.20261102144711"', 'geckoview = "160.0.20261104181552"')]),
    ('app/src/main/assets/gecko/engine-prefs.json', [(
        '      "why": "No captive-portal probe traffic.",\n'
        '      "defined_in": ["modules/libpref/init/all.js"]\n',
        '      "why": "No captive-portal probe traffic.",\n'
        '      "defined_in": ["modules/libpref/init/StaticPrefList.yaml"]\n',
    )]),
])
