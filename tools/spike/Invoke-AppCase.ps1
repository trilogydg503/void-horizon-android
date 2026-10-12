<#
.SYNOPSIS
  Runs one Shield fixture case in the real VOID HORIZON app, typed into its own address bar.

.DESCRIPTION
  Prerequisites (repo root, PowerShell): fixture servers running
  (python tools\fixtures\shield_fixture_server.py), adb reverse tcp:8711 and
  tcp:8712, debug app installed, $env:ANDROID_SERIAL set.

  Steps: force-stop and cold-start the app, tap the address bar, type
  localhost:8711/<case page>?run=<Run>, press Enter, wait, then print the
  app's Shield BLOCK log lines and every request the fixture servers logged
  for that run. A request under /ads/ or /track/ in the server log is a LEAK,
  except /ads/exception-allowed (an @@ exception that must arrive).

  -AddressBarX/-AddressBarY are screen pixels of the address bar
  (defaults fit a 1080x2424 Pixel 9a).

.EXAMPLE
  .\tools\spike\Invoke-AppCase.ps1 -Case cold -Run appeng1
#>
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("cold", "redirect", "redirect-nav", "ws", "media", "sw", "engine", "popup-auto")]
    [string]$Case,

    [Parameter(Mandatory = $true)]
    [ValidatePattern("^[A-Za-z0-9_-]{1,40}$")]
    [string]$Run,

    [string]$Package = "com.voidhorizon.browser.debug",
    [int]$WaitSeconds = 12,
    [int]$AddressBarX = 601,
    [int]$AddressBarY = 240
)

$pages = @{
    "cold" = "cold.html"; "redirect" = "redirect.html"; "redirect-nav" = "redirect-nav-auto.html";
    "ws" = "ws.html"; "media" = "media.html"; "sw" = "sw.html"; "engine" = "engine.html"; "popup-auto" = "popup-auto.html"
}

$adb = (Get-Command adb -ErrorAction SilentlyContinue).Source
if (-not $adb) { $adb = "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" }
if (-not $env:ANDROID_SERIAL) { throw "Set `$env:ANDROID_SERIAL to the target phone first." }

$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$requestLog = Join-Path $repo "logs\fixtures\requests.jsonl"

& $adb shell am force-stop $Package
& $adb shell monkey -p $Package -c android.intent.category.LAUNCHER 1 2>&1 | Out-Null
Start-Sleep -Seconds 4
& $adb shell input tap $AddressBarX $AddressBarY
Start-Sleep -Seconds 2
& $adb shell "input text 'localhost:8711/$($pages[$Case])?run=$Run'"
Start-Sleep -Seconds 1
& $adb shell input keyevent 66
Start-Sleep -Seconds $WaitSeconds

$appPid = (& $adb shell pidof $Package)
Write-Output "case=$Case run=$Run package=$Package pid=$appPid"
Write-Output "--- Shield (app log)"
if ($appPid) {
    & $adb logcat -d --pid=$appPid -t 4000 -s VHEngine | Where-Object { $_ -match "Shield active|BLOCK" } |
        ForEach-Object { ($_ -replace "^.*VHEngine\s*:\s*", "") -replace "\?run=[^& ]*&?", "?" }
}

Write-Output "--- reached fixture servers"
$leaks = 0
$hits = @()
if (Test-Path $requestLog) {
    $hits = @(Get-Content $requestLog | ForEach-Object { $_ | ConvertFrom-Json } | Where-Object { $_.path -match "run=$Run(&|$)" })
}
foreach ($h in $hits) {
    $verdict = "ok"
    if ($h.server -eq "third" -and $h.path -match "^/(ads|track)/" -and $h.path -notmatch "^/ads/exception-allowed") { $verdict = "LEAK"; $leaks++ }
    $caseTag = if ($h.path -match "case=([^&]+)") { $Matches[1] } else { "-" }
    $state = if ($h.path -match "state=([a-z]+)") { " state=" + $Matches[1] } else { "" }
    Write-Output ("{0,-4} {1,-5} {2} {3} case={4}{5}" -f $verdict, $h.server, $h.status, ($h.path -replace "\?.*$", ""), $caseTag, $state)
}
Write-Output "--- summary: $($hits.Count) request(s) reached servers, $leaks LEAK(s)"
