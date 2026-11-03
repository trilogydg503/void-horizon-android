"""Pin GeckoView 159.0.1 (MFSA 2026-123, high-impact CVE-2026-120572); dependency set unchanged."""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "159.0.20261022150525"', 'geckoview = "159.0.20261102144711"')])])
