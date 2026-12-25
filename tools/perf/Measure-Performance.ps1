<#
.SYNOPSIS
    Phase 3 performance baseline: cold/hot start, time until browsing is allowed, memory and idle CPU.
.DESCRIPTION
    Targets one phone (USB, unlocked): $env:ANDROID_SERIAL, else tools\device\phone.py's choice, and only this app. Measures from a blank
    session so the owner's saved pages are never loaded: the saved session.json is backed up in
    the app's cache, removed for the run, and restored byte-for-byte (SHA-256 checked) with the
    app stopped. Cookies, bookmarks, history, downloads and settings are not touched.

    Refuses to run while this app's media session is playing (Audio is King) or while another
    app is in front. Uses `am force-stop` on this app only (cold starts) and the Home key
    (hot starts / background idle). No data clear, uninstall or system-setting change.

    "Ready" is the platform's Fully drawn time: MainActivity reports it once Horizon Shield is
    attached and stored site-permission answers are cleared, i.e. when navigation may start.
    Debug build numbers; release/R8 is not measured here. One run is a sample, not a benchmark.
.EXAMPLE
    .\tools\perf\Measure-Performance.ps1 -ColdRuns 5 -HotRuns 5 -IdleSeconds 60
#>
param(
    [int]$ColdRuns = 5,
    [int]$HotRuns = 5,
    [int]$IdleSeconds = 60,
    [ValidatePattern('^com\.voidhorizon\.browser(?:\.debug)?$')]
    [string]$Package = 'com.voidhorizon.browser.debug'
)
$ErrorActionPreference = 'Stop'
$vhAdb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $vhAdb) { $vhAdb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
if (-not (Test-Path -LiteralPath $vhAdb)) { throw 'ADB executable not found' }
$vhActivity = "$Package/com.voidhorizon.browser.MainActivity"
$vhSerial = if ($env:ANDROID_SERIAL) { $env:ANDROID_SERIAL } else { python (Join-Path $PSScriptRoot '..\device\phone.py') --package $Package }
if (-not $vhSerial) { throw 'No phone selected; the reason is printed above.' }
. (Join-Path $PSScriptRoot 'OwnerSession.ps1')
$vhSessionState = New-OwnerSessionState
$vhRepo = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$vhStamp = Get-Date -Format 'yyyyMMdd-HHmmss'
New-Item -ItemType Directory -Force (Join-Path $vhRepo 'logs') | Out-Null
$vhReport = Join-Path $vhRepo "logs\perf-$vhStamp.txt"

function Write-Report([string]$vhLine) {
    Write-Output $vhLine
    Add-Content -Encoding utf8 -LiteralPath $vhReport -Value $vhLine
}

function Invoke-Adb([string[]]$vhArguments) {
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
    $vhReady = @(Invoke-Adb @('devices', '-l')) | Where-Object { ($_ -split '\s+')[0] -eq $vhSerial -and ($_ -split '\s+')[1] -eq 'device' }
    if (-not $vhReady) { throw 'Selected device is unavailable or unauthorized' }
}

function Assert-Device {
    Assert-SelectedDevice
    if (-not ((Invoke-Device 'dumpsys battery') -match 'USB powered: true')) { throw 'Selected phone must be USB-connected' }
    if ((Invoke-Device 'dumpsys window') -match 'isKeyguardShowing=true') { throw 'Phone is locked; unlock it first' }
}

function Test-OwnMediaPlaying {
    $vhInside = $false
    foreach ($vhLine in (Invoke-Device 'dumpsys media_session')) {
        if ($vhLine -match '^\s{4}\S.*\(userId=') { $vhInside = $vhLine -match [regex]::Escape(" $Package/") }
        elseif ($vhLine -match '^\s{0,3}\S') { $vhInside = $false }
        if ($vhInside -and $vhLine -match 'state=PlaybackState \{state=(PLAYING|3)\b') { return $true }
    }
    return $false
}

function Get-FocusPackage {
    $vhFocus = (Invoke-Device 'dumpsys window') | Where-Object { $_ -match 'mCurrentFocus=' } | Select-Object -First 1
    if ($vhFocus -match [regex]::Escape($Package)) { return 'app' }
    if ($vhFocus -match 'launcher') { return 'launcher' }
    return 'other'
}

function Get-AppPids {
    # Device-side filter: only this app's processes ever reach the PC.
    $vhLines = Invoke-Device "ps -A -o PID,NAME | grep -F $Package"
    # Exact app processes ("pkg" and "pkg:child"), not the ".test" instrumentation runner.
    $vhOwn = "^$([regex]::Escape($Package))(:.*)?$"
    return @($vhLines | ForEach-Object { $vhParts = $_.Trim() -split '\s+'; if ($vhParts.Count -ge 2 -and $vhParts[1] -match $vhOwn -and $vhParts[0] -match '^\d+$') { $vhParts[0] } })
}

function Get-CpuTicks([string[]]$vhPids) {
    $vhTotal = 0L
    foreach ($vhPid in $vhPids) {
        $vhStat = (Invoke-Device "cat /proc/$vhPid/stat 2>/dev/null") -join ' '
        if (-not $vhStat) { continue }
        # Fields after the parenthesised name: utime is 14th and stime 15th overall.
        $vhRest = ($vhStat.Substring($vhStat.LastIndexOf(')') + 2)) -split ' '
        $vhTotal += [long]$vhRest[11] + [long]$vhRest[12]
    }
    return $vhTotal
}

function Get-MemorySample {
    $vhTotals = @()
    foreach ($vhPid in (Get-AppPids)) {
        $vhLine = (Invoke-Device "dumpsys meminfo $vhPid") | Select-String -Pattern 'TOTAL PSS:\s+(\d+)' | Select-Object -First 1
        if ($vhLine) { $vhTotals += [long]$vhLine.Matches[0].Groups[1].Value }
    }
    return [pscustomobject]@{ Processes = $vhTotals.Count; PssKb = ($vhTotals | Measure-Object -Sum).Sum }
}

function Get-DeviceTime { return ((Invoke-Device "date +'%m-%d %H:%M:%S.000'") -join '').Trim() }

function Start-App {
    $vhSince = Get-DeviceTime
    $vhOut = Invoke-Device "am start -W -n $vhActivity"
    $vhTotal = ($vhOut | Select-String 'TotalTime:\s+(\d+)').Matches.Groups[1].Value
    $vhState = ($vhOut | Select-String 'LaunchState:\s+(\S+)').Matches.Groups[1].Value
    return [pscustomobject]@{ Since = $vhSince; TotalMs = [int]$vhTotal; State = $vhState }
}

function Wait-FullyDrawn([string]$vhSince) {
    $vhDeadline = (Get-Date).AddSeconds(30)
    while ((Get-Date) -lt $vhDeadline) {
        # adbd quotes each logcat argument itself; the timestamp needs no extra quotes.
        $vhLine = @(Invoke-Adb @('logcat', '-d', '-T', $vhSince, '-s', 'ActivityTaskManager:I')) | Where-Object { $_ -match "Fully drawn $([regex]::Escape($vhActivity))" } | Select-Object -Last 1
        if ($vhLine -match ':\s*\+(?:(\d+)s)?(\d+)ms') {
            $vhSeconds = if ($Matches[1]) { [int]$Matches[1] } else { 0 }
            return $vhSeconds * 1000 + [int]$Matches[2]
        }
        Start-Sleep -Milliseconds 500
    }
    return $null
}

function Get-Median([double[]]$vhValues) {
    $vhSorted = @($vhValues | Sort-Object)
    if ($vhSorted.Count -eq 0) { return $null }
    $vhMid = [math]::Floor($vhSorted.Count / 2)
    if ($vhSorted.Count % 2) { return $vhSorted[$vhMid] }
    return ($vhSorted[$vhMid - 1] + $vhSorted[$vhMid]) / 2
}

Assert-Device
if (Test-OwnMediaPlaying) { throw "$Package is playing media; stop it first (Audio is King)" }
if ((Get-FocusPackage) -eq 'other') { throw 'Another app is in front; return to the launcher or VOID HORIZON first' }
Assert-NoOwnerSessionBackup $vhSessionState

$vhModel = ((Invoke-Device 'getprop ro.product.model') -join '').Trim()
$vhRelease = ((Invoke-Device 'getprop ro.build.version.release') -join '').Trim()
$vhSdk = ((Invoke-Device 'getprop ro.build.version.sdk') -join '').Trim()
$vhVersion = ((Invoke-Device "dumpsys package $Package") | Select-String 'versionName=(\S+)' | Select-Object -First 1).Matches.Groups[1].Value
Write-Report "VOID HORIZON performance baseline $vhStamp"
Write-Report "Device: $vhModel, Android $vhRelease / SDK $vhSdk; package $Package $vhVersion (debug build)"
Write-Report "Runs: cold $ColdRuns, hot $HotRuns, idle window $IdleSeconds s; blank session (owner's saved tabs set aside)"

$vhFailure = $null
$vhRecoveryFailure = $null
try {
    Invoke-Device "am force-stop $Package" | Out-Null
    Save-OwnerSession $vhSessionState

    $vhCold = @()
    $vhDrawn = @()
    for ($i = 1; $i -le $ColdRuns; $i++) {
        Assert-Device
        if (Test-OwnMediaPlaying) { throw 'Media started during measurement; stopping measurements' }
        Invoke-Device "am force-stop $Package" | Out-Null
        Start-Sleep -Seconds 3
        $vhStart = Start-App
        $vhReady = Wait-FullyDrawn $vhStart.Since
        $vhCold += $vhStart.TotalMs
        if ($null -ne $vhReady) { $vhDrawn += $vhReady }
        Write-Report ("cold #{0}: {1} first frame {2} ms, ready (Fully drawn) {3} ms" -f $i, $vhStart.State, $vhStart.TotalMs, $(if ($null -ne $vhReady) { $vhReady } else { 'not reported' }))
        Start-Sleep -Seconds 4
    }

    Start-Sleep -Seconds 10
    $vhMem = Get-MemorySample
    Write-Report ("memory after cold start + 10 s idle: {0} processes, total PSS {1:N0} KB" -f $vhMem.Processes, $vhMem.PssKb)

    $vhPids = Get-AppPids
    $vhT0 = Get-CpuTicks $vhPids
    Start-Sleep -Seconds $IdleSeconds
    $vhT1 = Get-CpuTicks $vhPids
    Write-Report ("foreground idle (New Tab, {0} s): {1:N2} CPU-seconds across {2} processes" -f $IdleSeconds, (($vhT1 - $vhT0) / 100.0), $vhPids.Count)

    $vhHot = @()
    for ($i = 1; $i -le $HotRuns; $i++) {
        Assert-Device
        if ((Get-FocusPackage) -ne 'app') { throw 'VOID HORIZON is not in front; stopping input' }
        Invoke-Device 'input keyevent KEYCODE_HOME' | Out-Null
        Start-Sleep -Seconds 3
        $vhStart = Start-App
        $vhHot += $vhStart.TotalMs
        Write-Report ("hot #{0}: {1} first frame {2} ms" -f $i, $vhStart.State, $vhStart.TotalMs)
        Start-Sleep -Seconds 2
    }

    if ((Get-FocusPackage) -ne 'app') { throw 'VOID HORIZON is not in front; stopping input' }
    Invoke-Device 'input keyevent KEYCODE_HOME' | Out-Null
    Start-Sleep -Seconds 5
    $vhPids = Get-AppPids
    $vhT0 = Get-CpuTicks $vhPids
    Start-Sleep -Seconds $IdleSeconds
    $vhT1 = Get-CpuTicks $vhPids
    Write-Report ("background idle ({0} s): {1:N2} CPU-seconds across {2} processes" -f $IdleSeconds, (($vhT1 - $vhT0) / 100.0), $vhPids.Count)
    $vhMem = Get-MemorySample
    Write-Report ("memory in background: {0} processes, total PSS {1:N0} KB" -f $vhMem.Processes, $vhMem.PssKb)

    Write-Report ("SUMMARY median cold first frame {0} ms; median ready {1} ms ({2}/{3} reported); median hot {4} ms" -f (Get-Median $vhCold), (Get-Median $vhDrawn), $vhDrawn.Count, $ColdRuns, (Get-Median $vhHot))
} catch {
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
if ($vhFailure) { throw $vhFailure }
