"""Add -IncludeKeys to tools/backup/Backup-ToDDrive.ps1 (calls Backup-SigningKeys.ps1).

Idempotent: each edit is skipped when its new text is already present. Every anchor's
match count is asserted before anything is written; on any mismatch nothing is written.
"""
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET = os.path.join(ROOT, 'tools', 'backup', 'Backup-ToDDrive.ps1')

EDITS = [
    (
        'description',
        "    branches are in the bundle), test-results and the rest of logs\\. The signing key is never\n"
        "    copied. Nothing is deleted: older backup folders stay as they are.\n",
        "    branches are in the bundle), test-results and the rest of logs\\. The signing keys are\n"
        "    added only with -IncludeKeys, as a password-protected 7-Zip archive made by\n"
        "    Backup-SigningKeys.ps1 (you type the password; it is never stored). Nothing is deleted:\n"
        "    older backup folders stay as they are.\n",
    ),
    (
        'example',
        ".EXAMPLE\n    .\\tools\\backup\\Backup-ToDDrive.ps1\n#>\n",
        ".EXAMPLE\n    .\\tools\\backup\\Backup-ToDDrive.ps1\n"
        ".EXAMPLE\n    .\\tools\\backup\\Backup-ToDDrive.ps1 -IncludeKeys\n#>\n",
    ),
    (
        'param',
        "    [switch]$AllowDirty\n)\n",
        "    [switch]$AllowDirty,\n    [switch]$IncludeKeys\n)\n",
    ),
    (
        'early-check',
        "$ErrorActionPreference = 'Stop'\n\nfunction Invoke-Git {\n",
        "$ErrorActionPreference = 'Stop'\n\n"
        "$keysScript = Join-Path $PSScriptRoot 'Backup-SigningKeys.ps1'\n"
        "if ($IncludeKeys) {\n"
        "    # Fail before the 5 GB copy, not after it.\n"
        "    if (-not (Test-Path -LiteralPath $keysScript)) { throw \"Missing $keysScript\" }\n"
        "    if ([Console]::IsInputRedirected) { throw '-IncludeKeys asks for a password. Run it yourself in a normal PowerShell window.' }\n"
        "}\n\n"
        "function Invoke-Git {\n",
    ),
    (
        'call-keys',
        "if ($dirty.Count -gt 0) { Write-Host \"  NOTE: run with -AllowDirty; $($dirty.Count) uncommitted change(s) are only in repo\\, not in the bundle.\" }\n",
        "if ($dirty.Count -gt 0) { Write-Host \"  NOTE: run with -AllowDirty; $($dirty.Count) uncommitted change(s) are only in repo\\, not in the bundle.\" }\n"
        "if ($IncludeKeys) {\n"
        "    Write-Host ''\n"
        "    & $keysScript -Target $target\n"
        "} else {\n"
        "    Write-Host '  Signing keys: not included (add them with .\\tools\\backup\\Backup-SigningKeys.ps1).'\n"
        "}\n",
    ),
]


def main() -> int:
    with open(TARGET, 'rb') as fh:
        raw = fh.read()
    text = raw.decode('utf-8')
    crlf = '\r\n' in text
    work = text.replace('\r\n', '\n') if crlf else text

    plan = []
    for name, old, new in EDITS:
        n_old, n_new = work.count(old), work.count(new)
        # Check the new text first: some new texts contain their anchor (append-style edits).
        if n_new == 1:
            plan.append((name, None))
            continue
        if n_new > 1:
            print(f'FAIL {name}: new text found {n_new} times (expected 0 or 1); nothing written')
            return 1
        if n_old != 1:
            print(f'FAIL {name}: anchor found {n_old} times (expected 1); nothing written')
            return 1
        plan.append((name, (old, new)))

    changed = []
    for name, edit in plan:
        if edit is None:
            print(f'skip {name}: already applied')
            continue
        old, new = edit
        work = work.replace(old, new, 1)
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
