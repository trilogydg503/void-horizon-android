<#
.SYNOPSIS
    Adds the signing keys to a D: backup folder as a password-protected 7-Zip archive.

.DESCRIPTION
    Creates <backup folder>\signing-keys.7z (AES-256, file names encrypted too, -mhe=on) with:

      .void-horizon-android-signing\void-horizon-android.p12   release key (daily app updates)
      .void-horizon-android-signing\credentials.json           its generated password
      .android\debug.keystore                                  debug key (debug app updates)

    Paths are relative to %USERPROFILE%, so extracting into %USERPROFILE% puts them back.

    The password is typed into 7-Zip's own prompt in YOUR PowerShell window. It is never a
    parameter, never stored, never written to a file or the command history, and an agent
    can't run this script for you (it refuses when input is not a real console). 7-Zip asks
    for it once when creating (it has no confirm prompt), then once more when the script
    tests the archive; that second entry is the typo check. If the test fails, the new
    archive is deleted and nothing else changes.

    Forgetting the password makes this archive useless. Keep the password somewhere
    other than D: and this PC: a password manager, or written down and kept somewhere safe.

.PARAMETER Target
    Backup folder to add the archive to. Default: the newest yyyy-MM-dd-HHmm folder in
    D:\Void Horizon Android Backup.

.EXAMPLE
    .\tools\backup\Backup-SigningKeys.ps1
.EXAMPLE
    .\tools\backup\Backup-SigningKeys.ps1 -Target "D:\Void Horizon Android Backup\2026-12-16-1723"
#>
[CmdletBinding()]
param(
    [string]$Target
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$backupRoot = 'D:\Void Horizon Android Backup'

if ([Console]::IsInputRedirected) {
    throw 'This script asks for a password. Run it yourself in a normal PowerShell window.'
}

$sevenZip = @(
    (Join-Path $env:ProgramFiles '7-Zip\7z.exe'),
    (Join-Path ${env:ProgramFiles(x86)} '7-Zip\7z.exe')
) | Where-Object { $_ -and (Test-Path -LiteralPath $_) } | Select-Object -First 1
if (-not $sevenZip) { throw '7-Zip is not installed (looked in Program Files). Install it from https://www.7-zip.org/ first.' }

# --- Backup folder -----------------------------------------------------------------------------
if (-not $Target) {
    if (-not (Test-Path -LiteralPath $backupRoot)) { throw "No backup root at $backupRoot. Run Backup-ToDDrive.ps1 first." }
    $newest = Get-ChildItem -LiteralPath $backupRoot -Directory |
        Where-Object { $_.Name -match '^\d{4}-\d{2}-\d{2}-\d{4}$' } |
        Sort-Object Name -Descending | Select-Object -First 1
    if (-not $newest) { throw "No dated backup folder in $backupRoot. Run Backup-ToDDrive.ps1 first." }
    $Target = $newest.FullName
}
if (-not (Test-Path -LiteralPath $Target -PathType Container)) { throw "Backup folder not found: $Target" }
$restoreTxt = Join-Path $Target 'RESTORE.txt'
if (-not (Test-Path -LiteralPath $restoreTxt)) { throw "$Target has no RESTORE.txt; is it a Backup-ToDDrive.ps1 folder?" }

$archive = Join-Path $Target 'signing-keys.7z'
if (Test-Path -LiteralPath $archive) { throw "$archive already exists. Nothing changed." }

# --- Key files (relative to %USERPROFILE%) -----------------------------------------------------
$required = @(
    '.void-horizon-android-signing\void-horizon-android.p12',
    '.void-horizon-android-signing\credentials.json'
)
$optional = @('.android\debug.keystore')
foreach ($rel in $required) {
    if (-not (Test-Path -LiteralPath (Join-Path $env:USERPROFILE $rel) -PathType Leaf)) {
        throw "Missing release key file: %USERPROFILE%\$rel. Nothing changed."
    }
}
$files = @($required)
foreach ($rel in $optional) {
    if (Test-Path -LiteralPath (Join-Path $env:USERPROFILE $rel) -PathType Leaf) { $files += $rel }
    else { Write-Warning "Not found, skipped: %USERPROFILE%\$rel" }
}

Write-Host "Adding the signing keys to $Target"
foreach ($rel in $files) { Write-Host "  %USERPROFILE%\$rel" }
Write-Host ''
Write-Host 'Pick a strong password: at least 5-6 random words, or 20+ characters.'
Write-Host 'Save it in a password manager or on paper, NOT on D: and not in a file on this PC.'
Write-Host 'You type it twice: once to create the archive, once to test it. Nothing is shown while you type.'
Write-Host ''

# --- 1. Create (7-Zip prompts for the password; -p with no value) ------------------------------
Push-Location -LiteralPath $env:USERPROFILE
try {
    & $sevenZip a -t7z -mhe=on -mx=9 -p -- $archive @files
    $addExit = $LASTEXITCODE
}
finally {
    Pop-Location
}
if ($addExit -ne 0) {
    if (Test-Path -LiteralPath $archive) { Remove-Item -LiteralPath $archive -Force }
    throw "7-Zip could not create the archive (exit $addExit). Nothing was kept."
}

# --- 2. Test: proves the password can be typed again and the data is intact --------------------
Write-Host ''
Write-Host 'Now type the same password again to test the archive (this catches a typo).'
# No -p here: for 't' a bare -p means an EMPTY password (only 'a' prompts on it).
# Without -p, 7-Zip asks for the password when it opens the encrypted header.
& $sevenZip t -- $archive
$testExit = $LASTEXITCODE
if ($testExit -ne 0) {
    Remove-Item -LiteralPath $archive -Force
    throw "Test failed (exit $testExit): wrong password or damaged archive. The new archive was deleted; run the script again."
}

# --- 3. Record it in RESTORE.txt ---------------------------------------------------------------
$stamp = Get-Date -Format 'yyyy-MM-dd HH:mm'
$hash = (Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant()
$size = (Get-Item -LiteralPath $archive).Length
$listed = ($files | ForEach-Object { "    $_" })
$section = @(
    '',
    "SIGNING KEYS ADDED $stamp (replaces the 'NOT in this backup' key lines above)",
    "signing-keys.7z  AES-256, file names encrypted, $size bytes",
    "                 SHA-256 $hash",
    'Contains (paths relative to %USERPROFILE%):'
) + $listed + @(
    'The password is NOT stored in this backup. Without it the archive cannot be opened.',
    '',
    'To restore the keys (only if they are missing; never overwrite a working key folder):',
    '  Explorer: right-click signing-keys.7z > 7-Zip > Extract files... > Extract to: %USERPROFILE%',
    '  or PowerShell:',
    '    & "C:\Program Files\7-Zip\7z.exe" x "signing-keys.7z" "-o$env:USERPROFILE"',
    'The next release signing run locks the key folder to your user again',
    '(tools\release\sign_personal_apk.py). Check the certificate SHA-256 of the next signed APK',
    'against docs\PERSONAL-APK.md before installing it.'
)
Add-Content -LiteralPath $restoreTxt -Value $section -Encoding utf8

Write-Host ''
Write-Host 'SIGNING KEYS BACKED UP'
Write-Host ('  Archive: {0} ({1} bytes, {2} files, tested OK)' -f $archive, $size, $files.Count)
Write-Host ('  SHA-256: {0}' -f $hash)
Write-Host '  RESTORE.txt updated. Keep the password safe; it is the only way in.'
