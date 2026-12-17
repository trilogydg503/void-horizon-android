<#
.SYNOPSIS
    Backs up the VOID HORIZON Android repository to D:\Void Horizon Android Backup\<yyyy-MM-dd-HHmm>\.

.DESCRIPTION
    Same layout as the hand-made backups of 2026-12-13 and 2026-12-15:

      void-horizon-android.bundle   whole Git history, every branch (git bundle --all, verified)
      repo\                         working copy incl. .git, local.properties and logs\personal-release
      RESTORE.txt                   how to restore, and what is NOT in the backup

    Left out: build outputs, .gradle, .kotlin, node_modules, .claude worktree folders (their
    branches are in the bundle), test-results and the rest of logs\. The signing keys are
    added only with -IncludeKeys, as a password-protected 7-Zip archive made by
    Backup-SigningKeys.ps1 (you type the password; it is never stored). Nothing is deleted:
    older backup folders stay as they are.

    Refuses to run with uncommitted changes (they would be missing from the bundle) unless
    -AllowDirty is given. Owner rules: no here-strings; run from any folder.

.EXAMPLE
    .\tools\backup\Backup-ToDDrive.ps1
.EXAMPLE
    .\tools\backup\Backup-ToDDrive.ps1 -IncludeKeys
#>
[CmdletBinding()]
param(
    [string]$Destination = 'D:\Void Horizon Android Backup',
    [switch]$AllowDirty,
    [switch]$IncludeKeys
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$keysScript = Join-Path $PSScriptRoot 'Backup-SigningKeys.ps1'
if ($IncludeKeys) {
    # Fail before the 5 GB copy, not after it.
    if (-not (Test-Path -LiteralPath $keysScript)) { throw "Missing $keysScript" }
    if ([Console]::IsInputRedirected) { throw '-IncludeKeys asks for a password. Run it yourself in a normal PowerShell window.' }
}

function Invoke-Git {
    param([Parameter(Mandatory)][string[]]$GitArgs)
    $out = & git @GitArgs 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "git $($GitArgs -join ' ') failed (exit $LASTEXITCODE): $out"
    }
    return $out
}

function Get-FolderBytes {
    param([Parameter(Mandatory)][string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return [int64]0 }
    $sum = (Get-ChildItem -LiteralPath $Path -Recurse -File -Force | Measure-Object Length -Sum).Sum
    if ($null -eq $sum) { return [int64]0 }
    return [int64]$sum
}

function Invoke-Robocopy {
    param(
        [Parameter(Mandatory)][string]$From,
        [Parameter(Mandatory)][string]$To,
        [string[]]$ExcludeDirs = @()
    )
    $rcArgs = @($From, $To, '/E', '/COPY:DAT', '/DCOPY:T', '/R:1', '/W:1', '/NFL', '/NDL', '/NP', '/NJH')
    if ($ExcludeDirs.Count -gt 0) { $rcArgs += '/XD'; $rcArgs += $ExcludeDirs }
    & robocopy @rcArgs | Out-Null
    # robocopy: 0-7 = success (files copied / extras / mismatches noted), 8+ = failure
    if ($LASTEXITCODE -ge 8) { throw "robocopy $From -> $To failed (exit $LASTEXITCODE)" }
}

# --- Source repository -------------------------------------------------------------------------
$repo = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '..\..')).Path
$top = (Invoke-Git @('-C', $repo, 'rev-parse', '--show-toplevel')) -replace '/', '\'
if ((Resolve-Path -LiteralPath $top).Path -ne $repo) { throw "Unexpected repository root: $top (expected $repo)" }

$dirty = @(Invoke-Git @('-C', $repo, 'status', '--porcelain'))
$dirty = @($dirty | Where-Object { $_ -and $_.Trim() })
if ($dirty.Count -gt 0 -and -not $AllowDirty) {
    Write-Host 'Uncommitted changes (they would not be in the bundle):'
    $dirty | ForEach-Object { Write-Host "  $_" }
    throw 'Working tree is not clean. Commit first, or re-run with -AllowDirty.'
}

