"""Use a recoverable native choice guard before any test Activity, restored at run end."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt', [
    ('        OwnerDownloadGuard.snapshot()', '        OwnerDownloadGuard.snapshot()\n        OwnerFilterChoiceGuard.snapshot()'),
    ('        OwnerSessionGuard.restore()', '        OwnerSessionGuard.restore()\n        OwnerFilterChoiceGuard.restore()'),
])])
