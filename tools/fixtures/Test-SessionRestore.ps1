<#
.SYNOPSIS
    Tests normal session restore through a targeted background am kill; preserves original saved tabs.
.DESCRIPTION
    Requires installed debug/test APKs, unlocked phone, running loopback fixtures and 8711/8712 mappings.
    Uses only the test phone (tools\device\phone.py). Never clears, uninstalls, or changes system settings.
    Backup lives in the app cache; recovery failures keep it and stop with concrete recovery instructions.
#>
$ErrorActionPreference = 'Stop'
$vhAdb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $vhAdb) { $vhAdb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
if (-not (Test-Path -LiteralPath $vhAdb)) { throw 'ADB executable not found' }
$vhPackage = 'com.voidhorizon.browser.debug'
$vhSerial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $vhPackage
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }
$vhRunner = "$vhPackage.test/com.voidhorizon.browser.ProfileSafeRunner"
$vhRepo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
Set-Location -LiteralPath $vhRepo

function Assert-Device {
    $vhDevices = @(& $vhAdb devices -l)
    $vhReady = $vhDevices | Where-Object { ($_ -split '\s+')[0] -eq $vhSerial -and ($_ -split '\s+')[1] -eq 'device' }
    if (-not $vhReady) { throw 'Selected device is unavailable or unauthorized' }
    $vhBattery = & $vhAdb -s $vhSerial shell dumpsys battery
    if (-not ($vhBattery -match 'USB powered: true')) { throw 'Selected phone must be USB-connected' }
    Write-Output 'Device check: selected USB phone ready'
}

function Invoke-Phase([string]$vhMethod) {
    Assert-Device
    $vhOutput = @(& $vhAdb -s $vhSerial shell am instrument -w -r -e class "com.voidhorizon.browser.SessionRestoreTest#$vhMethod" -e vhRestorePhase true -e listener com.voidhorizon.browser.BookmarkGuardCleanup $vhRunner)
    $vhOutput | Set-Content -Encoding utf8 "logs\restore-$vhMethod.txt"
    if ($LASTEXITCODE -ne 0 -or -not ($vhOutput -match 'OK \(1 test\)')) {
        throw "Restore phase failed: $vhMethod. Inspect logs\restore-$vhMethod.txt"
    }
    Write-Output "PASS $vhMethod"
}

Assert-Device
& $vhAdb -s $vhSerial shell run-as $vhPackage test -f cache/vh-restore-original.json
if ($LASTEXITCODE -eq 0) { throw 'A previous restore backup exists. Recover cache/vh-restore-original.json before starting another run.' }
try {
    Invoke-Phase 'prepareProcessDeath'
    & $vhAdb -s $vhSerial shell am start -W -n "$vhPackage/com.voidhorizon.browser.MainActivity" | Out-Null
    if ($LASTEXITCODE -ne 0) { throw 'Could not launch test session' }
    Start-Sleep -Seconds 3
    & $vhAdb -s $vhSerial shell input keyevent KEYCODE_HOME
    Start-Sleep -Seconds 2
    $vhBefore = (& $vhAdb -s $vhSerial shell pidof $vhPackage).Trim()
    if (-not $vhBefore) { throw 'No app process before background kill' }
    Get-Date -Format o | Set-Content -Encoding utf8 'logs\restore-death-start.txt'
    Assert-Device
    & $vhAdb -s $vhSerial shell am kill $vhPackage
    if ($LASTEXITCODE -ne 0) { throw 'Targeted background kill failed' }
    Start-Sleep -Seconds 2
    $vhAfter = & $vhAdb -s $vhSerial shell pidof $vhPackage
    if ($vhAfter) { throw 'App process survived am kill; process-death test is not established' }
    Write-Output 'PASS targeted am kill: main process exited'
    Invoke-Phase 'verifyProcessDeath'
    python tools\fixtures\verify_session_restore.py --since-file logs\restore-death-start.txt --stage death
    if ($LASTEXITCODE -ne 0) { throw 'Process-death server audit failed' }
} finally {
    Assert-Device
    & $vhAdb -s $vhSerial shell run-as $vhPackage test -f cache/vh-restore-original.json
    if ($LASTEXITCODE -eq 0) {
        # Stop only this test app before restoring its original session file; cookies/profile stay intact.
        & $vhAdb -s $vhSerial shell am force-stop $vhPackage
        if ($LASTEXITCODE -ne 0) { throw 'Cannot stop app before session recovery; backup kept in cache/vh-restore-original.json' }
        & $vhAdb -s $vhSerial shell run-as $vhPackage cp cache/vh-restore-original.json files/profile/session.json
        if ($LASTEXITCODE -ne 0) { throw 'Session recovery failed; backup kept in cache/vh-restore-original.json' }
        & $vhAdb -s $vhSerial shell run-as $vhPackage rm cache/vh-restore-original.json
        & $vhAdb -s $vhSerial shell am start -W -n "$vhPackage/com.voidhorizon.browser.MainActivity" | Out-Null
        Write-Output 'Original saved tabs restored; profile/cookies preserved'
    }
}
