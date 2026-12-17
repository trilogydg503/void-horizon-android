"""Fix: Backup-SigningKeys.ps1 test step never asked for the password.

For `7z t`, a bare `-p` means an EMPTY password (only `7z a` prompts on a bare -p), so the
test always failed with "Wrong password?" and deleted the new archive. Without -p, 7-Zip
prompts when it meets the encrypted header. Also corrects the wording: 7-Zip asks once when
creating; the test entry is the second entry that catches a typo.

Idempotent; every anchor count is asserted before anything is written.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET = os.path.join(ROOT, 'tools', 'backup', 'Backup-SigningKeys.ps1')

EDITS = [
    (
        'test-call',
        "Write-Host 'Now type the same password once more to test the archive.'\n"
        "& $sevenZip t -p -- $archive\n",
        "Write-Host 'Now type the same password again to test the archive (this catches a typo).'\n"
        "# No -p here: for 't' a bare -p means an EMPTY password (only 'a' prompts on it).\n"
        "# Without -p, 7-Zip asks for the password when it opens the encrypted header.\n"
        "& $sevenZip t -- $archive\n",
    ),
    (
        'intro-text',
        "Write-Host '7-Zip will ask for it twice. Nothing is shown while you type.'\n",
        "Write-Host 'You type it twice: once to create the archive, once to test it. Nothing is shown while you type.'\n",
    ),
    (
        'help-text',
        "can't run this script for you (it refuses when input is not a real console). 7-Zip asks\n"
        "    for it twice when creating, and the script then asks once more to test the archive. If\n"
        "    that test fails, the new archive is deleted and nothing else changes.\n",
        "can't run this script for you (it refuses when input is not a real console). 7-Zip asks\n"
        "    for it once when creating (it has no confirm prompt), then once more when the script\n"
        "    tests the archive; that second entry is the typo check. If the test fails, the new\n"
        "    archive is deleted and nothing else changes.\n",
    ),
]


def main() -> int:
    with open(TARGET, 'rb') as fh:
        text = fh.read().decode('utf-8')
    crlf = '\r\n' in text
    work = text.replace('\r\n', '\n') if crlf else text

    plan = []
    for name, old, new in EDITS:
        n_old, n_new = work.count(old), work.count(new)
        if n_new == 1:
            plan.append((name, None))
            continue
        if n_new > 1 or n_old != 1:
            print(f'FAIL {name}: anchor {n_old}x, new text {n_new}x (expected 1 and 0); nothing written')
            return 1
        plan.append((name, (old, new)))

    changed = []
    for name, edit in plan:
        if edit is None:
            print(f'skip {name}: already applied')
            continue
        work = work.replace(edit[0], edit[1], 1)
        changed.append(name)

    if not changed:
        print('No changes; already patched.')
        return 0

    out = work.replace('\n', '\r\n') if crlf else work
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(TARGET), suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as fh:
            fh.write(out.encode('utf-8'))
        os.replace(tmp, TARGET)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise
    print(f'Patched {os.path.relpath(TARGET, ROOT)}: {", ".join(changed)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
