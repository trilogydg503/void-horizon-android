"""Pin the October 21 Android security update; dependencies are unchanged."""
from patch_support import apply
apply([('gradle/libs.versions.toml', [('geckoview = "158.0.20261007201254"', 'geckoview = "158.0.20261021001945"')])])