$branch = (Invoke-Git @('-C', $repo, 'branch', '--show-current')) | Select-Object -First 1
$head = (Invoke-Git @('-C', $repo, 'rev-parse', '--short', 'HEAD')) | Select-Object -First 1
$headFull = (Invoke-Git @('-C', $repo, 'rev-parse', 'HEAD')) | Select-Object -First 1
$refCount = @(Invoke-Git @('-C', $repo, 'for-each-ref', '--format=%(refname)', 'refs/heads', 'refs/tags')).Count

$appVersion = 'unknown'
$m = Select-String -LiteralPath (Join-Path $repo 'app\build.gradle.kts') -Pattern 'versionName\s*=\s*"([^"]+)"' | Select-Object -First 1
if ($m) { $appVersion = $m.Matches[0].Groups[1].Value }
$geckoVersion = 'unknown'
$g = Select-String -LiteralPath (Join-Path $repo 'gradle\libs.versions.toml') -Pattern '^geckoview\s*=\s*"([^"]+)"' | Select-Object -First 1
if ($g) { $geckoVersion = $g.Matches[0].Groups[1].Value }

# --- Destination -------------------------------------------------------------------------------
$qualifier = Split-Path -Path $Destination -Qualifier
if (-not (Test-Path -LiteralPath "$qualifier\")) { throw "Drive $qualifier is not available. Plug in / mount the backup drive first." }
if (-not (Test-Path -LiteralPath $Destination)) { New-Item -ItemType Directory -Path $Destination | Out-Null }

$releaseDir = Join-Path $repo 'logs\personal-release'
$estimate = (Get-FolderBytes (Join-Path $repo '.git')) * 2 + (Get-FolderBytes $releaseDir) + 1GB
$free = (Get-PSDrive -Name $qualifier.TrimEnd(':')).Free
if ($free -lt $estimate) {
    throw ('Not enough space on {0}: {1:N1} GB free, about {2:N1} GB needed.' -f $qualifier, ($free / 1GB), ($estimate / 1GB))
}

$stamp = Get-Date -Format 'yyyy-MM-dd-HHmm'
$target = Join-Path $Destination $stamp
if (Test-Path -LiteralPath $target) { throw "Backup folder already exists: $target (wait a minute and re-run)" }
New-Item -ItemType Directory -Path $target | Out-Null
Write-Host "Backing up $repo"
Write-Host "  to $target"
Write-Host "  $branch at $head, app $appVersion, GeckoView $geckoVersion"

# --- 1. Git bundle -----------------------------------------------------------------------------
$bundle = Join-Path $target 'void-horizon-android.bundle'
Write-Host '[1/4] git bundle (all branches and tags)...'
Invoke-Git @('-C', $repo, 'bundle', 'create', $bundle, '--all') | Out-Null
Invoke-Git @('-C', $repo, 'bundle', 'verify', $bundle) | Out-Null
$bundleHeads = @(Invoke-Git @('bundle', 'list-heads', $bundle) | Where-Object { $_ -match ' refs/(heads|tags)/' }).Count
if ($bundleHeads -ne $refCount) { throw "Bundle has $bundleHeads branches/tags, repository has $refCount." }

# --- 2. Working copy ---------------------------------------------------------------------------
$repoCopy = Join-Path $target 'repo'
Write-Host '[2/4] repository copy (without build outputs, caches, worktrees, logs)...'
$exclude = @(
    (Join-Path $repo '.claude'),
    (Join-Path $repo '.idea'),
    (Join-Path $repo 'logs'),
    (Join-Path $repo 'test-results'),
    'build', 'node_modules', '.gradle', '.kotlin', '.cxx', '.externalNativeBuild'
)
Invoke-Robocopy -From $repo -To $repoCopy -ExcludeDirs $exclude

# --- 3. Released APKs and their reports --------------------------------------------------------
Write-Host '[3/4] logs\personal-release (released APKs and reports)...'
$releaseBytes = [int64]0
$releaseFiles = 0
if (Test-Path -LiteralPath $releaseDir) {
    $releaseCopy = Join-Path $repoCopy 'logs\personal-release'
    Invoke-Robocopy -From $releaseDir -To $releaseCopy
    $srcFiles = @(Get-ChildItem -LiteralPath $releaseDir -Recurse -File -Force)
    $dstFiles = @(Get-ChildItem -LiteralPath $releaseCopy -Recurse -File -Force)
    $releaseFiles = $srcFiles.Count
    $releaseBytes = Get-FolderBytes $releaseDir
    $copiedBytes = Get-FolderBytes $releaseCopy
    if ($dstFiles.Count -ne $srcFiles.Count -or $copiedBytes -ne $releaseBytes) {
        throw "personal-release copy differs: $($dstFiles.Count)/$($srcFiles.Count) files, $copiedBytes/$releaseBytes bytes."
    }
}

# Check the copied repository is a working Git repository at the same commit.
$copyHead = (Invoke-Git @('-c', "safe.directory=$($repoCopy -replace '\\', '/')", '-C', $repoCopy, 'rev-parse', 'HEAD')) | Select-Object -First 1
if ($copyHead -ne $headFull) { throw "Copied repository is at $copyHead, expected $headFull." }

# --- 4. RESTORE.txt ----------------------------------------------------------------------------
Write-Host '[4/4] RESTORE.txt...'
$restore = @(
    'VOID HORIZON ANDROID BACKUP (made on the date in the folder name)',
    "Commit: $branch at $head (daily app $appVersion, GeckoView $geckoVersion)",
    'Made by: tools\backup\Backup-ToDDrive.ps1',
    '',
    'void-horizon-android.bundle  whole Git history, every branch, in one file',
    'repo\                        the same repository with its files, ready to copy back',
    '                             (incl. released APKs and their reports in logs\personal-release)',
    '',
    'To restore (PowerShell), either copy repo\ to C:\void horizon android, or:',
    '  git clone -b main "void-horizon-android.bundle" "C:\void horizon android"',
    'If you cloned, run inside the new folder: git remote remove origin',
    'Then, inside C:\void horizon android:',
    '  git config --local core.autocrlf false',
    '  git config --local user.name and user.email as shown in CLAUDE.md',
    '  check that local.properties has the right Android SDK path (sdk.dir=...); a clone has no such file',
    "  `$env:JAVA_HOME = 'C:\Program Files\Android\Android Studio\jbr'",
    '  .\gradlew.bat assembleDebug',
    'For the Shield tools, run npm ci inside tools\shield.',
    'If you copied repo\, "git worktree prune" removes the records of the .claude worktree folders',
    'that are not in this backup.',
    '',
    'NOT in this backup:',
    '- the release signing key (%USERPROFILE%\.void-horizon-android-signing: the .p12 file and',
    '  credentials.json, its password). Without it, updates cannot be installed over the daily app',
    '  on any phone. Back up that whole folder separately, encrypted (docs\PERSONAL-APK.md).',
    '- the debug key (%USERPROFILE%\.android\debug.keystore). Without it, a new debug build cannot',
    '  be installed over the debug app on the phone.',
    '- anything on the phones: browser profiles (bookmarks, history, settings)',
    '- the rest of logs\ (test logs, screenshots, the BUG-115 videos) and test-results',
    '- build, .gradle, .kotlin, node_modules (a build and npm ci recreate them)',
    '- .claude worktree folders (their branches ARE included)'
)
Set-Content -LiteralPath (Join-Path $target 'RESTORE.txt') -Value $restore -Encoding utf8

$total = Get-FolderBytes $target
Write-Host ''
Write-Host 'BACKUP OK'
Write-Host ('  Folder:   {0}' -f $target)
Write-Host ('  Commit:   {0} at {1} (app {2}, GeckoView {3})' -f $branch, $head, $appVersion, $geckoVersion)
Write-Host ('  Bundle:   verified, {0} branches/tags, {1:N1} MB' -f $bundleHeads, ((Get-Item -LiteralPath $bundle).Length / 1MB))
Write-Host ('  Releases: {0} files, {1:N1} GB, sizes match' -f $releaseFiles, ($releaseBytes / 1GB))
Write-Host ('  Total:    {0:N1} GB; {1:N1} GB left on {2}' -f ($total / 1GB), ((Get-PSDrive -Name $qualifier.TrimEnd(':')).Free / 1GB), $qualifier)
if ($dirty.Count -gt 0) { Write-Host "  NOTE: run with -AllowDirty; $($dirty.Count) uncommitted change(s) are only in repo\, not in the bundle." }
if ($IncludeKeys) {
    Write-Host ''
    & $keysScript -Target $target
} else {
    Write-Host '  Signing keys: not included (add them with .\tools\backup\Backup-SigningKeys.ps1).'
}
