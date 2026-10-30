"""Abort before JUnit on bookmark-isolation failure; listener exceptions alone are insufficient."""
from patch_support import apply, ROOT
text = (ROOT / 'app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt').read_text(encoding='utf-8')
patches = [('app/build.gradle.kts', [(
    'testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"',
    'testInstrumentationRunner = "com.voidhorizon.browser.ProfileSafeRunner"',
)])]
if '        OwnerBookmarkGuard.snapshot()' in text:
    patches.append(('app/src/androidTest/java/com/voidhorizon/browser/FixtureHistoryCleanup.kt', [(
        '        OwnerFilterChoiceGuard.snapshot()\n        OwnerBookmarkGuard.snapshot()',
        '        OwnerFilterChoiceGuard.snapshot()',
    )]))
elif text.count('        OwnerFilterChoiceGuard.snapshot()') != 1:
    raise SystemExit('ABORT: unexpected run-listener state')
apply(patches)
