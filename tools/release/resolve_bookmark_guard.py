"""BUG-091: resolve a debug-profile bookmark copy left by an interrupted test run.

The phone suite refuses to start while such a copy differs from the current bookmark files.
The owner chooses:
  restore       put the copy (bookmarks before the interrupted run) back; the current
                files are set aside on the phone
  keep-current  keep the current bookmark files; the old copy is set aside on the phone
Nothing is deleted. Set-aside files stay in the debug app's no_backup folder
(`vh-bookmarks-set-aside-<time>`); this tool records only names and SHA-256 hashes.
Runs a no-Activity instrumentation; never installs, uninstalls or clears data.
"""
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
FILES = ('bookmarks.json', 'bookmarks-v1-backup.json')
COPIES = ('no_backup/vh-owner-bookmarks.bin', 'cache/vh-owner-bookmarks.bin')
CHOICES = ('restore', 'keep-current')


def instrument_args(choice):
    if choice not in CHOICES:
        raise ValueError('Unknown choice')
    return ['shell', 'am', 'instrument', '-w', '-e', 'vhBookmarkGuardLeftover', choice,
            '-e', 'class', 'com.voidhorizon.browser.BookmarkGuardLifecycleTest',
            '-e', 'listener', 'com.voidhorizon.browser.BookmarkGuardCleanup',
            PACKAGE + '.test/com.voidhorizon.browser.ProfileSafeRunner']


def set_aside_names(listing):
    return sorted(n for n in listing.split() if re.fullmatch(r'vh-bookmarks-set-aside-\d+', n))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--choice', required=True, choices=CHOICES)
    parser.add_argument('--output', required=True, type=Path)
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

    def exists(path):
        return subprocess.run([str(ADB), '-s', serial, 'shell', 'run-as', PACKAGE, 'test', '-e', path],
                              capture_output=True).returncode == 0

    def hashes():
        return {name: adb('shell', 'run-as', PACKAGE, 'sha256sum', 'files/profile/' + name).split()[0]
                if exists('files/profile/' + name) else None for name in FILES}

    def listing():
        return set_aside_names(adb('shell', 'run-as', PACKAGE, 'ls', 'no_backup') if exists('no_backup') else '')

    if not any(exists(path) for path in COPIES):
        raise SystemExit('No interrupted-run bookmark copy on the phone; nothing to resolve')
    if re.search(r'state=(?:PLAYING\(3\)|3\b)', adb('shell', 'dumpsys', 'media_session')):
        raise SystemExit('Refusing to interrupt playing media')
    out.mkdir(parents=True)
    report = {'choice': args.choice, 'status': 'FAIL', 'before': hashes(), 'set_aside_before': listing()}
    try:
        output = adb(*instrument_args(args.choice))
        (out / 'instrumentation.txt').write_text(output, encoding='utf-8')
        report['instrumentation_ok'] = 'OK (1 test)' in output
        report['copy_removed'] = not any(exists(path) for path in COPIES)
        if report['instrumentation_ok'] and report['copy_removed']:
            report['status'] = 'PASS'
    finally:
        report['after'] = hashes()
        report['set_aside_after'] = listing()
        report['set_aside_new'] = sorted(set(report['set_aside_after']) - set(report['set_aside_before']))
        (out / 'summary.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    if report['status'] != 'PASS':
        raise SystemExit('Not resolved; the copy and current files are as the report shows')
    print(f"PASS: {args.choice}; set aside on the phone: {', '.join(report['set_aside_new']) or 'nothing (copy was reused)'}")


if __name__ == '__main__':
    main()
