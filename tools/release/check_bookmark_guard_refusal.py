"""Prove the test-only runner refuses a corrupt synthetic copy before JUnit starts."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'device'))
from phone import PhoneError, select  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
ADB = Path(os.environ['LOCALAPPDATA']) / r'Android\Sdk\platform-tools\adb.exe'
PACKAGE = 'com.voidhorizon.browser.debug'
FILES = ('session.json', 'bookmarks.json', 'downloads.json', 'history.json', 'bookmarks-v1-backup.json')


def refused(output):
    return ('REFUSED: bookmark isolation failed;' in output and 'No tests started.' in output
            and 'INSTRUMENTATION_STATUS: test=' not in output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--install', action='store_true', help='Install over the existing debug and test APKs, never clear/uninstall')
    args = parser.parse_args()
    out = args.output.resolve()
    if not out.is_relative_to(ROOT / 'logs') or out.exists():
        raise SystemExit('Output must be a new folder under project logs')
    try:
        serial = select(PACKAGE, adb=ADB)
    except PhoneError as error:
        raise SystemExit(f'REFUSED: {error}')
    def adb(*cmd):
        return subprocess.check_output([str(ADB), '-s', serial, *cmd], text=True)
    if 'mWakefulness=Awake' not in adb('shell', 'dumpsys', 'power'):
        raise SystemExit('Phone must be awake and owner-unlocked')
    if re.search(r'state=(?:PLAYING\(3\)|3\b)', adb('shell', 'dumpsys', 'media_session')):
        raise SystemExit('Refusing to interrupt playing media')
    def hashes():
        result = {}
        for name in FILES:
            exists = subprocess.run([str(ADB), '-s', serial, 'shell', 'run-as', PACKAGE,
                                     'test', '-f', 'files/profile/' + name], capture_output=True).returncode == 0
            result[name] = adb('shell', 'run-as', PACKAGE, 'sha256sum', 'files/profile/' + name).split()[0] if exists else None
        return result
    before = hashes()
    out.mkdir(parents=True)
    report = {'status': 'FAIL', 'before': before}
    try:
        if args.install:
            for relative in ('app/build/outputs/apk/debug/app-debug.apk',
                             'app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk'):
                output = adb('install', '-r', str(ROOT / relative))
                if 'Success' not in output:
                    raise RuntimeError('Install-over did not report success')
        output = adb('shell', 'am', 'instrument', '-w', '-e', 'vhBookmarkGuardProbe', 'refuse',
                     '-e', 'class', 'com.voidhorizon.browser.BookmarkReviewTest',
                     PACKAGE + '.test/com.voidhorizon.browser.ProfileSafeRunner')
        (out / 'instrumentation.txt').write_text(output, encoding='utf-8')
        report['refused_before_tests'] = refused(output)
        if not report['refused_before_tests']:
            raise RuntimeError('Expected pre-JUnit refusal was not observed')
        positive = adb('shell', 'am', 'instrument', '-w', '-e', 'vhBookmarkLifecycleProbe', 'true',
                       '-e', 'class', 'com.voidhorizon.browser.BookmarkGuardLifecycleTest',
                       '-e', 'listener', 'com.voidhorizon.browser.BookmarkGuardCleanup',
                       PACKAGE + '.test/com.voidhorizon.browser.ProfileSafeRunner')
        (out / 'lifecycle.txt').write_text(positive, encoding='utf-8')
        report['lifecycle_pass'] = 'OK (1 test)' in positive
        retained = subprocess.run([str(ADB), '-s', serial, 'shell', 'run-as', PACKAGE,
                                   'test', '-e', 'no_backup/vh-owner-bookmarks.bin'], capture_output=True).returncode == 0
        report['recovery_removed'] = not retained
        if not report['lifecycle_pass'] or retained:
            raise RuntimeError('Bookmark-only listener did not complete recovery')
        report['status'] = 'PASS'
    finally:
        report['after'] = hashes()
        report['profile_unchanged'] = report['after'] == before
        if not report['profile_unchanged']:
            report['status'] = 'FAIL'
        (out / 'summary.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if report['status'] != 'PASS':
        raise SystemExit('Guard refusal verification failed; inspect local report')
    print('PASS: refused before JUnit; five protected files/absence unchanged; no owner recovery copy fault-injected')


if __name__ == '__main__':
    main()
