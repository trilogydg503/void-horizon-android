<#
.SYNOPSIS
  BUG-104 device checks: list checks around an app update, on the throwaway canary package.

.DESCRIPTION
  Uses only the canary package (com.voidhorizon.browser.canary, throwaway data; its data is cleared
  before and after). The owner's release and debug apps are not touched. It only opens the New Tab
  page and plays no media, reads panel text only (never page text), and refuses to run over media.

  -Scenario RuleChange, needs -OldApk with a different uBlock rule set than -NewApk:
    1. Install -OldApk on a cleared profile. A fresh profile checks and installs current lists, so
       a recent completed check is on record.
    2. Install -NewApk over it: the stored download is rejected at startup.
    3. Launch and watch the app's "List update" log line. -ExpectCheck says what must happen:
       $true for a fixed build, $false to show the original defect.
    4. Restart: a check made after the update must defer the next one.

  -Scenario UsePrevious, -NewApk only:
    1. Install -NewApk on a cleared profile; it installs current lists (previous = bundled).
    2. Install the same APK over itself: an app update with fresh lists, so no check is due.
    3. Tap "Use previous lists", restart, watch. The choice must hold, with no check.

.EXAMPLE
  .\tools\canary\Test-ListFallbackAfterUpdate.ps1 -Scenario RuleChange -OldApk logs\bug104\old.apk -NewApk logs\bug104\new.apk -ExpectCheck $true
  .\tools\canary\Test-ListFallbackAfterUpdate.ps1 -Scenario UsePrevious -NewApk logs\bug104\new.apk
