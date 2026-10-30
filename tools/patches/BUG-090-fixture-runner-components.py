"""Keep legacy explicit instrumentation components aligned with the safe runner."""
from patch_support import apply
apply([
    ('tools/fixtures/Test-PrivateTabs.ps1', [(
        '$vhRunner = "$vhPackage.test/androidx.test.runner.AndroidJUnitRunner"',
        '$vhRunner = "$vhPackage.test/com.voidhorizon.browser.ProfileSafeRunner"',
    )]),
    ('tools/fixtures/Test-SessionRestore.ps1', [
        ('$vhRunner = "$vhPackage.test/androidx.test.runner.AndroidJUnitRunner"',
         '$vhRunner = "$vhPackage.test/com.voidhorizon.browser.ProfileSafeRunner"'),
        ('-e vhRestorePhase true $vhRunner)',
         '-e vhRestorePhase true -e listener com.voidhorizon.browser.BookmarkGuardCleanup $vhRunner)'),
    ]),
    ('tools/release/check_bookmark_guard_refusal.py', [(
        "        report['status'] = 'PASS'", '''        positive = adb('shell', 'am', 'instrument', '-w', '-e', 'vhBookmarkLifecycleProbe', 'true',
                       '-e', 'class', 'com.voidhorizon.browser.BookmarkGuardLifecycleTest',
                       '-e', 'listener', 'com.voidhorizon.browser.BookmarkGuardCleanup',
                       PACKAGE + '.test/com.voidhorizon.browser.ProfileSafeRunner')
        (out / 'lifecycle.txt').write_text(positive, encoding='utf-8')
        report['lifecycle_pass'] = 'OK (1 test)' in positive
        retained = subprocess.run([str(ADB), '-s', ready[0], 'shell', 'run-as', PACKAGE,
                                   'test', '-e', 'cache/vh-owner-bookmarks.bin'], capture_output=True).returncode == 0
        report['recovery_removed'] = not retained
        if not report['lifecycle_pass'] or retained:
            raise RuntimeError('Bookmark-only listener did not complete recovery')
        report['status'] = 'PASS' '''.rstrip()),
    ]),
])
