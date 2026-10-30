"""Allow at least two 2-second fixture ticks before the deliberate Stop."""
from patch_support import apply
apply([('app/src/androidTest/java/com/voidhorizon/browser/ListSelectionTest.kt', [
    ('        SystemClock.sleep(3_000)', '        // The server audit requires two distinct 2-second ticks before Stop.\n        SystemClock.sleep(6_000)'),
])])