#>
param(
    [ValidateSet("RuleChange", "UsePrevious")][string]$Scenario = "RuleChange",
    [string]$OldApk,
    [Parameter(Mandatory = $true)][string]$NewApk,
    [bool]$ExpectCheck = $true,
    [int]$WatchSeconds = 45
)
$ErrorActionPreference = "Stop"
$Package = "com.voidhorizon.browser.canary"
$Activity = "$Package/com.voidhorizon.browser.MainActivity"
$remoteDump = "/data/local/tmp/vh_fallback_ui.xml"
$adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $adb) { $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
$serial = python (Join-Path $PSScriptRoot "..\device\phone.py") --package $Package
if ($LASTEXITCODE -ne 0) { throw "No phone selected; the reason is printed above." }
if ($Scenario -eq "RuleChange" -and -not $OldApk) { throw "RuleChange needs -OldApk." }
foreach ($apk in @($OldApk, $NewApk)) { if ($apk -and -not (Test-Path $apk)) { throw "No APK at $apk" } }
$localDump = Join-Path (New-Item -ItemType Directory -Force (Join-Path $PSScriptRoot "..\..\logs\bug104")).FullName "fallback-ui.xml"

function Assert-Quiet {
    $started = (& $adb -s $serial shell dumpsys audio | Select-String "state:started").Count
    if ($started -gt 0) { throw "Refusing to continue: $started media player(s) are running." }
}

function Install-Canary([string]$apk) {
    & $adb -s $serial shell am force-stop $Package
    & $adb -s $serial install -r -d $apk | Out-Null
    Write-Output "installed: $("$(& $adb -s $serial shell dumpsys package $Package | Select-String 'versionName' | Select-Object -First 1)".Trim())"
}

function Start-Canary {
    & $adb -s $serial shell am force-stop $Package
    & $adb -s $serial shell am start -W -n $Activity | Out-Null
    for ($i = 0; $i -lt 40; $i++) {
        $appPid = "$(& $adb -s $serial shell pidof $Package)".Trim()
        if ($appPid) { return ($appPid -split " ")[0] }
        Start-Sleep -Milliseconds 250
    }
    throw "canary did not start"
}

# Waits for the app's own "List update" line; returns the outcome, or "" when none appeared.
function Watch-ListUpdate([string]$appPid, [int]$seconds) {
    for ($i = 0; $i -lt $seconds; $i++) {
        $line = & $adb -s $serial logcat -d --pid=$appPid | Select-String "List update outcome=" | Select-Object -Last 1
        if ($line) { return ($line.Line -replace "^.*outcome=", "").Trim() }
        Start-Sleep -Seconds 1
    }
    return ""
}

function Get-Nodes {
    & $adb -s $serial shell uiautomator dump $remoteDump | Out-Null
    & $adb -s $serial pull $remoteDump $localDump 2>&1 | Out-Null
    & $adb -s $serial shell rm $remoteDump
    return @(([xml](Get-Content -Raw $localDump)).SelectNodes("//node[@package='$Package']") | ForEach-Object { $_ })
}

function Get-Center($node) {
    $null = $node.bounds -match "\[(\d+),(\d+)\]\[(\d+),(\d+)\]"
    return @((([int]$Matches[1] + [int]$Matches[3]) / 2), (([int]$Matches[2] + [int]$Matches[4]) / 2))
}

function Open-Panel {
    $strip = Get-Nodes | Where-Object { $_.text -like "Horizon Shield*" } | Select-Object -First 1
    if (-not $strip) { throw "Shield status strip not found" }
    $at = Get-Center $strip
    & $adb -s $serial shell input tap $at[0] $at[1]
    Start-Sleep -Seconds 2
}

# Scrolls the open panel until a node's text matches; returns the matching nodes.
function Find-InPanel([string]$pattern) {
    for ($i = 0; $i -lt 4; $i++) {
        $found = @(Get-Nodes | Where-Object { $_.text -match $pattern })
        if ($found) { return $found }
        & $adb -s $serial shell input swipe 300 2000 300 900 400
        Start-Sleep -Seconds 1
    }
    return @()
}

function Read-ActiveLists {
    Open-Panel
    $texts = @(Find-InPanel "· \d{12}$" | ForEach-Object { $_.text })
    $texts += @(Get-Nodes | Where-Object { $_.text -match "^Bundled with this app build|^Last check|^Downloaded|^Using" } | ForEach-Object { $_.text })
    & $adb -s $serial shell input keyevent KEYCODE_BACK
    Start-Sleep -Seconds 1
    return $texts
}

function Get-Version([string[]]$texts, [string]$title) {
    $line = $texts | Where-Object { $_ -like "$title · *" } | Select-Object -First 1
    return ("$line" -replace "^.* · ", "")
}

Assert-Quiet
$failed = $false
try {
    & $adb -s $serial shell pm clear $Package | Out-Null
    if ($Scenario -eq "RuleChange") {
        Install-Canary $OldApk
        $outcome = Watch-ListUpdate (Start-Canary) 90
        Write-Output "fresh profile check: outcome=[$outcome]"
        if ($outcome -notlike "updated*") { throw "The fresh profile did not install current lists." }
        Read-ActiveLists | ForEach-Object { Write-Output "  before update: $_" }
        Assert-Quiet

        Install-Canary $NewApk
        $outcome = Watch-ListUpdate (Start-Canary) $WatchSeconds
        Write-Output "first launch after the update: outcome=[$outcome] (watched up to $WatchSeconds s)"
        Read-ActiveLists | ForEach-Object { Write-Output "  after update: $_" }
        Assert-Quiet

        $restart = Watch-ListUpdate (Start-Canary) 20
        Write-Output "restart: outcome=[$restart] (expected none)"
        $checked = $outcome -like "updated*"
        if ($checked -ne $ExpectCheck) { Write-Output "RESULT FAIL: expected check=$ExpectCheck, observed check=$checked"; $failed = $true }
        elseif ($restart) { Write-Output "RESULT FAIL: a check ran again on restart"; $failed = $true }
        else { Write-Output "RESULT PASS: observed check=$checked as expected, no repeat on restart" }
    } else {
        Install-Canary $NewApk
        $outcome = Watch-ListUpdate (Start-Canary) 90
        Write-Output "fresh profile check: outcome=[$outcome]"
        if ($outcome -notlike "updated*") { throw "The fresh profile did not install current lists." }
        $current = @(Read-ActiveLists)
        $current | ForEach-Object { Write-Output "  downloaded: $_" }

        Install-Canary $NewApk
        $outcome = Watch-ListUpdate (Start-Canary) 20
        Write-Output "launch after same-rules update: outcome=[$outcome] (expected none, lists are fresh)"
        if ($outcome) { Write-Output "RESULT FAIL: a check ran although the lists are fresh"; $failed = $true }

        Open-Panel
        $button = Find-InPanel "^Use previous lists$" | Select-Object -First 1
        if (-not $button) { throw "Use previous lists not offered" }
        $at = Get-Center $button
        & $adb -s $serial shell input tap $at[0] $at[1]
        Start-Sleep -Seconds 5
        & $adb -s $serial shell input keyevent KEYCODE_BACK
        Start-Sleep -Seconds 1
        $chosen = @(Read-ActiveLists)
        $chosen | ForEach-Object { Write-Output "  after Use previous: $_" }
        Assert-Quiet

        $restart = Watch-ListUpdate (Start-Canary) $WatchSeconds
        Write-Output "restart after the choice: outcome=[$restart] (expected none, watched up to $WatchSeconds s)"
        $held = @(Read-ActiveLists)
        $held | ForEach-Object { Write-Output "  after restart: $_" }

        $was = Get-Version $current "EasyList"
        $picked = Get-Version $chosen "EasyList"
        $now = Get-Version $held "EasyList"
        if (-not $picked -or $picked -eq $was) { Write-Output "RESULT FAIL: Use previous did not change the lists"; $failed = $true }
        elseif ($restart -or $now -ne $picked) { Write-Output "RESULT FAIL: the choice was replaced (chosen $picked, now $now, outcome=[$restart])"; $failed = $true }
        elseif (-not $failed) { Write-Output "RESULT PASS: the choice held across a restart ($picked), no check ran" }
    }
} finally {
    & $adb -s $serial shell am force-stop $Package
    & $adb -s $serial shell pm clear $Package | Out-Null
}
if ($failed) { exit 1 }
