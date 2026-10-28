"""Pin GeckoView 159.0 (MFSA 2026-118, high-impact fixes); dependency set unchanged."""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "158.0.20261021001945"', 'geckoview = "159.0.20261022150525"')])])
