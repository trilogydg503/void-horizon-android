# Runs the real measurement script with a PowerShell fake ADB, synthetic file bytes,
# no real device commands, no sleeps and no measurement-report writes. No Pester required.
$ErrorActionPreference = 'Stop'
$vhScript = Join-Path $PSScriptRoot '../Measure-Performance.ps1'
$vhFake = Join-Path $PSScriptRoot 'Fake-Adb.ps1'
$vhPreviousSerial = $env:ANDROID_SERIAL
$vhPreviousFixture = $global:VHPerfFixture
$vhOriginal = 'OWNER NORMAL TABS - fixture bytes'
$vhPassed = 0
function Get-Command {
    param([string]$Name, [string]$ErrorAction)
    if ($Name -ne 'adb') { throw 'Unexpected test command resolution' }
    [pscustomobject]@{ Source = $vhFake }
}
function Start-Sleep { param([int]$Seconds, [int]$Milliseconds) }
function Add-Content { param([string]$Encoding, [string]$LiteralPath, [string]$Value) }
function Assert-Fixture([bool]$condition, [string]$reason) {
    if (-not $condition) { throw "FAIL $($global:VHPerfFixture.Failure): $reason" }
}
function Invoke-Case([string]$failure, [bool]$absent = $false) {
    $global:VHPerfFixture = [pscustomobject]@{
        Files = @{}
        Failure = $failure
        RemovalAttempted = $false
        Focus = 'launcher'
        Locked = $false
        Commands = [Collections.Generic.List[string]]::new()
        Copies = [Collections.Generic.List[string]]::new()
    }
    $fixture = $global:VHPerfFixture
    if (-not $absent) { $fixture.Files['files/profile/session.json'] = $vhOriginal }
    switch ($failure) {
        'existing-backup' { $fixture.Files['cache/vh-perf-session.json'] = 'EARLIER BACKUP' }
        'existing-marker' { $fixture.Files['cache/vh-perf-session.absent'] = '' }
        'existing-stage' { $fixture.Files['files/profile/vh-perf-session.restore'] = 'EARLIER STAGE' }
    }
    $caught = $null
    try { $null = & $vhScript -ColdRuns 1 -HotRuns 0 -IdleSeconds 0 }
    catch { $caught = $_.Exception.Message }
    $success = $failure -in @('success', 'lock-during-run')
    Assert-Fixture (($null -eq $caught) -eq $success) "unexpected outcome: $caught"
    $originalPath = 'files/profile/session.json'
    $backupPath = 'cache/vh-perf-session.json'
    $markerPath = 'cache/vh-perf-session.absent'
    $stagePath = 'files/profile/vh-perf-session.restore'
    switch ($failure) {
        { $_ -in @('success', 'lock-during-run') } {
            if ($absent) { Assert-Fixture (-not $fixture.Files.ContainsKey($originalPath)) 'invented a saved owner session' }
            else { Assert-Fixture ($fixture.Files[$originalPath] -ceq $vhOriginal) 'successful run changed owner bytes' }
            Assert-Fixture (-not $fixture.Files.ContainsKey($backupPath) -and -not $fixture.Files.ContainsKey($markerPath) -and -not $fixture.Files.ContainsKey($stagePath)) 'successful run left recovery files'
        }
        { $_ -in @('backup-corrupt', 'backup-copy-error', 'backup-hash-invalid') } {
            Assert-Fixture ($fixture.Files[$originalPath] -ceq $vhOriginal) 'rejected backup replaced original'
            Assert-Fixture (-not $fixture.RemovalAttempted) 'removed session before validating backup'
            Assert-Fixture ($fixture.Copies.Count -eq 1) 'cleanup attempted to copy rejected backup'
            Assert-Fixture ($fixture.Files.ContainsKey($backupPath)) 'failure evidence was discarded'
        }
        { $_ -in @('probe-error', 'probe-invalid', 'original-hash-error', 'existing-backup', 'existing-marker', 'existing-stage') } {
            Assert-Fixture ($fixture.Files[$originalPath] -ceq $vhOriginal) 'preflight failure changed original'
            Assert-Fixture ($fixture.Copies.Count -eq 0 -and -not $fixture.RemovalAttempted) 'preflight failure permitted writes'
        }
        'marker-error' {
            Assert-Fixture (-not $fixture.RemovalAttempted -and $fixture.Files.Count -eq 0) 'failed marker permitted removal'
        }
        { $_ -in @('remove-error', 'remove-applied-error', 'remove-no-effect', 'measurement-error') } {
            Assert-Fixture ($fixture.Files[$originalPath] -ceq $vhOriginal) 'failure did not restore owner bytes'
            Assert-Fixture (-not $fixture.Files.ContainsKey($backupPath)) 'verified recovery left its backup'
        }
        { $_ -in @('stage-copy-error', 'stage-corrupt', 'rename-error', 'combined-failure') } {
            Assert-Fixture ($fixture.Files[$backupPath] -ceq $vhOriginal) 'restore failure lost valid backup'
            Assert-Fixture ($fixture.Files[$originalPath] -ceq 'MEASUREMENT SESSION') 'unvalidated staged copy replaced current session'
            Assert-Fixture ($caught -like '*Session recovery failed*') 'restore failure not reported'
            if ($failure -eq 'combined-failure') { Assert-Fixture ($caught -like '*ADB operation failed*Session recovery failed*') 'primary failure lost' }
        }
        'backup-changed' {
            Assert-Fixture ($fixture.Copies.Count -eq 1) 'changed backup used for restoration'
            Assert-Fixture ($fixture.Files[$originalPath] -ceq 'MEASUREMENT SESSION') 'changed backup replaced current session'
        }
        { $_ -in @('restore-hash-error', 'backup-delete-error') } {
            Assert-Fixture ($fixture.Files[$originalPath] -ceq $vhOriginal) 'restore changed owner bytes'
            Assert-Fixture ($fixture.Files[$backupPath] -ceq $vhOriginal) 'cleanup error lost valid backup'
        }
        'absent-cleanup-error' {
            Assert-Fixture ($fixture.Files.ContainsKey($markerPath)) 'failed absent-session cleanup removed recovery marker'
            Assert-Fixture ($fixture.Files[$originalPath] -ceq 'MEASUREMENT SESSION') 'unexpected absent-state mutation'
        }
        default { throw "Missing assertions for $failure" }
    }
    Write-Output "PASS $failure (original absent=$absent)"
    $script:vhPassed++
}
try {
    $env:ANDROID_SERIAL = 'fixture-target'
    @('success', 'lock-during-run', 'backup-corrupt', 'backup-copy-error', 'backup-hash-invalid',
      'probe-error', 'probe-invalid', 'original-hash-error', 'existing-backup', 'existing-marker',
      'existing-stage', 'remove-error', 'remove-applied-error', 'remove-no-effect',
      'measurement-error', 'stage-copy-error', 'stage-corrupt', 'rename-error', 'combined-failure',
      'backup-changed', 'restore-hash-error', 'backup-delete-error') | ForEach-Object { Invoke-Case $_ }
    Invoke-Case 'success' $true
    Invoke-Case 'marker-error' $true
    Invoke-Case 'absent-cleanup-error' $true
    Write-Output "Performance safety: $vhPassed/25 PASS. Synthetic fixtures only; no real ADB or phone data."
} finally {
    $env:ANDROID_SERIAL = $vhPreviousSerial
    $global:VHPerfFixture = $vhPreviousFixture
}
