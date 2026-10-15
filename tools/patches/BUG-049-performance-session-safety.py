"""Guard performance backup state and check every native ADB operation."""
from patch_support import apply

apply([("tools/perf/Measure-Performance.ps1", [
    ("    [string]$Package = 'com.voidhorizon.browser.debug'",
     "    [ValidatePattern('^com\\.voidhorizon\\.browser(?:\\.debug)?$')]\n"
     "    [string]$Package = 'com.voidhorizon.browser.debug'"),
    ("$vhBackup = 'cache/vh-perf-session.json'\n$vhAbsent = 'cache/vh-perf-session.absent'",
     "$vhSerial = $env:ANDROID_SERIAL\n. (Join-Path $PSScriptRoot 'OwnerSession.ps1')\n$vhSessionState = New-OwnerSessionState"),
    ('''function Invoke-Device([string]$vhCommand) {
    $vhOut = @(& $vhAdb shell $vhCommand)
    return $vhOut
}''', '''function Invoke-Adb([string[]]$vhArguments) {
    # Windows PowerShell does not turn a nonzero native exit into a terminating error.
    # Capture stderr locally, check status, and avoid echoing private/device output on failure.
    $ErrorActionPreference = 'Continue'
    $vhOut = @(& $vhAdb -s $vhSerial @vhArguments 2>&1)
    $vhExit = $LASTEXITCODE
    if ($vhExit -ne 0) { throw "ADB operation failed (exit $vhExit); no success assumed" }
    return @($vhOut | ForEach-Object { "$_" })
}

function Invoke-Device([string]$vhCommand) {
    return Invoke-Adb @('shell', $vhCommand)
}

function Assert-SelectedDevice {
    $vhReady = @(Invoke-Adb @('devices', '-l')) | Where-Object { ($_ -split '\\s+')[0] -eq $vhSerial -and ($_ -split '\\s+')[1] -eq 'device' }
    if (-not $vhReady) { throw 'Selected device is unavailable or unauthorized' }
}'''),
    ('''    $vhReady = @(& $vhAdb devices -l) | Where-Object { ($_ -split '\\s+')[0] -eq $env:ANDROID_SERIAL -and ($_ -split '\\s+')[1] -eq 'device' }
    if (-not $vhReady) { throw 'Selected device is unavailable or unauthorized' }
    if (-not ((Invoke-Device 'dumpsys battery') -match 'USB powered: true'))''',
     '''    Assert-SelectedDevice
    if (-not ((Invoke-Device 'dumpsys battery') -match 'USB powered: true'))'''),
    ("@(& $vhAdb logcat -d -T $vhSince -s 'ActivityTaskManager:I')",
     "@(Invoke-Adb @('logcat', '-d', '-T', $vhSince, '-s', 'ActivityTaskManager:I'))"),
    ('''& $vhAdb shell run-as $Package test -e $vhBackup
if ($LASTEXITCODE -eq 0) { throw "A previous backup $vhBackup exists; recover it before another run" }
& $vhAdb shell run-as $Package test -e $vhAbsent
if ($LASTEXITCODE -eq 0) { throw "A previous marker $vhAbsent exists; recover it before another run" }''',
     'Assert-NoOwnerSessionBackup $vhSessionState'),
    ('''$vhSessionHash = $null
try {
    & $vhAdb shell am force-stop $Package
    & $vhAdb shell run-as $Package test -f files/profile/session.json
    if ($LASTEXITCODE -eq 0) {
        $vhSessionHash = ((Invoke-Device "run-as $Package sha256sum files/profile/session.json") -join '').Split(' ')[0]
        & $vhAdb shell run-as $Package cp files/profile/session.json $vhBackup
        if ($LASTEXITCODE -ne 0) { throw 'Could not back up the saved session; nothing changed' }
        $vhCopy = ((Invoke-Device "run-as $Package sha256sum $vhBackup") -join '').Split(' ')[0]
        if ($vhCopy -ne $vhSessionHash) { throw 'Session backup does not match; nothing removed' }
    } else {
        & $vhAdb shell run-as $Package touch $vhAbsent
    }
    & $vhAdb shell run-as $Package rm -f files/profile/session.json''',
     '''$vhFailure = $null
$vhRecoveryFailure = $null
try {
    Invoke-Device "am force-stop $Package" | Out-Null
    Save-OwnerSession $vhSessionState'''),
    ('''        & $vhAdb shell am force-stop $Package''',
     '''        if (Test-OwnMediaPlaying) { throw 'Media started during measurement; stopping measurements' }
        Invoke-Device "am force-stop $Package" | Out-Null'''),
    ('''\n        & $vhAdb shell input keyevent KEYCODE_HOME''',
     '''\n        Invoke-Device 'input keyevent KEYCODE_HOME' | Out-Null'''),
    ('''\n    & $vhAdb shell input keyevent KEYCODE_HOME''',
     '''\n    Invoke-Device 'input keyevent KEYCODE_HOME' | Out-Null'''),
    ('''} finally {
    Assert-Device
    & $vhAdb shell am force-stop $Package
    & $vhAdb shell run-as $Package test -f $vhBackup
    if ($LASTEXITCODE -eq 0) {
        & $vhAdb shell run-as $Package cp $vhBackup files/profile/session.json
        if ($LASTEXITCODE -ne 0) { throw "Session restore failed; backup kept in $vhBackup" }
        $vhBack = ((Invoke-Device "run-as $Package sha256sum files/profile/session.json") -join '').Split(' ')[0]
        if ($vhBack -ne $vhSessionHash) { throw "Restored session does not match; backup kept in $vhBackup" }
        & $vhAdb shell run-as $Package rm $vhBackup
        Write-Report 'Owner session.json restored (SHA-256 identical); app left stopped'
    } else {
        & $vhAdb shell run-as $Package test -e $vhAbsent
        if ($LASTEXITCODE -eq 0) {
            & $vhAdb shell run-as $Package rm -f files/profile/session.json
            & $vhAdb shell run-as $Package rm $vhAbsent
            Write-Report 'No session.json existed before; the run''s blank session was removed; app left stopped'
        }
    }
}''', '''} catch {
    $vhFailure = $_
} finally {
    if ($vhSessionState.RemovalAttempted) {
        try {
            # Restoration needs an authorized transport, not an unlocked screen or USB power.
            # It sends no input. Do not interrupt playback the owner started during the run.
            Assert-SelectedDevice
            if (Test-OwnMediaPlaying) { throw 'Media is playing; recovery files retained until playback stops' }
            Invoke-Device "am force-stop $Package" | Out-Null
            Restore-OwnerSession $vhSessionState
        } catch {
            $vhRecoveryFailure = $_
        }
    }
}
if ($vhRecoveryFailure) {
    $vhReason = if ($vhFailure) { $vhFailure.Exception.Message } else { 'Measurements completed' }
    throw "$vhReason. Session recovery failed: $($vhRecoveryFailure.Exception.Message). Verify retained recovery files before another run."
}
if ($vhFailure) { throw $vhFailure }'''),
])])
